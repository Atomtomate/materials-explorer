"""Measure the raw groups and displayed crops without opening a blind key."""
import json
import subprocess
from pathlib import Path

from PIL import Image
import numpy as np

from ..probes.measure import read as exr, Y
from . import reflection
from .registration import H, W, DIRECTIONS, decode, nominal
from .seal import LAB, HOURS, RECIPES, PRIVATE
from .validate import audit, digest, HERE, read, receipt


def display(path):
    raw = subprocess.check_output(["node", str(HERE / "display.cjs"), str(path), str(W), str(H)])
    samples = np.frombuffer(raw, "<u2").reshape((H, W, 3))
    # Compare independent decoders at high-byte precision.
    with Image.open(path) as img:
        assert np.array_equal(samples // 256, np.array(img))
    return samples.astype(float) / 257


def band(rgb):
    y = rgb @ Y

    def mean(n):
        full = np.pad(y, n // 2, mode="edge")
        a = np.pad(full, ((1, 0), (1, 0))).cumsum(0).cumsum(1)
        return (a[n:, n:] - a[:-n, n:] - a[n:, :-n] + a[:-n, :-n]) / (n * n)

    return mean(3) - mean(9)


def lighting(hour, case, rec, regions, graded=None):
    """Use raw float passes for blue. Never use a graded or denoised sample here."""
    folder = PRIVATE / case
    total = exr(folder / (hour + ".exr"), W, H)
    comp = np.zeros_like(total)
    glint = {}
    patches = {k: {"count": int(regions[k].sum()), "groups": {
        "Combined": total[regions[k]].mean(axis=0).tolist()}} for k in ("near", "far")}
    for label in rec["lightgroups"]:
        source = exr(folder / (hour + "-" + label + ".exr"), W, H)
        if label != "Natural" and hour == "day":
            assert not np.count_nonzero(source)
        if hour == "night" and graded is not None:
            glint[label] = reflection.subset(source)
        comp += source
        for key in patches:
            patches[key]["groups"][label] = source[regions[key]].mean(axis=0).tolist()
    error = np.abs(comp - total)
    for name, patch in patches.items():
        rgb = patch["groups"]
        deviation = np.abs(error[regions[name]].mean(axis=0)).max()
        delta = np.sum([rgb[k] for k in rec["lightgroups"]], axis=0) - rgb["Combined"]
        assert np.max(np.abs(delta)) < 1.e-5
        b = rgb["Star"][2]
        assert (b > 0) == (hour != "day")
        patch.update(meanAbsoluteErrorMaxChannel=float(deviation),
                     maxAbsoluteMeanResidual=float(np.max(np.abs(delta))),
                     blue=b, share=b / rgb["Combined"][2])
    diagnostics = dict(maxAbs=float(error.max()), maxScaled=float(np.max(error / (1 + abs(total)))),
                       meanAbs=float(error.mean()), artificialDarkVerified=(hour == "day"))
    if glint:
        diagnostics["lowerLeft"] = reflection.sample(total, graded, glint)
    return total, patches, diagnostics


def appearance(pixels):
    y = pixels @ Y
    red, green, blue = pixels.T
    return dict(count=len(y), meanRGB=pixels.mean(axis=0).tolist(), meanY=float(y.mean()),
                medianY=float(np.median(y)), sdY=float(y.std()),
                span90_10=float(np.percentile(y, 90) - np.percentile(y, 10)),
                meanBR=float((blue - red).mean()), meanBG=float((blue - green).mean()),
                blueAbove10=int(np.sum(blue - np.maximum(red, green) > 10)),
                greenAbove10=int(np.sum(green - np.maximum(red, blue) > 10)),
                neutralWhite=int(np.sum(pixels.min(axis=1) > 250)),
                blueCeiling=int(np.sum(blue >= 254.5)))


def contrast(rgb, regions, prefix=""):
    a = rgb[regions[prefix + "inner"]]
    b = rgb[regions[prefix + "outer"]]
    delta = a.mean(axis=0) - b.mean(axis=0)
    return dict(inside=len(a), outside=len(b), riseY=float(delta @ Y),
                riseBR=float(delta[2] - delta[0]), rgbDistance=float(np.linalg.norm(delta)),
                insideRGB=a.mean(axis=0).tolist(), outsideRGB=b.mean(axis=0).tolist())


def highlights(linear, rgb, mask):
    raw = linear[mask] @ Y
    y = rgb[mask] @ Y
    gy, gx = np.gradient(rgb @ Y)
    return dict(count=len(y), median=float(np.median(y)), p95=float(np.percentile(y, 95)),
                p99=float(np.percentile(y, 99)), peak=float(y.max()),
                above220=int((y > 220).sum()), rawAbove2=int((raw > 2).sum()),
                rawPeak=float(raw.max()), edge95=float(np.percentile(np.hypot(gx[mask], gy[mask]), 95)))


def paired(rgb, ref, mask, texture, original):
    delta = rgb[mask] - ref[mask]
    luma = delta @ Y
    a, b = texture[mask], original[mask]
    return dict(count=int(mask.sum()), meanRGB=delta.mean(axis=0).tolist(),
                meanY=float(luma.mean()), meanAbsY=float(np.abs(luma).mean()),
                p95AbsY=float(np.percentile(np.abs(luma), 95)),
                bandSD=float(a.std()), referenceSD=float(b.std()),
                bandCorrelation=float(np.corrcoef(a, b)[0, 1]) if min(a.std(), b.std()) > 0 else None)


def measure(hour, case, rec, regions, ref):
    folder = PRIVATE / case
    rgb = display(folder / (hour + ".png"))
    linear, patches, diagnostics = lighting(hour, case, rec, regions, rgb)
    texture, original = band(rgb), band(ref)
    survey = ("core", "stone", "arms", "tips", "gaps", "blueBeyond", "canopy",
              "ledge", "control", "near", "far")
    view = {tag: appearance(rgb[regions[tag]]) for tag in survey}
    changes = {tag: paired(rgb, ref, regions[tag], texture, original)
               for tag in (*survey, "left", "right", "allReturns", "eastReturn", "eastNeighbour")}
    sparkle = {tag: highlights(linear, rgb, regions[tag]) for tag in
               ("left", "right", hour + "Mirror", "allReturns", "eastReturn", "eastNeighbour")}
    arms = {}
    for name in DIRECTIONS:
        arms[name] = dict(edge=contrast(rgb, regions, name + "."),
                          tip=appearance(rgb[regions[name + ".tips"]]),
                          beyond=appearance(rgb[regions[name + ".blueBeyond"]]))
    return dict(receipt=digest(folder / (hour + ".json")), display=view,
                edge=contrast(rgb, regions), arms=arms, blueChecks=patches,
                rawResidual=diagnostics, reflection=sparkle, vsClear=changes)


def validate_progress():
    """Allow checks on individual finished renders while the same worker is still running."""
    _, regions, *_ = nominal()
    for hour in HOURS:
        for case in RECIPES:
            path = PRIVATE / case / (hour + ".json")
            if not path.is_file():
                continue
            rec = receipt(hour, case)
            pixels = display(path.with_suffix(".png"))
            _, marks, diag = lighting(hour, case, rec, regions)
            assert np.isfinite(pixels).all() and len(marks) == 2
            print("Passed colour, source and group checks", hour, case, flush=True)


def interaction(hour, data, regions):
    """Difference of the two measured cut effects, in a 2 x 2 comparison."""
    def value(case):
        return display(PRIVATE / case / (hour + ".png"))

    residual = (value("paired") - value("cool")) - (value("octant") - value("clear"))
    view = {}
    for key in ("stone", "core", "tips", "gaps", "inner", "outer", "blueBeyond", "canopy",
                "right", "left", "allReturns", "eastReturn", "control"):
        v = residual[regions[key]]
        y = v @ Y
        view[key] = dict(count=len(y), meanY=float(y.mean()), meanAbsY=float(np.abs(y).mean()),
                         meanBR=float((v[:,2] - v[:,0]).mean()),
                         p95AbsY=float(np.percentile(abs(y), 95)))
    receiver = {}
    for k in ("near", "far"):
        b = {name: panel["blueChecks"][k]["blue"] for name, panel in data.items()}
        receiver[k] = (b["paired"] - b["cool"]) - (b["octant"] - b["clear"])
    return dict(display=view, blueB=receiver)


def main():
    sites = read(LAB / "sites.json")
    rows = {(h, c): receipt(h, c) for h in HOURS for c in RECIPES}
    validation = audit(rows, sites)
    regions = dict(decode(sites["rows"]))
    report, differences = {}, {}
    for hour in HOURS:
        ref = display(PRIVATE / "clear" / (hour + ".png"))
        row = {case: measure(hour, case, rows[hour, case], regions, ref) for case in RECIPES}
        for data in row.values():
            for mark in ("near", "far"):
                spot = data["blueChecks"][mark]
                origin = row["clear"]["blueChecks"][mark]["blue"]
                spot["delta"] = spot["blue"] - origin
                spot["fractionalChange"] = spot["delta"] / origin if origin > 0 else None
        report[hour] = row
        differences[hour] = interaction(hour, row, regions)
        print("Read raw and display files for", hour, flush=True)
    validation["allLocalGroupsOffDay"] = True
    validation["maxAbsolutePatchResidual"] = max(
        d["blueChecks"][k]["maxAbsoluteMeanResidual"] for row in report.values()
        for d in row.values() for k in ("near", "far"))
    validation["globalMaxScaledResidual"] = max(d["rawResidual"]["maxScaled"]
                                                 for row in report.values() for d in row.values())
    validation["sources"] = {p.name: digest(p) for p in (Path(__file__), HERE / "display.cjs",
                                                         HERE / "validate.py", HERE / "seal.py")}
    assert validation["maxAbsolutePatchResidual"] < 1.e-5
    assert validation["globalMaxScaledResidual"] < 1.e-4
    validation["accepted"] = True
    data = dict(validation=validation, hours=report, interaction=differences)
    dest = LAB / "metrics.json"
    dest.write_text(json.dumps(data, indent=2, allow_nan=False, ensure_ascii=False) + "\n", encoding="utf-8")
    assert read(dest) == data
    print("Validated the three hours against", validation["files"], "original outputs.")


if __name__ == "__main__":
    main()
