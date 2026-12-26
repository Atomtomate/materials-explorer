r"""Read-only QA. From Studio run .\run.ps1 -m library.trial.check_packed
Pass explicit .blend paths to test intermediate files instead. Never render or save.
"""
from hashlib import sha256
import json
from math import degrees, isclose
from pathlib import Path
import sys
from zipfile import ZipFile

import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from library.components.host_qa import bvh
from library.environments.rig import ENVIRONMENTS
from library.station.stock import RECORDS
from library.station.test_station import check_optic, check_seats
from library.trial.render import record_panel

OUT = Path(__file__).resolve().parents[5] / "output/nocturne"
TRIAL = OUT / "scene-trial"
FINAL = [TRIAL / f"native-{name}.blend" for name in ("window", "platform")]


def packed():
    assert not bpy.data.libraries and not bpy.utils.blend_paths(packed=False), "Unpacked dependencies"
    assets = [i for i in bpy.data.images if i.source == 'FILE' and i.users]
    assets += [f for f in bpy.data.fonts if f.users and f.filepath != '<builtin>']
    assert len(assets) >= 5
    for asset in assets:
        assert asset.packed_file and asset.packed_file.size, asset.name
    return {a.name: sha256(a.packed_file.data).hexdigest() for a in assets}


def support(scene, host):
    """Probe each individual bearing face and the evaluated board at the same point."""
    graph = bpy.context.evaluated_depsgraph_get()
    board = [bvh(o.evaluated_get(graph)) for o in host.children_recursive
             if o.type == 'MESH' and o.parent.get("partId") == "panel.plinth"]
    if scene["setting"] == "window":
        probes = [("Window · Oak bench", (x, -35, -8)) for x in (-40, 40)]
    else:
        probes = []
        for side, x in (("West", -48), ("East", 48)):
            probes += [(f"Platform · {side} back strap", (x, -25, -10)),
                       (f"Platform · {side} bearing shelf", (x, -35, -8))]
    for name, point in probes:
        obj = scene.objects[name]
        assert obj.visible_get() and not obj.hide_render and obj.active_material
        a = min(tree.find_nearest(point)[3] for tree in board)
        b = bvh(obj.evaluated_get(graph)).find_nearest(point)[3]
        assert max(a, b) < .005, (name, point, a, b)
    return len(probes)


def cameras(scene, spec):
    source, cam = scene.objects[scene["sourceCamera"]], scene.camera
    assert {o for o in scene.objects if o.type == "CAMERA"} == {source, cam}
    assert source.data.type == "ORTHO" and source.data.ortho_scale == spec["camera"]["spanMm"]
    assert cam.data.type == "PERSP" and cam.data.dof.use_dof
    assert abs(cam.data.dof.focus_distance - cam.location.z) < 15
    assert 0.5 < 147 * cam.data.lens / (cam.location.z * cam.data.sensor_width) < 0.53
    for lens in (source, cam):
        assert not lens.hide_render and lens.visible_get()
        np.testing.assert_allclose(lens.matrix_world.to_3x3(), np.eye(3), atol=.0001)
        assert world_to_camera_view(scene, lens, Vector((0, 0, 0))).xy == Vector((.5, .5))
        for x in (-73.5, 73.5):
            for y in (-35, 35):
                u, v, d = world_to_camera_view(scene, lens, Vector((x, y, -8)))
                assert 0 < u < 1 and 0 < v < 1 and lens.data.clip_start < d < lens.data.clip_end
    # Trace the actual sight lines. The steam volume has no opaque surface.
    graph = bpy.context.evaluated_depsgraph_get()
    for x, y, expected in [(-24, 3, "cover"), (39, 3, "lampLens"),
                           (-24, -24.15, "petrol"), (39, -24.15, "petrol")]:
        origin = cam.matrix_world.translation
        ray = (Vector((x, y, 0)) - origin).normalized()
        for _ in range(8):
            hit, point, _, _, obj, _ = scene.ray_cast(graph, origin, ray)
            assert hit and not obj.hide_render and obj.visible_camera, (x, y, obj)
            sockets = obj.active_material.node_tree.nodes["Material Output"].inputs
            if sockets["Surface"].is_linked or not sockets["Volume"].is_linked:
                break
            origin = point + .01 * ray
        assert obj.get("slotId") == expected, (x, y, obj.name)


def assembly(scene, spec):
    roots = {o["instanceId"]: o for o in scene.objects if "instanceId" in o}
    host, dial, lamp = (roots[k] for k in ("host", "gauge", "lamp"))
    slate, = [o for o in host.children if o.type == 'MESH']
    assert slate.hide_render and slate.hide_viewport
    labels = set()
    for instance in spec["instances"]:
        obj = roots[instance["id"]]
        assert obj.parent == roots.get(instance["parent"]) and obj["componentId"] == instance["component"]
        assert obj.get("socket") == instance["socket"]
        np.testing.assert_allclose(obj.matrix_world.translation, instance["transform"]["translationMm"], atol=.0001)
        np.testing.assert_allclose(obj.matrix_world.to_3x3(), np.eye(3), atol=.0001)
        used = set()
        for part in obj.children:
            if "partId" not in part:
                continue
            for piece in part.children:
                assert piece.visible_get() and not piece.hide_render and piece.visible_camera, piece.name
                slot = piece["slotId"]
                used.add(slot)
                ref, mat = instance["bindings"][slot], piece.active_material
                assert len(piece.material_slots) == 1 and mat["nocturne_slot"] == slot, piece.name
                assert (mat["nocturne_material"], mat["nocturne_version"]) == (ref["id"], ref["version"])
                if slot in ("hardware", "housing", "lampHousing"):
                    for field in ("roughness", "wear"):
                        assert isclose(mat["nocturne_" + field], spec["values"]["materials." + field], abs_tol=.0001)
                if slot in ("lampLens", "lampCore"):
                    assert mat["nocturne_power"] == spec["values"]["lamp.power"]
                if slot == "lampLens":
                    glass, = [n for n in mat.node_tree.nodes if n.type == 'BSDF_REFRACTION']
                    np.testing.assert_allclose(glass.inputs["Color"].default_value[:3], RECORDS[ref["id"]]["transmittedRGB"])
                if piece.type == "FONT":
                    labels.add(" ".join(piece.data.body.split()))
        assert used == set(instance["bindings"]) - {"ground"}, obj.name
    assert {spec["values"]["gauge.label"], "STATION 3A", "SIGNAL", "0", "100"} <= labels
    hand, = [o for o in dial.children if o.get("jointId") == "reading"]
    assert isclose(-degrees(hand.rotation_euler.z), spec["values"]["gauge.reading"] * 2.7 - 135, abs_tol=.001)
    check_seats(host, dial, lamp)
    check_optic(lamp)
    panel = record_panel(host, slate)
    assert panel["pieces"] > 200 and panel["vertices"] > 400000
    return host, panel


def inspect(file, archive):
    file = file.resolve()
    bpy.ops.wm.open_mainfile(filepath=str(file), load_ui=False, use_scripts=False)
    bpy.context.view_layer.update()
    scene = bpy.context.scene
    setting = scene["setting"]
    assert setting in ("window", "platform")
    master = archive.read(setting + ".json")
    assert bpy.data.texts[scene["design"]].as_string().encode() == master
    assert scene["masterSHA256"] == sha256(master).hexdigest()
    spec = json.loads(master)
    assert len(spec["locks"]) == 22 and scene.cycles.seed == spec["seed"]
    rig = ENVIRONMENTS[spec["values"]["environment.id"]]
    assert scene.objects["Key"].data.temperature == rig["values"]["light.kelvin"]
    groups = scene.collection.children
    assert {g.name for g in groups} >= {"01 · Station 3A", "02 · Setting", "03 · Light and air", "04 · Cameras"}
    context = [o for o in groups["02 · Setting"].objects if o.type == "MESH" and not o.hide_render]
    assert len(context) > 20 and sum(len(o.data.polygons) for o in context) > 1000
    assert (scene.render.resolution_x, scene.render.resolution_y) == (1536, 1024)
    textures = packed()
    host, panel = assembly(scene, spec)
    cameras(scene, spec)
    contacts = support(scene, host)
    if file in FINAL:
        assert file.stem == "native-" + setting
        report = json.loads((TRIAL / "native.json").read_text("utf-8"))["reports"][file.stem]
        assert report["blendSHA256"] == sha256(file.read_bytes()).hexdigest()
        assert panel == report["panel"]
        assert sorted(textures) == report["packed"]
        for image in bpy.data.images:
            for record in image.packed_files:
                assert record.filepath.replace('\\', '/') == '//textures/' + image.name
        for font in bpy.data.fonts:
            if font.packed_file:
                assert font.filepath.replace('\\', '/') == '//fonts/Cinzel.ttf'
    print(f"{file.name}: {panel['pieces']} pieces, {panel['vertices']} evaluated vertices, "
          f"{contacts} contacts, two cameras, {len(textures)} packed assets.")
    return panel, textures


if __name__ == "__main__":
    with ZipFile(OUT / "Station-3A-handoff.zip") as archive:
        results = [inspect(file, archive) for file in list(map(Path, sys.argv[1:])) or FINAL]
    assert all(r == results[0] for r in results), "Panel geometry or packed assets changed between settings"
