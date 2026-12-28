"""Register the field tests to the actual model-9 glass, scale and larger star.

Run only after the single render worker. No image is read. The centre of each
pixel is tested against the housing and both glass faces using T5's local BVH.
The continuation through the back is an ideal specular direction only.
"""
from collections import Counter
import json
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

from ...signal.globe import trace
from . import reflection
from .run import LAB, HOST, CASES, assemble, load, read, digest
from .registration import (FULL, OFFSET, W, H, N, R, POINTS, DIRECTIONS, nominal, spans,
                           dilation, polar)


def behind(scene, tree, graph, transform, path):
    """First geometry beyond a four-interface specular path, ignoring airborne volumes."""
    hit = path.hit
    glass = trace.refract(path.last, hit.n, 1 / N)
    fourth = tree.first(hit.p + trace.EPS * glass, glass)
    if fourth is None or fourth.obj != trace.SHELL:
        return "Other exit"
    ray = trace.refract(glass, fourth.n, N)
    if ray is None:
        return "TIR"
    v = (transform.to_3x3() @ ray).normalized()
    p = transform @ fourth.p + v * 1.e-5
    for _ in range(24):
        found, q, _, _, obj, _ = scene.ray_cast(graph, p, v, distance=scene.camera.data.clip_end)
        if not found:
            return "No solid hit within the camera range"
        if obj.name.startswith("T1 · ") or obj.hide_render or not obj.visible_camera:
            p = q + v * 1.e-4
        else:
            return obj.name
    raise AssertionError("Unexpected stack of volume boundaries")


def trace_case(scene, case, camera, candidates, theta, inside, rays):
    eye = trace.Sensor(scene)
    scale = FULL[0] / trace.rig.W
    assert scale == FULL[1] / trace.rig.H and tuple(POINTS.items()) == tuple(trace.POINTS.items())
    assert np.max(abs(np.asarray(eye.o) - camera.eye)) < 2.e-6
    for x, y in ((0, 0), (W - 1, H - 1), (228, 188)):
        ray = eye.ray((x + OFFSET[0] + .5) / scale, (y + OFFSET[1] + .5) / scale)
        assert np.max(abs(rays[y, x] - np.array(ray))) < 1.e-6
    tree = trace.Tree(scene, trace.SELECT + ("T0 · Rose sockets",))
    graph = bpy.context.evaluated_depsgraph_get()
    transform = scene.objects[trace.ROSE].matrix_world
    bare = {k: eye.project(pt) for k, pt in POINTS.items()}
    select = np.logical_or.reduce([v for k, v in candidates.items() if k != "control"])
    # Include the potential sites of all eight small returns. Use the same
    # rays on every fit, including the ones with no return. Exclude hardware.
    depth = -(rays * camera.eye).sum(axis=-1)
    disc = depth**2 - camera.eye @ camera.eye + R**2
    entry = camera.eye + rays * (depth - np.sqrt(np.maximum(0, disc)))[..., None]
    _, azimuth = polar(entry)
    delta = abs((azimuth - 6.25 + 22.5) % 45 - 22.5)
    select |= (disc > 0) & (theta >= 62) & (theta <= 70.5) & (delta < 5)
    select = dilation(select, 4)
    backdrop = np.logical_or.reduce([candidates[k] for k in ("gaps", "blueBeyond", "canopy", "ledge")])
    labels = ["surface", "back", "window", "stone", "witness", "near", "far", "return",
              "frontHardware", "eastReturn"]
    sample = {k: np.zeros((H, W), bool) for k in labels}
    geometry = np.full((H, W), "", object)
    facets, returns = Counter(), Counter()
    for y, x in zip(*np.where(select)):
        d = eye.ray((x + OFFSET[0] + .5) / scale, (y + OFFSET[1] + .5) / scale)
        # Keep the shoulder test on the first interface. No inward ray needed
        # on the very oblique lip, which may have total internal reflection.
        if inside[y, x]:
            path = tree.through(eye.o, d)
            front = path.entry
        else:
            front = tree.first(eye.o, d)
        if front is None or front.obj != trace.SHELL:
            sample["frontHardware"][y, x] = True
            continue
        sample["surface"][y, x] = True
        if front.mat == "Glass · Octant return":
            sample["return"][y, x] = True
            _, az = polar(np.asarray(front.p))
            returns[DIRECTIONS[round((float(az) - 6.25) / 45) % 8]] += 1
            if abs(az - 6.25) < 3.:
                sample["eastReturn"][y, x] = True
        if not inside[y, x] or not path.exit or not path.hit:
            continue
        if front.mat == path.exit.mat == "Glass · Window":
            sample["window"][y, x] = True
        hit = path.hit
        if hit.obj == trace.ROSE:
            sample["stone"][y, x] = True
            facets[hit.mat] += 1
        elif hit.obj == trace.IVORY:
            sample["witness"][y, x] = True
            for name, anchor in bare.items():
                sample[name][y, x] = (eye.project(hit.p) - anchor).length <= trace.R
        elif hit.obj == trace.SHELL:
            sample["back"][y, x] = True
            if backdrop[y, x] and case == "clear":
                geometry[y, x] = behind(scene, tree, graph, transform, path)
    checks = {}
    for key in POINTS:
        mask = sample[key]
        checks[key] = dict(count=int(mask.sum()), nominal=int(candidates[key].sum()),
                           disagreement=int(np.count_nonzero(mask ^ candidates[key])),
                           polarDeg=[float(theta[mask].min()), float(theta[mask].max())])
        assert checks[key]["disagreement"] <= 2 and mask.sum() > 45
        assert np.all(sample["window"][mask])
    assert np.all(sample["window"][sample["stone"]])
    assert np.all(sample["stone"][candidates["core"]])
    assert (case == "octant") == bool(sample["return"].any())
    stats = dict(counts={k: int(v.sum()) for k, v in sample.items()}, patches=checks,
                 facets=dict(facets), visibleReturns=dict(returns), rosemaskVsBelt=int((sample["stone"] ^ candidates["belt"]).sum()))
    stats["moon"] = reflection.geometry(scene, tree, eye, scale, read(HOST / "night.json")["natural"])
    print("Registered", case, stats["counts"], flush=True)
    return sample, geometry, stats


def combine(masks, backgrounds, expected, k):
    source = masks["clear"]
    for tag in ("near", "far", "stone", "witness", "window"):
        assert all(np.array_equal(source[tag], m[tag]) for m in masks.values()), tag
    surface, back = [np.logical_and.reduce([m[k] for m in masks.values()]) for k in ("surface", "back")]
    star = source["stone"]
    regions = {name: source[name] for name in ("near", "far", "stone")}
    for tag in ("arms", "tips", "inner", "core"):
        regions[tag] = expected[tag] & star
    regions["outer"] = expected["outer"] & back
    regions["gaps"] = expected["gaps"] & ~dilation(~back, 2)
    for tag in ("blueBeyond", "canopy", "ledge"):
        regions[tag] = expected[tag] & ~dilation(~back, 1)
    for tag in ("left", "right", "dayMirror", "dawnMirror", "nightMirror"):
        regions[tag] = expected[tag] & surface
    east = masks["octant"]["eastReturn"]
    assert east.any()
    regions["allReturns"] = masks["octant"]["return"] & surface
    regions["eastReturn"] = east & surface
    regions["eastNeighbour"] = dilation(east, 4) & ~dilation(east, 1) & surface
    regions["control"] = expected["control"]
    for i, name in enumerate(DIRECTIONS):
        for tag in ("tips", "inner", "outer", "blueBeyond"):
            regions[name + "." + tag] = regions[tag] & (k == i)
    counts = {name: int(mask.sum()) for name, mask in regions.items()}
    assert min(counts.values()) > 0, counts
    print("Common regions", counts, flush=True)
    field = {tag: dict(Counter(backgrounds[regions[tag]].tolist()))
             for tag in ("gaps", "blueBeyond", "canopy", "ledge")}
    assert not any("" in rec for rec in field.values())
    return regions, field


def main():
    exp = load(LAB, HOST)
    camera, expected, k, theta, inside, rays = nominal()
    masks, stats, signatures = {}, {}, {}
    for case in CASES:
        scene, rec = assemble(exp, HOST, "day", case)
        signatures[case] = rec["record"]["geometry"]
        assert signatures[case] == read(LAB / "frames" / case / "day.json")["record"]["geometry"]
        masks[case], bg, stats[case] = trace_case(scene, case, camera, expected, theta, inside, rays)
        if case == "clear":
            background = bg
    regions, field = combine(masks, background, expected, k)
    checks = dict(geometry=signatures, cases=stats, behind=field, offset=OFFSET, size=[W, H],
                  rows={k: list(spans(mask)) for k, mask in regions.items()},
                  sources={Path(f).name: digest(f) for f in [__file__, reflection.__file__, trace.__file__,
                      trace.rig.__file__, Path(__file__).with_name("registration.py")]})
    (LAB / "sites.json").write_text(json.dumps(checks, indent=1, ensure_ascii=False,
                                allow_nan=False) + "\n", encoding="utf-8")
    print("Model 9 regions saved", field)


if __name__ == "__main__":
    main()
