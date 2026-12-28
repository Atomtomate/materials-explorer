"""CPU-only checks of receipts, camera, passes, geometry and frozen source."""
from pathlib import Path
import json
from hashlib import sha256

import numpy as np

from .registration import FULL, W, H, OFFSET, nominal, spans, decode
from .seal import LAB, HOURS, RECIPES, PRIVATE, parse_png

MODEL = LAB.parents[1] / "joint/model-9"
HERE = Path(__file__).parent
KEYS = dict(day=[38., 37., 10.4], dawn=[22.5, 8.2, 6.35], night=[119., 29., 1.75])


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def snapshot():
    pinned = read(LAB / "snapshot.json")
    for folder in (LAB / "code", MODEL / "code"):
        assert pinned == {f.relative_to(folder).as_posix(): digest(f) for f in folder.rglob("*.py")}
    return dict(files=len(pinned), manifest=digest(LAB / "snapshot.json"),
                runner=digest(HERE / "run.py"))


def receipt(hour, case):
    path = PRIVATE / case / (hour + ".json")
    r = read(path)
    ref = MODEL / (hour + ".json")
    base = read(ref)
    assert r["mood"] == hour and r["record"]["case"] == case
    assert r["record"]["runner"] == digest(HERE / "run.py")
    assert r["record"]["frozen"] == digest(ref)
    if case == "paired":
        assert r["record"]["extension"] == digest(HERE / "fourth.py")
        assert r["record"]["slots"]["Glass · Octant return"] == 8
        assert r["parts"]["glass"]["rearRoughness"] == .080
        assert r["parts"]["glass"]["bevels"] == 8
    for k in ("camera", "view", "seed", "exposure", "clampIndirect", "volumeBounces", "version",
              "device", "lights", "lightgroups", "fittings", "craft", "natural",
              "objects", "vertices", "faces"):
        assert r[k] == base[k], k
    assert r["view"] == "inlet" and r["seed"] == 1827 and r["samples"] == 64
    assert r["clampIndirect"] == 36 and r["volumeBounces"] == 5 and r["exposure"] == 0
    assert r["record"]["display"] == ["AgX", "AgX - Medium High Contrast"]
    assert tuple(r["fullSize"]) == FULL and r["size"] == [W, H]
    assert tuple(r["clip"]) == (*OFFSET, W + OFFSET[0], H + OFFSET[1])
    assert base["fit"] == r["frozenFit"] and r["frozenFit"]["glass"] == "octant"
    assert dict(r["fit"], glass="octant") == r["frozenFit"]
    assert (r["fit"]["glass"] == {"cool": "quiet.build(cool=True,roughness=.080)",
                                  "clear": "clear", "octant": "octant",
                                  "paired": "quiet.build(cool=True,roughness=.080) + turn.polish"}[case])
    assert set(r["parts"]) == set(base["parts"])
    assert all(v == base["parts"][k] for k, v in r["parts"].items() if k != "glass")
    assert not any(r["parts"]["sockets"]["checks"]["intersections"].values())
    assert r["parts"]["signal"]["cut"] == "kite"
    assert all(v == (hour != "day") for v in r["lights"].values()) and len(r["lights"]) == 8
    assert [r["natural"][k] for k in ("azimuth", "elevation", "energy")] == KEYS[hour]
    p = r["record"]["parameters"]
    assert p["fit"] == "wall ledge smalt octant kite cartridge".split()
    assert p["fittings"] == "pivots meridians valve staff buoys stand cleat reader".split()
    assert p["craft"] == ("transit sockets high spillway wake slivers azure wick rain hill spring "
                          "launch bracket footlight whitewater turnwake abutment roses ports race "
                          "ridge petals").split()
    assert p["focus"] == "chord" and p["spectrum"] == "quiet" and p["sub"] == 4
    assert p["flux_seed"] == 609 and p["groups"] and p["lamps"] == ["all"]
    assert p["dawn_key"] == ([22.5, 8.2] if hour == "dawn" else None)
    for key, stamp in r["source"].items():
        assert stamp == digest(LAB / "code/scenes/tide_gate" / key)
    assert set(r["files"]) == {hour + ".png", hour + ".exr",
                               *(hour + "-" + g + ".exr" for g in r["lightgroups"])}
    for name, stamp in r["files"].items():
        assert digest(path.parent / name) == stamp
    parse_png(path.with_suffix(".png").read_bytes())
    return r


def audit(rows, sites):
    info = snapshot()
    supplement = read(LAB / "sites-fourth.json")
    assert supplement["commonSites"] == digest(LAB / "sites.json")
    assert supplement["extension"] == digest(HERE / "fourth.py")
    assert supplement["geometry"] == sites["geometry"]["octant"]
    sites["cases"]["paired"] = supplement["registration"]
    sites["geometry"]["paired"] = supplement["geometry"]
    portable = read(LAB / "portable.json")
    assert portable["test"] == digest(HERE / "portable.py")
    assert all(digest(HERE.parent / name) == stamp for name, stamp in portable["sources"].items())
    assert portable["cases"]["control"]["info"]["drops"] == 0
    assert len(rows) == len(HOURS) * len(RECIPES)
    geo = {key: obj["record"]["geometry"] for key, obj in rows.items()}
    for hour in HOURS:
        entries = [rows[hour, name]["record"] for name in RECIPES]
        for tag in ("host", "water", "jewel"):
            assert len({q["geometry"][tag] for q in entries}) == 1, (hour, tag)
        assert all(q["parameters"] == entries[0]["parameters"] for q in entries)
        assert geo[hour, "clear"]["glass"] == geo[hour, "cool"]["glass"]
        assert geo[hour, "clear"]["glass"] != geo[hour, "octant"]["glass"]
        assert geo[hour, "paired"] == geo[hour, "octant"]
        check = portable["cases"][hour]
        assert check["contactEdges"] == 360
        assert check["info"] == rows[hour, "paired"]["parts"]["glass"]
        assert check["shapes"]["glass"] == geo[hour, "paired"]["glass"]
    for tag in ("water", "jewel"):
        assert len({q[tag] for q in geo.values()}) == 1
    for name in RECIPES:
        assert geo["day", name] == sites["geometry"][name]
        assert len({geo[hour, name]["glass"] for hour in HOURS}) == 1
    assert sites["size"] == [W, H] and sites["offset"] == list(OFFSET)
    # Revalidate the serialized masks, not only the script that generated them.
    _, nominal_masks, *_ = nominal()
    areas = dict(decode(sites["rows"]))
    assert all([list(r) for r in spans(mask)] == sites["rows"][name]
               for name, mask in areas.items())
    assert not np.any(areas["near"] & areas["far"])
    for tag in ("near", "far"):
        for case in RECIPES:
            expected = sites["cases"][case]["patches"][tag]
            assert areas[tag].sum() == expected["count"] > 45
            assert nominal_masks[tag].sum() == expected["nominal"]
            assert (nominal_masks[tag] ^ areas[tag]).sum() == expected["disagreement"] <= 2
    for path in (HERE / "sites.py", HERE / "registration.py", HERE / "reflection.py",
                 HERE.parents[1] / "signal/globe/trace.py", HERE.parents[1] / "signal/globe/rig.py"):
        assert digest(path) == sites["sources"][path.name], path.name
    assert len({r["record"]["runner"] for r in rows.values()}) == 1
    assert len({str(r["device"]) for r in rows.values()}) == 1
    return dict(snapshot=info, sitesSha256=digest(LAB / "sites.json"),
                supplementSha256=digest(LAB / "sites-fourth.json"),
                portableSha256=digest(LAB / "portable.json"),
                frames=len(rows), files=sum(len(r["files"]) for r in rows.values()),
                device=rows["day", "clear"]["device"],
                sourceGeometryPerHour="host, jewel and water match across all four arms")
