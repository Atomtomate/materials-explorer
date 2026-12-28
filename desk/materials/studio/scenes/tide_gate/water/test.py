"""Blender contract and optical checks, no render. Add --report to check published evidence."""
import json
import hashlib
import math
from pathlib import Path
import sys
from collections import Counter

from . import optics

ROOT = Path(__file__).parent


def geometry():
    import bpy
    import cycles_device
    from . import module as water
    for mood, state in [('day','field'),('night','field'),('dawn','control'),('dawn','field')]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = bpy.context.scene
        device = cycles_device.configure(s)
        s['tideMood'] = mood
        s['tideWaterTime'] = .47 if mood=='night' else 0
        for switch in ('tideStar','tidePilot','tideBuoys','tideCabin','tideBeam','tideNear','tideFar'):
            s[switch] = True
        s.world = bpy.data.worlds.new("Hold")
        s.camera = bpy.data.objects.new("Hold",bpy.data.cameras.new("Hold"))
        s.collection.objects.link(s.camera)
        def signature():
            return (s.world, tuple(s.world.color), s.camera, s.camera.data.lens,
                    s.render.engine, s.cycles.device, s.view_settings.exposure, dict(s.items()))
        before = signature()
        info = water.build(s,state)
        json.dumps(info, allow_nan=False)
        assert before == signature() and info["mood"]==mood and not info["lights"]
        assert not bpy.data.lights
        sea = s.objects[info['surface']]
        for o in s.objects:
            if o == s.camera:
                continue
            assert o.type=='MESH' and o.name.startswith(water.PREFIX)
            assert not o.data.validate()
            if o==sea or o.name.startswith(water.PREFIX+"Spring "):
                assert set(Counter(e for p in o.data.polygons for e in p.edge_keys).values()) == {2}
                if o!=sea:
                    assert max(v.co.z for v in o.data.vertices)<-.06
        for m in {mat for o in s.objects if o.type=='MESH' for mat in o.data.materials}:
            assert m.name.startswith(water.PREFIX)
            for n in m.node_tree.nodes:
                assert n.type != 'EMISSION'
                if n.type == 'BSDF_PRINCIPLED':
                    assert n.inputs['Emission Strength'].default_value==0
                if n.bl_idname == "ShaderNodeVolumeCoefficients":
                    coef = n.inputs["Emission Coefficients"]
                    assert not coef.is_linked and not any(coef.default_value)
        bounds = [tuple(round(fn(v.co[i] for v in sea.data.vertices),4) for fn in (min,max))
                  for i in range(2)]
        assert bounds == [(-220.,220.),(-4.,280.)]
        heights = [v.co.z for v in sea.data.vertices if v.co.z>-1]
        assert max(map(abs,heights))<=.056
        assert sea.data.polygons[0].normal.z>.96 and sea.data.polygons[-1].normal.z<-.99
        if state=='control':
            assert not any(heights)
            out = next(n for n in sea.data.materials[0].node_tree.nodes if n.type=='OUTPUT_MATERIAL')
            assert not out.inputs['Volume'].is_linked
        else:
            assert min(heights)<-.02 and max(heights)>.02
            assert info['plumeVia_m']==(-3.9,19.,0.)
        # A rod dropped at the agreed coordinates meets the second slab, no air pocket.
        bpy.context.view_layer.update()
        stairs = s.objects[water.PREFIX+'Limestone'].evaluated_get(bpy.context.evaluated_depsgraph_get())
        hit, p, _, _ = stairs.ray_cast((2.12,3.98,.5),(0,0,-1))
        assert hit and abs(p.z-info['rodSeatZ_m'])<1e-5
        print(mood, state, device['backend'], len(sea.data.polygons),
              (round(min(heights),6),round(max(heights),6)), 'm', 'rod',round(p.z,3))


def report():
    data = json.loads((ROOT/'report.json').read_text(encoding="utf-8"))
    assert data['id']=='water' and data['ready'] and data['status']=='verified'
    for k in ('title','control','field','held','result','limits','next','sources'):
        assert data[k]
    assert all(s['url'].startswith('https://') and s['use'] for s in data['sources'])
    from PIL import Image
    plates = data['plates']
    assert len(plates)>=2 and len(set(p['label'] for p in plates))==len(plates)
    sizes, contents = set(),set()
    for plate in plates:
        path = (ROOT/plate['file']).resolve()
        assert ROOT.resolve() in path.parents
        with Image.open(path) as img:
            img.load()
            sizes.add(img.size)
            contents.add(img.tobytes())
    assert len(sizes)==1 and len(contents)==len(plates)
    record = json.loads((ROOT/'measurements.json').read_text(encoding="utf-8"))
    def digest(path):
        return hashlib.sha256(path.read_bytes()).hexdigest()
    for name, sha in record['sources'].items():
        assert digest(ROOT/name)==sha, name
    reads = record['results']
    for name, reading in reads.items():
        assert digest(ROOT/'plates'/(name+'.webp')) == reading['webp']
    assert all(Path(plate['file']).stem in reads for plate in plates)
    assert reads['paths']['maxError'] < .001
    assert abs(reads['focus']['observed_px']-reads['focus']['expected_px']) <= 1
    assert reads['focus']['columns'][0]['contrast'] < reads['focus']['columns'][1]['contrast']
    assert abs(reads['tilt']['observed_px']-reads['tilt']['expected_px']) <= 1
    assert reads['tilt']['columns'][0]['contrast']<.01
    assert reads['quiet']['cloudY'] < reads['spring']['cloudY']
    assert reads['still']['channelY'] > reads['loss']['channelY']
    assert reads['drift']['comparedWith']['p90'] > 0
    assert len(reads['still']['probes'])==4
    assert reads['still']['probes'][0]['idealDirect'][0]>reads['still']['probes'][3]['idealDirect'][0]
    print("Matched unique plates",len(plates),sizes)


if __name__ == "__main__":
    assert math.isclose(optics.direct(optics.PURE_A,optics.ZERO,3)[2],.97272,abs_tol=.0001)
    assert math.isclose(optics.direct(optics.MOUTH_A,optics.ZERO,3)[2],.2798,abs_tol=.0001)
    if '--archive-only' not in sys.argv:
        geometry()
    if '--report' in sys.argv:
        report()
    print("Water checks passed")
