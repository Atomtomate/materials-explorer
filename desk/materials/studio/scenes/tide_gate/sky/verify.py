"""Blender contract, continuous solar-cone clearance and handoff checks."""
import argparse
from hashlib import sha256
from itertools import product
import json
from math import cos, radians, sin, sqrt
from pathlib import Path

import bpy
import cycles_device
from . import module

ROOT = Path(__file__).parent


def geometry():
    # A plane x=u*y is tangent to the circular cone if |dx-u*dy|/sqrt(1+u²)
    # equals sin(half-angle). Repeat for z and conservatively enclose the disc.
    a, e, k = radians(25), radians(8.2), sin(radians(.65/2))
    dx, dy, dz = sin(a)*cos(e), cos(a)*cos(e), sin(e)

    def slopes(component):
        delta = k * sqrt(dy*dy + component*component - k*k)
        return tuple((component*dy + sign*delta)/(dy*dy-k*k) for sign in (-1, 1))

    xmin, xmax = slopes(dx)
    zmin, zmax = slopes(dz)

    def separation(limits):
        x, y, z, rx, ry, rz = limits
        near, far = y-ry+3.4, y+ry+3.4
        # Both the camera and its virtual image below a flat water surface.
        return max(x-rx-xmax*far, xmin*near-x-rx,
                   z-rz-zmax*far-1.64, zmin*near-1.64-z-rz)

    def project(x, y, z, offset=0):
        pitch = .012
        right, forward, up = x-offset, y+3.4, z-1.64
        film = (forward+pitch*up) * 36/32
        return (.5+right*sqrt(1+pitch**2)/film, .5-(up-pitch*forward)/(film*9/16))

    left = []
    for x, y, z, rx, ry, rz in module.BANK:
        assert -285 <= x-rx < x+rx <= 285
        assert 320 <= y-ry < y+ry <= 520
        assert 10 <= z-rz < z+rz <= 104
        uv = [project(x+i*rx, y+j*ry, z+k*rz) for i,j,k in product((-1,1), repeat=3)]
        if min(u for u,v in uv) <= .63:
            left.append(min(v for u,v in uv))
    assert min(left) > .27, "Check the planet sightline"
    gap = min(map(separation, module.BANK))
    assert gap > 0, "A cloud boundary may intersect a disc"
    glint = (dx*1.64/dz, dy*1.64/dz-3.4)
    # T0's later 22.5 degree dawn is close to the west wall. For this
    # additional angle prove just the central rays using actual r < 1 support.
    host = radians(22.5)
    axis = (sin(host)*cos(e), cos(host)*cos(e), dz)
    def closest(height):
        distances = []
        for x,y,z,rx,ry,rz in module.BANK:
            p = (x/rx, (y+3.4)/ry, (z-height)/rz)
            d = tuple(u/r for u,r in zip(axis, (rx,ry,rz)))
            t = sum(a*b for a,b in zip(p,d))/sum(v*v for v in d)
            distances.append(sqrt(sum((a-t*b)**2 for a,b in zip(p,d))))
        return min(distances)
    radii = [closest(height) for height in (1.64,-1.64)]
    assert min(radii) > 1, "The revised key crosses a cloud"
    # 36 m sideways diagnostic, parallel cameras. Near and far box centres
    # above the gate lie near the same screen X despite different distances.
    displacement = [(project(*p[:3])[0]-project(*p[:3],offset=36)[0])*768
                    for p in (module.BANK[7], module.BANK[8])]
    assert displacement[0]-displacement[1] > 10
    return dict(slopeX=[xmin, xmax], slopeZ=[zmin, zmax], glintXY=glint,
                firstLeftRowFraction=min(left), parallaxAt768px=displacement,
                hostCentralRadii=radii, hostGlintXY=(axis[0]*1.64/dz, axis[1]*1.64/dz-3.4),
                minBoxSeparationMetres=gap)


def contract():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    cycles_device.configure(s)
    s.world = bpy.data.worlds.new("Host")
    s.camera = bpy.data.objects.new("Camera", bpy.data.cameras.new("Host"))
    s.collection.objects.link(s.camera)
    s.render.engine = "CYCLES"
    s.cycles.volume_bounces = 3

    def host():
        return (s.world, tuple(s.world.color), s.camera, s.camera.data.lens,
                s.render.engine, s.cycles.volume_bounces, s.cycles.samples,
                s.view_settings.exposure, len(bpy.data.lights))

    original = host()
    for mood in ("dawn", "day", "night"):
        s["tideMood"] = mood
        for switch in ("Star", "Pilot", "Buoys", "Beam", "Cabin", "Near", "Far"):
            s["tide"+switch] = True
        assert module.build(s, "control")["volumes"] == 0
        assert host() == original and len(s.objects) == 1
        info = module.build(s)
        assert info["mood"] == mood and json.loads(json.dumps(info)) == info
        assert info["volumes"] == len(module.BANK) and info["emitters"] == 0
        assert host() == original
        group = s.collection.children["sky • Broken bank"]
        assert len(group.objects) == len(module.BANK) == len(s.objects)-1
        mesh = group.objects[0].data
        mat = mesh.materials[0]
        assert all(face.normal.dot(face.center) > 0 for face in mesh.polygons)
        nodes = mat.node_tree.nodes
        output = next(n for n in nodes if n.type == "OUTPUT_MATERIAL")
        assert not output.inputs["Surface"].is_linked
        scatter = output.inputs["Volume"].links[0].from_node
        assert scatter.type == "VOLUME_SCATTER" and scatter.phase == "HENYEY_GREENSTEIN"
        assert abs(scatter.inputs["Anisotropy"].default_value-module.PHASE) < 1e-6
        assert scatter.inputs["Density"].is_linked
        for obj, limits in zip(group.objects, module.BANK):
            assert obj.data == mesh and obj.visible_shadow and obj.visible_glossy
            assert tuple(obj.location) + tuple(obj.scale) == limits
        for obj in list(group.objects):
            bpy.data.objects.remove(obj, do_unlink=True)
        bpy.data.collections.remove(group)
        bpy.data.meshes.remove(mesh)
        bpy.data.materials.remove(mat)


def handoff():
    from PIL import Image
    report = json.loads((ROOT / "report.json").read_text(encoding="utf-8"))
    for key in ("title", "control", "field", "held", "result", "limits", "next", "sources"):
        assert report[key]
    assert report["id"] == "sky" and report["status"] == "verified" and report["ready"] is True
    assert all(src["url"].startswith("https://") and src["use"] for src in report["sources"])
    plates = report["plates"]
    assert len({p["label"] for p in plates}) == len(plates) >= 2
    ledger = json.loads((ROOT / "measurements.json").read_text(encoding="utf-8"))
    for file, digest in ledger["source"].items():
        assert sha256((ROOT / file).read_bytes()).hexdigest() == digest, file
    if "context" in ledger:
        digest = ledger["context"]["source"]["context.py"]
        assert sha256((ROOT / "context.py").read_bytes()).hexdigest() == digest
    frames = ledger["frames"]
    def y(tag, area):
        return frames[tag]["readings"][area]["Y"]
    assert frames["open"]["component"] == frames["single"]["component"]
    assert frames["open"]["volumes"] == len(module.BANK)
    assert frames["closed"]["volumes"] == len(module.BANK)+1
    assert y("unshadowed","core") > y("open","core") > y("single","core")
    assert y("closed","opening") > y("open","opening")
    assert abs(y("meter-open","glint") / ledger["meter"]["clearReferenceY"] - 1) < .05
    assert y("meter-closed","glint") < .1*y("meter-open","glint")
    for point in ("east","west"):
        assert abs(y("meter-open",point)/y("meter-closed",point)-1) < .05
    sizes, hashes = set(), set()
    files = {p["file"] for p in plates}
    assert files.issubset(ledger["prints"]) and len(files) == len(plates)
    for file, digest in ledger["prints"].items():
        path = (ROOT / file).resolve()
        assert path.is_relative_to(ROOT.resolve())
        with Image.open(path) as im:
            im.load()
            series = ledger["meter"] if path.stem.startswith("meter-") else ledger
            assert list(im.size) == series["size"]
            if file in files:
                sizes.add(im.size)
        checksum = sha256(path.read_bytes()).hexdigest()
        assert checksum == digest
        hashes.add(checksum)
    assert len(sizes) == 1 and len(hashes) == len(ledger["prints"])
    print(f"PASS · {len(plates)} unique report plates {sizes.pop()}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--build-only", action="store_true")
    args = parser.parse_args()
    print(json.dumps(geometry(), indent=2))
    contract()
    print("PASS · control, field, all moods, shared light and camera")
    if not args.build_only:
        handoff()
