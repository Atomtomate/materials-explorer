"""Freeze the mask on the original harbour. Compare extinction before lighting."""
from argparse import ArgumentParser
from importlib import import_module
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from ..followup import cone, optics, opacity, spacing
from . import field
from .fixture import CAPTURE, CROP, ORIGINAL, hashes, load, sha, write

NAMES = ("ledge", "fold")
X0, Y0, X1, Y1 = CROP
SHAPE = Y1-Y0, X1-X0
Y, X = np.mgrid[Y0:Y1, X0:X1]


def rays():
    return opacity.rays(1024).reshape(288, 1024, 3)[Y0:Y1, X0:X1]


def hardware(package):
    """Cover every subray hit on the nested arcs and eastern tower."""
    port = import_module(package+".port")
    limb = import_module(package+".transit")
    hull = import_module(package+".joinery").Hull
    h = hull(None, {}, "Curves")
    limb.rings(h)
    port.pier(h, 30.8, True)
    bvh = BVHTree.FromPolygons(h.pts, h.faces)
    eye = Vector(cone.EYE)
    result = np.zeros(SHAPE, np.uint8)
    for dx in (-1/3, 0, 1/3):
        for dy in (-1/3, 0, 1/3):
            u, v = (X+.5+dx-512)*1.125/1024, (288-Y-.5-dy)*1.125/1024
            d = np.stack((u*np.sqrt(1+.012**2), 1-.012*v, .012+v), axis=-1).reshape(-1, 3)
            hit = [bvh.ray_cast(eye, Vector(q).normalized(), 100.)[0] is not None for q in d]
            result += np.asarray(hit).reshape(SHAPE)
    assert result.max() == 9
    return result


def near(flags, r):
    # Square neighbourhood, with clear padding.
    p = np.pad(flags, r)
    return np.lib.stride_tricks.sliding_window_view(p, (2*r+1, 2*r+1)).any(axis=(2, 3))


def areas(ledge, metal):
    """Use only the original opacity and the frozen mechanism, never the prints."""
    interior = (ledge >= .72) & ~near(ledge < .48, 4)
    outline = (ledge > .08) & (ledge < .70) & near(ledge < .04, 4)
    core = (X >= 791) & (X < 910) & (Y >= 33) & (Y < 118)
    tuft = (X >= 938) & (X < 992) & (Y >= 50) & (Y < 119)
    shelf = (X >= 785) & (X < 825) & (Y >= 103) & (Y < 125)
    # A full 3-sigma margin for the 5 px Gaussian. The shelf extends
    # close to the arm so keep a separate relaxed mask for print means.
    edge = (X >= X0+15) & (X < X1-15) & (Y >= Y0+15) & (Y < Y1-15)
    free = edge & ~near(metal > 0, 15)
    masks = dict(interior=interior & core & free, tuft=interior & tuft & free,
                 outline=outline & free, sky=~near(ledge > .01, 7) & free,
                 shelf=shelf & edge & ~near(metal > 0, 3),
                 crest=(X >= 875) & (X < 907) & (Y >= 34) & (Y < 58),
                 entire=free & (ledge >= .1))
    assert all(v.sum() >= 80 for v in masks.values()), {k:int(v.sum()) for k, v in masks.items()}
    return masks


def contour(a):
    # Last row with two consecutive substantial centre samples. Empty
    # columns interrupt a run. A 3-row band accepts +/-1 px of variation.
    m = (a[1:] >= .5) & (a[:-1] >= .5)
    rows = np.max(np.where(m, Y[1:], 0), axis=0)[785-X0:825-X0]
    valid = rows[rows > 0]
    def longest(width):
        best = n = 0
        for y in range(Y0, Y1):
            for hit in (rows >= y) & (rows <= y+width):
                n = n+1 if hit else 0
                best = max(best, n)
            n = 0
        return best
    return dict(columns=[785, 825], rows=rows.tolist(), empty=int((rows == 0).sum()),
                maxRun=longest(0), withinOne=longest(2), relief=float(np.ptp(valid)),
                span90=float(np.quantile(valid, .95)-np.quantile(valid, .05)))


def silhouette(image, points):
    result = {}
    canvas = np.zeros((288, 1024))
    canvas[Y0:Y1, X0:X1] = image
    for name, xy in points.items():
        x, y = np.asarray(xy).T
        assert np.all((x >= X0) & (y >= Y0) & (x < X1) & (y < Y1))
        result[name] = dict(toTenth=spacing.distance(canvas, xy, .1),
                            toHalf=spacing.distance(canvas, xy, .5),
                            mean=float(canvas[y, x].mean()), peak=float(canvas[y, x].max()))
    return dict(parts=result, shelf=contour(image), firstRow=int(Y0+np.flatnonzero(
                (image >= .5).sum(axis=1) >= 8).min()))


def measures(a, masks):
    def stats(x):
        return dict(mean=float(x.mean()), p10=float(np.quantile(x, .1)), median=float(np.median(x)),
                    p90=float(np.quantile(x, .9)))
    return {name:dict(T=stats(1-a[mask]), tau=stats(-np.log1p(-a[mask])),
                      underHalf=int((a[mask] < .5).sum())) for name, mask in masks.items()}


def projected(f, n, offset=0.):
    d = rays().reshape(-1, 3)
    p = np.broadcast_to(cone.EYE+[offset, 0, 0], d.shape)
    return 1-optics.integrate(f, p, d, n).reshape(SHAPE)


def run(folder):
    folder.mkdir(exist_ok=True, parents=True)
    file = folder/"probe.json"
    if file.exists():
        raise FileExistsError(file)
    host, _ = load()
    device = field.reset()
    fs = {k:field.density(k) for k in NAMES}
    report = dict(captures=CAPTURE, configured=device, version=bpy.app.version_string,
                  crop=CROP, source=hashes(*ORIGINAL, "fold.py", "fold_study/probe.py",
                  "fold_study/field.py", "fold_study/fixture.py", "followup/fixture.py",
                  "followup/opacity.py", "followup/spacing.py", "followup/optics.py", "followup/cone.py"),
                  support=field.support(), graphs=field.verify_builds(fs))
    foreground = hardware(host.__package__)
    points = spacing.silhouettes(host.__package__, True)
    result = {}
    arrays = {}
    for bank, f in fs.items():
        lo = projected(f, 80)
        hi = projected(f, 192)
        arrays[bank] = hi
        a = result[bank] = dict(shape=silhouette(hi, points), at80=silhouette(lo, points),
                                meanChange=float(np.abs(hi-lo).mean()),
                                maxChange=float(np.abs(hi-lo).max()))
        print(bank, a["shape"], flush=True)
    assert np.all(arrays["fold"] <= arrays["ledge"]+1e-6)
    masks = areas(arrays["ledge"], foreground)
    report["areas"] = {k:int(v.sum()) for k, v in masks.items()}
    report["metal"] = int((foreground > 0).sum())
    for name in NAMES:
        result[name]["measurements"] = measures(arrays[name], masks)
    arrays.update(masks, metal=foreground)
    report["views"] = result
    # A lateral check uses different centre rays. It keeps the same shader
    # coordinates, optics and field. These displaced views omit the harbour.
    report["offsets"] = {}
    for dx in (-12., 12.):
        ref, variant = [projected(fs[name], 80, dx) for name in NAMES]
        keep = (ref >= .72) & ~near(ref < .48, 4)
        assert np.all(variant <= ref+1e-6)
        report["offsets"][str(dx)] = dict(interior=int(keep.sum()), total=int(keep.size),
            original=float(ref[keep].mean()), changed=float(variant[keep].mean()),
            belowHalf=int((variant[keep] < .5).sum()))
    report["extinction"] = field.extinction(fs)
    report["arrays"] = {}
    for key, a in arrays.items():
        dtype = "<f4" if key in NAMES else "u1"
        dst = folder/(key+(".f32" if key in NAMES else ".u8"))
        a.astype(dtype).tofile(dst)
        report["arrays"][dst.name] = sha(dst)
    write(file, report)
    print("PASS", report["areas"], report["offsets"], flush=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folder", type=Path)
    run(parser.parse_args().folder)
