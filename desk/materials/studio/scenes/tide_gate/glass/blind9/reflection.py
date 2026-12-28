"""Post-hoc cause check for the lower-left glint seen at night.

The measured light group includes both sky and moon. The separate construction
asks whether a central specular ray even has a clear path to the moon disc.
It does not estimate the contributions of these paths to the rendered pixel.
"""
import math
import numpy as np


SPOT = (179, 274)


def sample(total, rgb, groups):
    """Report one fixed 4 px radius disc and the provenance of its raw peak."""
    from ..probes.measure import Y
    row, col = np.ogrid[:total.shape[0], :total.shape[1]]
    mask = np.hypot(col - SPOT[0], row - SPOT[1]) <= 4.
    assert mask.sum() == 49
    pos = np.flatnonzero(mask)
    y = total[mask] @ Y
    peak = int(y.argmax())
    j, i = np.unravel_index(pos[peak], mask.shape)
    displayed = rgb[mask] @ Y
    peak_groups = {name: float((source @ Y)[peak]) for name, source in groups.items()}
    energy_groups = {name: float((source @ Y).sum()) for name, source in groups.items()}
    assert abs(sum(peak_groups.values()) - y[peak]) < 1.e-5 * (1 + y[peak])
    return dict(peakAt=[int(i), int(j)], count=len(y), peakY=float(y[peak]), sumY=float(y.sum()),
                fractionFromPeak=float(y[peak]/y.sum()), peakGroups=peak_groups, sumGroups=energy_groups,
                peakNaturalShare=float(peak_groups["Natural"]/y[peak]),
                peakPrintY=float(displayed.max()), above160=int((displayed > 160).sum()))


def subset(source):
    row, col = np.ogrid[:source.shape[0], :source.shape[1]]
    return source[np.hypot(col - SPOT[0], row - SPOT[1]) <= 4.]


def geometry(scene, tree, eye, scale, moon):
    """Use the night source direction in the otherwise identical instrument assembly."""
    from mathutils import Vector
    from ...signal.globe import trace
    from .registration import N, OFFSET
    transform = scene.objects[trace.ROSE].matrix_world
    light = (transform.inverted().to_3x3() @ Vector(moon["direction"])).normalized()
    radius = moon["angle"] / 2
    assert moon["source"].endswith("Moon") and abs(radius - .78) < .001

    def trace_one(x, y, outer):
        d = eye.ray((x + OFFSET[0] + .5)/scale, (y + OFFSET[1] + .5)/scale)
        path = tree.through(eye.o, d)
        hit, v = path.hit, path.last
        if not path.exit or not hit or hit.obj != trace.SHELL:
            return dict(obstructed=hit.obj if hit else "miss")
        surfaces = [path.entry.mat, path.exit.mat, hit.mat]
        first_back = tuple(hit.p)
        actions = ["mirror", 1/N, N] if not outer else [1/N, "mirror", N, 1/N, N]
        for j, action in enumerate(actions):
            if action == "mirror":
                v = (v - 2 * v.dot(hit.n) * hit.n).normalized()
            else:
                v = trace.refract(v, hit.n, action)
                if v is None:
                    return dict(obstructed="TIR")
            next_hit = tree.first(hit.p + trace.EPS*v, v)
            if j < len(actions)-1:
                if not next_hit or next_hit.obj != trace.SHELL:
                    return dict(obstructed=next_hit.obj if next_hit else "miss")
                hit = next_hit
                surfaces.append(hit.mat)
            elif next_hit:
                return dict(obstructed=next_hit.obj)
        angle = math.degrees(math.acos(max(-1., min(1., v.dot(light)))))
        return dict(errorDeg=angle, inDisc=bool(angle <= radius), surfaces=surfaces,
                    backMm=[round(n*1000, 3) for n in first_back],
                    leaveMm=[round(n*1000, 3) for n in hit.p])

    result = {"radiusDeg": radius, "centre": list(SPOT)}
    for label, outer in (("rearInner", False), ("rearOuter", True)):
        paths = {(x, y): trace_one(x, y, outer)
                 for x in range(SPOT[0]-4, SPOT[0]+5) for y in range(SPOT[1]-4, SPOT[1]+5)
                 if math.hypot(x-SPOT[0], y-SPOT[1]) <= 4}
        clear = [k for k, p in paths.items() if "errorDeg" in p]
        live = [k for k in clear if paths[k]["inDisc"]]
        nearest = min(clear, key=lambda k: paths[k]["errorDeg"]) if clear else None
        result[label] = dict(tested=len(paths), housingClear=len(clear), insideDisc=live,
                             closest=nearest, peakRay=paths[SPOT],
                             closestRay=paths[nearest] if nearest else None)
    return result
