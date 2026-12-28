"""Two equal-integral optical controls, with no change to the host or any render."""
from argparse import ArgumentParser
from pathlib import Path
import numpy as np
from ..followup import cone, optics
from . import field, probe
from .fixture import CROP, hashes, read, sha, write


def run(folder):
    file = folder/"even.json"
    if file.exists():
        raise FileExistsError(file)
    rec = read(folder/"probe.json")
    assert hashes(*rec["source"]) == rec["source"] and tuple(rec["crop"]) == CROP
    for name, digest in rec["arrays"].items():
        assert sha(folder/name) == digest
    device = field.reset()
    assert device == rec["configured"]
    baseline = field.density("ledge")
    assert baseline.fingerprint == rec["graphs"]["ledge"][0]
    d = probe.rays().reshape(-1, 3)
    p = np.broadcast_to(cone.EYE, d.shape)
    rows = baseline.bounds
    coeff = np.asarray(rec["extinction"]["perLobeMean"])
    ratio = coeff[1]/coeff[0]
    uniform = np.ones_like(ratio)
    uniform[20:] = rec["extinction"]["squareMetres"]["east"]["ratio"]
    assert np.allclose(coeff[0]*ratio, coeff[1])
    assert abs(coeff[0]@uniform-coeff[1].sum()) < 1e-8
    depths = []
    for row in rows:
        baseline.bounds = [row]
        t = optics.integrate(baseline, p, d, 192)
        assert np.all(t > 0)
        depths.append(-np.log(t))
    depths = np.asarray(depths)
    assert not np.any(depths[:20])

    def image(r):
        return (-np.expm1(-(r@depths))).reshape(probe.SHAPE)

    def sample(k):
        return np.fromfile(folder/(k+".f32"), "<f4").astype(float).reshape(probe.SHAPE)

    original = image(np.ones_like(ratio))
    changed = sample("fold")
    check = float(np.max(np.abs(original-sample("ledge"))))
    assert check < 1e-6
    masks = {k:np.fromfile(folder/(k+".u8"), "u1").reshape(probe.SHAPE) > 0
             for k in ("interior", "tuft", "shelf", "entire")}
    out = dict(probe=sha(folder/"probe.json"), source=hashes("fold_study/even.py"),
               configured=device, maxError=check, uniform=uniform.tolist(), perLobe=ratio.tolist(),
               westNonzero=int(np.count_nonzero(depths[:20])), results={})
    for key, a in (("ledge", original), ("east", image(uniform)),
                   ("perLobe", image(ratio)), ("fold", changed)):
        assert np.all(a <= original+1e-6)
        shelf = probe.contour(a)
        measures = probe.measures(a, masks)
        for k, ids in masks.items():
            measures[k]["maxT"] = float(1-a[ids].min())
            measures[k]["meanAbsoluteOpacityDeltaFromFold"] = float(np.abs(a[ids]-changed[ids]).mean())
        out["results"][key] = dict(shelf=shelf, areas=measures)
        print(key, "base within 1 px", shelf["withinOne"], "interior T", measures["interior"]["T"],
              "below half opacity", measures["interior"]["underHalf"], flush=True)
    write(file, out)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    run(p.parse_args().folder)
