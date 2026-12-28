"""Numerically check the installed meridian with the accepted glass. CPU only."""
from pathlib import Path
import math
import numpy as np
import bpy
import cycles_device

from . import paths, meter, pack, prepare
from .paths import Host, Camera, unit, dot, angle, reflect, RING, OLD, SHELL, DEW
from .prepare import read, digest, dump, check, LAB


def centre_info(host):
    shell = host.shell
    camera = Camera(host.g)
    p = shell.centre
    normal = unit(shell.normal[shell.east].mean(0))
    reflected = reflect(unit(p-camera.eye), normal)
    axis = np.asarray(host.g["objectToWorld"])[:3,:3] @ reflected
    target = np.degrees([np.arctan2(axis[0], axis[1]), np.arcsin(axis[2])])
    right = []
    for face in shell.east:
        q = shell.tri[face].mean(0)
        ray = reflect(unit(q-camera.eye), shell.normal[face])
        direct = {}
        for az in (21., 22.5):
            source = host.local_direction(az, 8.2)
            direct[str(az)] = dict(errorDeg=float(angle(ray, source)),
                                  installed=host.external(q, source, RING),
                                  prior=host.external(q, source, OLD))
        right.append(dict(face=int(face), centreMm=(1000*q).tolist(), direct=direct))
    return dict(localCentreMm=(1000*p).tolist(), meanMirrorAzEl=target.tolist(),faces=right,
                nominalSolarRadius=host.radius, roughness=host.rec["parts"]["glass"]["bevelRoughness"])


def day_probe(host):
    cam = Camera(host.g)
    q = .398 * unit(unit(cam.eye) + host.axis)
    for _ in range(24):
        q = .398 * unit(unit(cam.eye - q) + host.axis)
    return meter.sun(host, width=1280, n=3, nr=4, na=16,
                     target=cam.project(q), epochs=(38.,), elevation=37.)


def provenance():
    check()
    reports = [read(LAB / (h+".json")) for h in pack.MOODS]
    for r in reports:
        assert r["harness"] == digest(pack.__file__)
        assert r["flags"] == pack.FLAGS
        assert r["requestedCalls"] == ["glass"]
        assert r["snapshot"] == digest(LAB / "snapshot.json")
        assert r["parts"]["sockets"]["checks"]["centralAxisMM"] == [[373.05,382.,398.,399.96,400.]] * 2
    important = (SHELL, DEW, RING, OLD, "Signal · Wind rose", "T0 · Rose sockets", "T0 · Polar mounts")
    shapes = [{o["name"]:o["geometry"] for o in r["geometry"]["objects"] if o["name"] in important}
              for r in reports]
    assert len(shapes[0]) == len(important) and shapes[0] == shapes[1] == shapes[2]
    assert shapes[0][RING] != shapes[0][OLD]
    assert all(r["geometry"]["camera"] == reports[0]["geometry"]["camera"] for r in reports)
    return dict(sharedGeometry=shapes[0], receipts={r["mood"]:digest(LAB / (r["mood"]+".json"))
                for r in reports}, scripts={Path(f).name:digest(f) for f in (
                __file__, meter.__file__, paths.__file__, prepare.__file__, pack.__file__)},
                snapshot=digest(LAB / "snapshot.json"), flags=pack.FLAGS)


def main():
    cycles_device.configure(bpy.context.scene)
    out = dict(provenance=provenance())
    host = Host("dawn")
    out["dawn"] = dict(assembly=host.stats(), facet=centre_info(host), tests={})
    for w,n,nr,na in ((1280,1,6,24), (1280,8,6,24), (1280,12,8,32), (1024,8,6,24)):
        r = meter.sun(host, width=w, n=n, nr=nr, na=na)
        out["dawn"]["tests"][f"{w}/{n}"] = r
        print("Dawn", w, n, r["areaPixels"], r["ratios"],
              r["byAzimuth"]["21.0"]["installed"]["visibleFraction"], flush=True)
    lo, hi = (out["dawn"]["tests"]["1280/"+k] for k in ("8", "12"))
    err = abs(hi["ratios"]["finalOverOriginal"] - lo["ratios"]["finalOverOriginal"])
    assert err < .01
    out["dawn"]["refinementAbsoluteChange"] = err
    del host
    host = Host("night")
    out["night"] = dict(assembly=host.stats(), tests={})
    for w,n in ((1280,1), (1024,1), (1280,8), (1024,4)):
        r = meter.moon(host, w, n)
        out["night"]["tests"][f"{w}/{n}"] = r
        print("Moon", w, n, [r[key]["installed"]["exactCount"] for key in ("rearInner","rearOuter")], flush=True)
    del host
    host = Host("day")
    out["day"] = dict(assembly=host.stats(), smooth=day_probe(host))
    dest = LAB / "paths.json"
    dump(dest, out)
    assert read(dest) == out
    print("Verified the three source conditions and saved", dest, flush=True)


if __name__ == "__main__":
    main()
