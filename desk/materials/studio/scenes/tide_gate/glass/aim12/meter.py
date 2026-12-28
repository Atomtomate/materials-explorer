"""Finite-source visibility, a relative gloss proxy, and the two moon paths."""
from collections import Counter
import math
import numpy as np
from mathutils import Vector

from .paths import Host, Camera, unit, dot, angle, reflect, disk, blocked
from .paths import OLD, RING, SHELL, DEW, IOR, EPS


BEARINGS = (("old", OLD), ("installed", RING))


def fresnel(c, index=IOR):
    c = np.clip(c, 0, 1)
    g = np.sqrt(1 - (1 - c*c) / index**2)
    s = (c - index*g)/(c + index*g)
    p = (g - index*c)/(g + index*c)
    return .5 * (s*s + p*p)


def gloss(view, light, normal, rough=.12):
    """Single-scatter isotropic GGX times incident cosine, in camera radiance units.

    Use a stated squared-roughness convention. This is a relative response
    integral, not a reconstruction of Cycles or of the print transform.
    """
    half = unit(view[:, None, :] + light[None, :, :])
    nh = dot(normal[:, None, :], half)
    nv, nl = dot(normal, view)[:, None], normal @ light.T
    assert min(nv.min(), nl.min()) > 0
    a2 = rough**4
    D = a2 / (math.pi * ((a2 - 1)*nh**2 + 1)**2)
    lam = lambda x: .5 * (np.sqrt(1 + a2 * (1 - x*x)/(x*x)) - 1)
    G = 1/(1 + lam(nv) + lam(nl))
    F = fresnel(dot(view[:, None, :], half))
    return D * F * G / (4 * nv)


def visible_out(host, points, directions):
    """Evaluate every ray against the same other surfaces and each meridian."""
    assert np.linalg.norm(points, axis=1).max() < .41
    assert np.max(angle(directions, host.axis)) < 12.
    shape = (len(points), len(directions))
    blocked_by = Counter()
    clear = np.zeros(shape, bool)
    ring = {name: np.ones(shape, bool) for name, _ in BEARINGS}
    # All triangles which intersect this family are retained in the tree.
    rays = [Vector(d) for d in directions]
    tree, tags, names = host.other
    hoops = [(ring[label], host.rings[key][0]) for label, key in BEARINGS]
    for i, p in enumerate(points):
        pos = Vector(p)
        for j, v in enumerate(rays):
            src = pos + v*EPS
            if host.shell.tree.ray_cast(src, v, 2.)[2] is not None:
                blocked_by[SHELL] += 1
                continue
            idx = tree.ray_cast(src, v, 1400.)[2]
            if idx is not None:
                blocked_by[names[tags[idx]]] += 1
                continue
            clear[i, j] = True
            for values, guard in hoops:
                if guard.ray_cast(src, v, 2.)[2] is not None:
                    values[i, j] = False
    return clear, ring, dict(blocked_by)


def sites(host, cam, n, target="east"):
    """Projected area samples, including partial pixels along the return edges."""
    shell = host.shell
    if isinstance(target, str):
        corners = cam.project(shell.xyz[shell.points])
        low = np.floor(corners.min(0) - .1).astype(int)
        high = np.ceil(corners.max(0) + .1).astype(int)
    else:
        centre = np.asarray(target)
        low, high = np.floor(centre-4).astype(int), np.ceil(centre+4).astype(int)
    y, x = np.indices(((high[1] - low[1])*n, (high[0] - low[0])*n)).reshape(2, -1)
    xy = np.column_stack((x, y))/n + low + .5/n
    rays = cam.ray(xy)
    coords, faces, points, normals = [], [], [], []
    for pos, ray in zip(xy, rays):
        hit = shell.first(cam.eye, ray)
        if hit is None:
            continue
        p, i = hit
        if isinstance(target, str) and i not in shell.east:
            continue
        if not isinstance(target, str) and np.linalg.norm(pos-centre) > 4:
            continue
        coords.append(pos)
        points.append(p)
        faces.append(i)
        normals.append(shell.norm(p,i))
    points, normals = np.array(points), np.array(normals)
    clear = {label: np.array([host.along([cam.eye, p], hoop) is None for p in points])
             for label, hoop in BEARINGS}
    return np.array(coords), np.array(faces), points, normals, clear


def sun(host, width=1280, n=8, nr=6, na=24, target="east", epochs=(22.5, 21.), elevation=8.2):
    cam = Camera(host.g, width)
    xy, faces, pts, normals, viewable = sites(host, cam, n, target)
    centre = cam.project(host.shell.centre) if isinstance(target, str) else target
    eyes = unit(cam.eye - pts)
    result = dict(width=width, height=cam.height, xy=centre.tolist(),
                  projectedBounds=[xy.min(0).tolist(), xy.max(0).tolist()],
                  sub=n, diskDirections=nr*na, points=len(pts),
                  areaPixels=len(pts)/(n*n), eyeClear={label:int(v.sum()) for label,v in viewable.items()},
                  byAzimuth={})
    for az in epochs:
        key = host.local_direction(az, elevation)
        angles = angle(reflect(-eyes, normals), key)
        beam = disk(key, host.radius, nr, na)
        clear, hoop, reason = visible_out(host, pts, beam)
        response = gloss(eyes, beam, normals, .12 if isinstance(target, str) else .018)
        labels = {}
        for label, _ in BEARINGS:
            can_see = viewable[label][:, None] & clear & hoop[label]
            weights = (response * can_see).mean(axis=1)
            visible = can_see.mean(axis=1)
            groups = {}
            if isinstance(target, str):
                for face in host.shell.east:
                    group = faces == face
                    groups[str(int(face))] = dict(areaPixels=float(group.sum()/n**2),
                        clearFraction=float(can_see[group].mean()),
                        response=float(weights[group].sum()/n**2))
            yx = np.floor(xy).astype(int) @ np.array([1, width])
            unique, index = np.unique(yx, return_inverse=True)
            summed = np.bincount(index, weights)/(n*n)
            top = int(unique[summed.argmax()])
            labels[label] = dict(visibleFraction=float(can_see.mean()), fullyVisible=int((visible==1).sum()),
                            partial=int(((visible>0)&(visible<1)).sum()), fullyBlocked=int((visible==0).sum()),
                            geometricAreaPx=float(visible.sum()/n**2),
                            response=float(weights.sum()/n**2), peakPixelResponse=float(summed.max()),
                            peakPixel=[top%width, top//width], perTriangle=groups,
                            meridianBlocked=int(np.count_nonzero(clear & ~hoop[label])),
                            exactMirrorWithinDisc=int(np.count_nonzero((angles<=host.radius)&viewable[label])))
        result["byAzimuth"][str(az)] = dict(
            angleDeg=[float(np.min(angles)), float(np.median(angles)), float(np.max(angles))],
            allRays=int(clear.size), fixedBlockers=reason, responseUnmasked=float(response.mean(1).sum()/n**2),
            **labels)
    if len(epochs) == 2:
        ref, now = (result["byAzimuth"][str(x)] for x in epochs)
        result["ratios"] = dict(angularOnly=now["responseUnmasked"]/ref["responseUnmasked"],
            finalOverOriginal=now["installed"]["response"]/ref["old"]["response"],
            peakOverOriginal=now["installed"]["peakPixelResponse"]/ref["old"]["peakPixelResponse"])
    return result


def moon(host, width=1280, n=1):
    cam = Camera(host.g, width)
    # First seen at (179, 274) inside the accepted (60, 0) native crop.
    centre = np.array([239.5, 274.5])*width/1280
    r = 4*width/1280
    y, x = np.indices((12*n,12*n)).reshape(2,-1)
    xy = np.column_stack((x,y))/n + np.floor(centre) - 6 + .5/n
    xy = xy[np.linalg.norm(xy-centre,axis=1) <= r+1.e-10]
    rays = cam.ray(xy)
    disc = disk(host.axis, host.radius, 8, 48)
    record = dict(width=width, height=cam.height, registration=centre.tolist(), sub=n,
                  sampled=len(xy), diskRadiusDeg=host.radius, diskDirections=len(disc))
    for label, second in (("rearInner", False), ("rearOuter", True)):
        best, table = {}, {}
        checks = {name: [] for name, _ in BEARINGS}
        for at, ray in zip(xy, rays):
            solution = host.shell.path(cam.eye, ray, second)
            if solution is None:
                continue
            points, surfaces, d = solution
            err = float(angle(d, host.axis))
            for name, hoop in BEARINGS:
                obstruction = host.along(points, hoop) or host.external(points[-1], d, hoop)
                row = dict(sensor=at.tolist(), errorDeg=err, blocker=obstruction)
                checks[name].append(row)
                if obstruction is None and (name not in best or err < best[name]["errorDeg"]):
                    best[name] = dict(**row, materials=surfaces,
                        pathMm=(np.array(points[1:])*1000).round(5).tolist())
        for name, hoop in BEARINGS:
            observation = checks[name]
            exact = [q for q in observation if q["blocker"] is None and q["errorDeg"] <= host.radius]
            seen = best.get(name)
            if seen is not None:
                point = np.array(seen["pathMm"][-1])*.001
                seen["exitDiscClear"] = sum(host.external(point,d,hoop) is None for d in disc)
            table[name] = dict(pathCount=len(observation),
                               blockers=dict(Counter(q["blocker"] for q in observation if q["blocker"])),
                               clear=int(sum(q["blocker"] is None for q in observation)),
                               exactCount=len(exact), areaPixels=len(exact)/n**2,
                               passing=[q["sensor"] for q in exact] if n == 1 else None, nearest=seen)
        record[label] = table
    return record
