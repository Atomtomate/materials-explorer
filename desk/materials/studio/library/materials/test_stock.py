"""Cross-check material sources, actual lamps and locked slots on the three hosts."""
import json
from math import isclose
from pathlib import Path
import subprocess

import bpy
from mathutils import Vector

from library.environments import rig
from library.materials import stock
from library.scenes import worker

STUDIO = Path(__file__).resolve().parents[2]


def records(relative):
    entries = json.loads((STUDIO / relative).read_text(encoding="utf-8"))
    by_id = {entry["id"]: entry for entry in entries}
    assert len(entries) == len(by_id)
    return by_id


def sources():
    catalog = records("catalog/manifest.json")
    references = records("patterns/references.json")
    for surface in records("library/materials/manifest.json").values():
        assert surface["version"] == 1
        if "recipe" in surface:
            assert surface["recipe"] in stock.STOCK
        for item in surface.get("inputs", []):
            source = catalog[item["id"]]
            assert source["license"] == item["license"]
            assert source["review"]["status"] == item["review"]
        for image in surface.get("maps", []):
            assert image["space"] in {"sRGB", "Non-Color"} and len(image["channels"]) == 3
            assert (stock.MAPS / image["file"]).is_file()
    for env in records("library/environments/manifest.json").values():
        assert env["version"] == 1
        assert env["reference"] is None or env["reference"] in references
        assert set(env["values"]) == {"light.azimuthDeg", "light.elevationDeg", "light.power",
                                     "light.sizeMm", "light.kelvin", "light.fill", "medium.density"}


def lamps():
    center, span = Vector((7, -13, 5)), 137
    cases = [(0, 0, (1, 0, 0)), (90, 0, (0, 1, 0)), (180, 0, (-1, 0, 0)),
             (-90, 0, (0, -1, 0)), (173, 90, (0, 0, 1)),
             (0, -80, (0.17364818, 0, -0.98480775))]
    for i, (az, el, vector) in enumerate(cases):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        record = list(rig.ENVIRONMENTS.values())[i % 3]
        fill = 0 if i % 2 == 0 else 0.79
        values = {**record["values"], "environment.id": record["id"],
                  "light.azimuthDeg": az, "light.elevationDeg": el, "light.power": 1.65,
                  "light.kelvin": 2400, "light.sizeMm": 78, "light.fill": fill}
        lights = rig.build(values, center, span)
        key = lights["key"]
        assert ((key.location - center).normalized() - Vector(vector)).length < 1e-5
        assert (key.rotation_quaternion @ Vector((0, 0, 1)) - Vector(vector)).length < 1e-5
        assert key.data.temperature == 2400 and key.data.size == 78
        source = record["key"]
        watts = source["wattsPerRadiusMmSquared"] * (span * source["radiusSpans"]) ** 2 * 1.65
        assert isclose(key.data.energy, watts, rel_tol=1e-5)
        for obj, source in zip(lights["fills"], record["fillLights"], strict=True):
            watts = source["wattsPerRadiusMmSquared"] * (span * source["radiusSpans"]) ** 2 * fill
            assert isclose(obj.data.energy, watts, rel_tol=1e-5)
        assert bool(lights["steam"]) == bool(values["medium.density"])
        assert not bpy.context.scene.camera

def locks():
    resolve = """
    const I = require('./library/scenes/engine.js')
    const base = I.create({}, ['materials.alloy','materials.leather','gauge.alloy'])
    const states = ['control','cuff','cabinet'].map(h => I.patch(base,I.hostChanges(h)))
    states.push(I.patch(base,{'materials.wear':0}), I.patch(base,{'presentation.style':'print'}))
    for (const id of ['parlour','platform']) states.push(I.patch(base,{'environment.id':id}))
    console.log(JSON.stringify(states.map(doc => I.resolve(I.fromHash(I.link(doc).slice(10))))))
    """
    fixtures = json.loads(subprocess.check_output(["node", "-e", resolve]))
    for job in fixtures:
        values, instances = job["values"], job["instances"]
        assert job["spec"]["locks"] == fixtures[0]["spec"]["locks"]
        assert job["materials"] == fixtures[0]["materials"]
        assert job["mechanism"] == fixtures[0]["mechanism"]
        assert instances[1]["bindings"] == fixtures[0]["instances"][1]["bindings"]
        assert values["gauge.reading"] == 65 and values["gauge.alloy"] == "brass"
        assert values["materials.leather"] == "saddle"
        if values["scene.host"] == "control":
            assert job["output"] == {"width": 96, "height": 48}
        host, gauge = worker.assemble(values, instances)
        assert gauge.parent == host
        used = {slot.material["nocturne_slot"]
                for obj in bpy.context.scene.objects for slot in obj.material_slots
                if slot.material and "nocturne_slot" in slot.material}
        assert {"housing","face","pointer","cover","movement","ivory"} <= used
        if values["scene.host"] != "control":
            assert {"hardware", "leather"} <= used
        materials = {m["nocturne_slot"]: m for m in bpy.data.materials if "nocturne_slot" in m}
        for slot, mat in materials.items():
            assert mat["nocturne_style"] == values["presentation.style"]
            assert all(link.is_valid for link in mat.node_tree.links)
            if slot in ("housing", "hardware"):
                assert mat["nocturne_material"] == "brass"
                assert mat["nocturne_wear"] == values["materials.wear"]
        print(values["scene.host"], values["presentation.style"], values["materials.wear"],
              job["environment"]["id"], sorted(used))


if __name__ == "__main__":
    sources()
    lamps()
    locks()
    print("Validated source licences, six lamp axes and seven locked replays.")
