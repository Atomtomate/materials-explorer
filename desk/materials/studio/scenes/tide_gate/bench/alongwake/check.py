"""Audit wet panels, area, circuits, reversibility and the fitted distances."""
from collections import Counter
import json
from pathlib import Path
from reach import bpy, F, HERE, PARTS, Vector, build, tree
from scenes.tide_gate import alongwake, outboard
assert HERE/"alongwake.py"==Path(alongwake.__file__).resolve()


def validate():
    s,water,pose = build()
    receiver = tree([water])[0]
    targets = [s.objects[n] for n in PARTS.values()]
    def shape(mesh):
        return ([v.co[:] for v in mesh.vertices],
                [(f.vertices[:],f.use_smooth,f.normal[:]) for f in mesh.polygons])
    original = {o:shape(o.data) for o in targets}
    def scene():
        return (frozenset(s.objects),s.camera,s.world,water.data,
                [(o.data,o.lightgroup,o.matrix_world.copy(),o.hide_render) for o in s.objects
                 if o not in targets])
    def state():
        return (set(bpy.data.meshes),set(bpy.data.materials),
                [(o.data,o.lightgroup,o.matrix_world.copy(),o.hide_render,
                  tuple(o.data.materials),[f.material_index for f in o.data.polygons])
                 for o in targets])
    initial = scene(),state()
    receipt = alongwake.build(s,pose)
    assert scene()==initial[0]
    assert set(bpy.data.meshes)==initial[1][0]
    fresh = set(bpy.data.materials)-initial[1][1]
    enabled = {"BSDF_PRINCIPLED","BSDF_TRANSLUCENT","MIX_SHADER","OUTPUT_MATERIAL"}
    for m in fresh:
        nodes = m.node_tree.nodes
        assert {n.type for n in nodes}==enabled
        assert nodes.get("Principled BSDF").inputs["Emission Strength"].default_value==0
        assert nodes.get("Principled BSDF").inputs["IOR"].default_value<1.334
    counts,changed,area = [],Counter(),Counter()
    for obj in targets:
        mesh = obj.data
        assert not mesh.validate()
        assert shape(mesh)==original[obj]
        wet = {i for i,j in tree([obj])[0].overlap(receiver)}
        hits,end = [],-1
        for f in mesh.polygons:
            if len(f.vertices)==4:
                if min(f.vertices)>end:
                    hits.append(False)
                end = max(max(f.vertices),end)
                hits[-1] |= f.index in wet
            if mesh.materials[f.material_index] in fresh:
                changed[obj.name] += 1
                area[obj.name] += f.area
        assert all(hits)
        counts.append(len(hits))
    assert counts==[4,8,88]
    assert all(o.lightgroup=="Cabin" and not o.hide_render for o in targets)
    try:
        alongwake.build(s,pose)
        raise AssertionError("Double installation went unnoticed")
    except ValueError:
        pass
    assert alongwake.restore(s) and not alongwake.restore(s)
    assert (scene(),state())==initial
    assert outboard.restore(s)
    print(json.dumps(dict(receipt=receipt,changed=changed,area=area,wet=counts)))


if __name__=="__main__":
    validate()
