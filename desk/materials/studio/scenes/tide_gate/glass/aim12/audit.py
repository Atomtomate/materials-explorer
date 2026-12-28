"""Verify the frozen assemblies, T4 controls and native 21 degree crop."""
from pathlib import Path
import subprocess
import numpy as np
from PIL import Image

from ..probes.measure import read as exr, Y
from .prepare import LAB, TOPIC, check, digest, read, dump

HERE = Path(__file__).parent
ACCEPTED = LAB.parent / "lock9"


def edges(ids):
    d = np.concatenate([ids[:,[i,(i+1)%3]] for i in range(3)])
    pairs = set(map(tuple, d.tolist()))
    assert len(pairs) == len(d)
    return {(a,b) for a,b in pairs if (b,a) not in pairs}


def shell_check():
    scene = read(LAB / "dawn.json")
    records = {o["name"]:o for o in scene["geometry"]["objects"]}
    glass, dew = records["Glass · Hollow crown"], records["Glass · Dew"]
    a, b = glass["tag"]+"_", dew["tag"]+"_"
    with np.load(LAB / "dawn.npz") as parts:
        xyz, ids, slots = parts[a+"xyz"], parts[a+"ids"], parts[a+"slots"]
        normals = parts[a+"corner"]
        water, triangles = parts[b+"xyz"], parts[b+"ids"]
    assert not edges(ids)
    face = glass["material"].index("Glass · Wetted crown")
    glass_contact = edges(ids[slots == face])
    water_contact = edges(triangles)
    assert len(glass_contact) == len(water_contact) == 360
    # Match the complete contact segments, not just point counts.
    seg = np.array([[xyz[i],xyz[j]] for i,j in glass_contact])
    w = np.array([[water[i],water[j]] for i,j in water_contact])
    distances = np.stack([np.linalg.norm(seg[:,None]-v[None,:],axis=-1).max(axis=-1)
                          for v in (w,w[:,::-1])]).min(axis=0)
    assert np.all(distances.min(0) < .000001) and np.all(distances.min(1) < .000001)
    assert np.unique(distances.argmin(1)).size == 360
    assert np.isfinite(normals).all() and np.abs(np.linalg.norm(normals,axis=-1)-1).max() < 1.e-4
    p,q,r = xyz[ids].transpose(1,0,2)
    geo = np.cross(q-p,r-p)
    geo /= np.linalg.norm(geo,axis=-1,keepdims=True)
    orientation = np.sum(geo*p,axis=1)/np.linalg.norm(p,axis=1)
    orientation *= np.where(np.linalg.norm(p,axis=1)>.390,1,-1)
    shade = np.sum(geo[:,None,:]*normals,axis=2)
    assert orientation.min() > .84 and shade.min() > .84
    rad = np.linalg.norm(xyz,axis=1)*1000
    wet = np.linalg.norm(water,axis=1)*1000
    assert rad.min()>.378*1000 and rad.max()<402 and wet.max()<409
    assert len(set(np.where(slots == glass["material"].index("Glass · Octant return"))[0])) == 16
    return dict(boundary=0, contacts=len(glass_contact), maxMismatchMicrons=float(distances.min(1).max()*1e6),
                minNormalRadialCos=float(orientation.min()), minShadingToTriangleCos=float(shade.min()),
                vertexSpanMm=[float(rad.min()),float(rad.max())], waterMaxMm=float(wet.max()),
                sockets=scene["parts"]["sockets"]["checks"])


def geometric():
    check()
    r = read(LAB / "paths.json")
    for path, want in r["provenance"]["scripts"].items():
        assert digest(HERE / path) == want
    for hour,want in r["provenance"]["receipts"].items():
        file = LAB / (hour+".json")
        assert digest(file) == want
        body = read(file)
        assert digest(file.with_suffix(".npz")) == body["archive"]
        assert body["settings"]["linear_print"] and body["settings"]["dawn_key"] == [21., 8.2]
        assert body["fit"]["glass"] == "cool_return.build"
        assert body["frozenFit"]["glass"] == "octant" and body["requestedCalls"] == ["glass"]
        assert body["parts"]["bow"]["bearingRad"] == -1.10
        assert all(v == (hour!="day") for v in body["lights"].values())
    old = read(ACCEPTED / "sites-fourth.json")
    reg = read(LAB / "regions.json")
    assert reg["script"] == digest(HERE / "regions.py")
    assert reg["dawn"] == digest(LAB / "dawn.json")
    old_mask = read(ACCEPTED / "sites.json")
    assert old["commonSites"] == digest(ACCEPTED / "sites.json")
    old_east = [(x+60,y) for y,a,b in old_mask["rows"]["eastReturn"] for x in range(a,b)]
    assert old_east == list(map(tuple, reg["returnPixels"]))
    assert len(old_east) == 11
    for variant, data in r["dawn"]["tests"].items():
        for az, test in data["byAzimuth"].items():
            assert test["installed"] == test["old"]
            assert test["installed"]["meridianBlocked"] == 0
            assert test["installed"]["visibleFraction"] > .5
            assert test["angleDeg"][0] > .325 if az == "21.0" else test["angleDeg"][-1] < .325
        assert .27 < data["ratios"]["finalOverOriginal"] < .34
    assert r["day"]["smooth"]["byAzimuth"]["38.0"]["installed"]["visibleFraction"] == 1.
    moon = r["night"]["tests"]
    counts = {}
    for branch in ("rearInner","rearOuter"):
        for key, data in moon.items():
            a = data[branch]
            assert a["installed"] == a["old"], key
            assert a["installed"]["nearest"]["exitDiscClear"] == data["diskDirections"]
        new = moon["1280/1"][branch]["installed"]
        prior = old["registration"]["moon"][branch]
        registered = {(x+60, y) for x,y in prior["insideDisc"]}
        assert registered == {(int(x),int(y)) for x,y in new["passing"]}
        assert new["clear"] == prior["housingClear"]
        assert new["exactCount"] == 3
        counts[branch] = [list(pair) for pair in sorted(registered)]
    return dict(geometry=shell_check(), legacyMoonSensorPixels=counts,
                identicalMeridianTests=True, legacyReturnMaskUnchanged=True,
                reference=digest(ACCEPTED/"sites-fourth.json"), solutions=digest(LAB/"paths.json"),
                regions=digest(LAB/"regions.json"))


def observation():
    dest = LAB / "edge"
    rec = read(dest / "dawn.json")
    assert rec["registered"] == digest(LAB / "dawn.json")
    assert rec["test"] == digest(HERE/"crop.py")
    assert all(digest(dest/k) == v for k,v in rec["files"].items())
    assert len(rec["files"]) == 3 and rec["settings"]["linear_print"]
    assert rec["natural"]["azimuth"] == 21 and rec["natural"]["elevation"] == 8.2
    reg = read(LAB/"regions.json")
    assert rec["clip"] == reg["frame"] and rec["size"] == [96,80]
    assert rec["samples"] == 80 and rec["seed"] == 1827
    width, height = rec["size"]
    x0,y0,_,_ = rec["clip"]
    solar = exr(dest/"dawn.exr", width, height) @ Y
    denoised = exr(dest/"dawn-print.exr", width, height) @ Y
    png = dest/"dawn.png"
    buf = subprocess.check_output(["node", str(TOPIC/"blind9/display.cjs"),str(png),str(width),str(height)])
    high = np.frombuffer(buf,"<u2").reshape(height,width,3)
    with Image.open(png) as picture:
        assert np.array_equal(high//256, np.array(picture))
    printed = high.astype(float)/257 @ Y
    def patch(points):
        u,v = np.array(points).T
        x,y = u-x0,v-y0
        assert x.min() >= 0 and y.min() >= 0 and x.max()<width and y.max()<height
        raw, color, clean = solar[y,x], printed[y,x], denoised[y,x]
        def stat(z):
            return {k:float(f(z)) for k,f in (("mean",np.mean),("median",np.median),("peak",np.max))}
        return dict(count=len(x), linear=stat(raw), denoisedLinear=stat(clean), printY=stat(color),
                    above220=int((color>220).sum()), rawAbove2=int((raw>2.).sum()),
                    byPixel=[[int(u[i]),int(v[i]),float(raw[i]),float(clean[i]),float(color[i])]
                             for i in range(len(x))])
    a,b = patch(reg["returnPixels"]), patch(reg["neighbours"])
    return dict(returnFace=a, neighbours=b, printMedianDifference=a["printY"]["median"]-b["printY"]["median"],
                receipt=digest(dest/"dawn.json"), crop=rec["clip"], seed=rec["seed"],
                samples=rec["samples"], device=rec["device"], display="AgX Medium High Contrast, 0 EV")


if __name__ == "__main__":
    report = geometric()
    report["crop"] = observation()
    report["reader"] = digest(__file__)
    dump(LAB/"proof.json", report)
    assert read(LAB/"proof.json") == report
    print("Verified source, assembly, geometry, two moon paths, three crop files and registered print.")
    for name in ("returnFace", "neighbours"):
        print(name, {k:v for k,v in report["crop"][name].items() if k != "byPixel"})
