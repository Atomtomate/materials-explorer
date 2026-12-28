"""Path tests and integration checks. Run with -m cycles_device -m scenes.tide_gate.air.test_air."""
from pathlib import Path
import hashlib
import json
import sys
import bpy
import cycles_device
from . import module, paths

HERE = Path(__file__).parent
BOUNDS = ((-66, 66), (3.5, 104), (.13, 12))


def exercise(state, mood, enabled):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    cycles_device.configure(s)
    s['tideMood'] = mood
    for key in ('Star', 'Pilot', 'Buoys', 'Beam', 'Cabin', 'Near', 'Far'):
        s['tide'+key] = enabled
    s.world = bpy.data.worlds.new('Witness')
    s.camera = bpy.data.objects.new('Witness', bpy.data.cameras.new('Witness'))
    s.collection.objects.link(s.camera)

    def guard():
        return (s.camera, s.world, tuple(s.world.color), s.render.engine, s.cycles.device,
                s.view_settings.view_transform, s.view_settings.look, s.view_settings.exposure,
                s.cycles.samples, s.cycles.volume_bounces, s.render.resolution_x,
                s.render.resolution_y, s.render.filepath, tuple(s.items()))

    before = guard()
    info = module.build(s, state)
    assert guard() == before and not bpy.data.lights
    assert info['state'] == state and info['mood'] == mood and info['emitters'] == 0
    json.dumps(info, allow_nan=False)
    assert len(s.objects) == 1+len(info['banks'])
    assert len(s.collection.children) == 1
    group = s.collection.children[0]
    assert group.name.startswith('T1') and len(group.objects) == len(info['banks'])
    for obj, spec in zip(group.objects, info['banks'], strict=True):
        assert obj.type == 'MESH' and obj.name == 'T1 · '+spec['name']
        assert obj.data.name == obj.name == obj.active_material.name
        assert not obj.data.validate()
        assert all(p.normal.dot(p.center) > 0 for p in obj.data.polygons)
        for v in obj.data.vertices:
            assert all(lo <= (v.co+obj.location)[i] <= hi for i, (lo, hi) in enumerate(BOUNDS))
        tree = obj.active_material.node_tree
        assert all(link.is_valid for link in tree.links)
        out = next(n for n in tree.nodes if n.type == 'OUTPUT_MATERIAL')
        assert not out.inputs['Surface'].is_linked
        add = out.inputs['Volume'].links[0].from_node
        assert add.type == 'ADD_SHADER'
        scatter, absorb = (x.links[0].from_node for x in add.inputs)
        assert scatter.type == 'VOLUME_SCATTER' and absorb.type == 'VOLUME_ABSORPTION'
        assert scatter.phase == 'HENYEY_GREENSTEIN'
        assert abs(scatter.inputs['Anisotropy'].default_value-spec['g']) < 1e-6
        assert tuple(scatter.inputs['Color'].default_value) == tuple(absorb.inputs['Color'].default_value)
        density = scatter.inputs['Density'].links[0].from_socket
        assert density == absorb.inputs['Density'].links[0].from_socket
        assert abs(density.node.inputs[1].default_value-spec['extinction']) < 1e-6
    return info['banks']


def receipt(mark=False):
    report = json.loads((HERE/'report.json').read_text(encoding='utf-8'))
    assert report['id'] == 'air' and report['ready']
    assert report['status'] == 'verified' or (mark and report['status'] == 'testing')
    for k in ('title','control','field','held','result','limits','next'):
        assert report[k].strip()
    assert len(report['sources']) >= 2
    for source in report['sources']:
        assert source['url'].startswith('https://') and source['title'] and source['use']
    ledger = json.loads((HERE/'measurements.json').read_text(encoding='utf-8'))
    labels = set()
    for plate in report['plates']:
        assert plate['label'] not in labels
        labels.add(plate['label'])
        file = (HERE/plate['file']).resolve()
        assert file.parent == HERE/'plates'
        rec = ledger[file.stem]
        assert hashlib.sha256(file.read_bytes()).hexdigest() == rec['plateHash']
        image = bpy.data.images.load(str(file))
        assert list(image.size) == rec['meta']['size'] == ledger['field']['meta']['size']
        bpy.data.images.remove(image)
        assert rec['meta']['device'] == ledger['field']['meta']['device']
        for name, signature in rec['meta']['source'].items():
            assert hashlib.sha256((HERE/name).read_bytes()).hexdigest() == signature
    assert len(labels) == len(ledger) == 7
    assert ledger['clear']['meta']['air'] is None
    assert ledger['beam']['meta']['air'] == ledger['unlit']['meta']['air']
    assert not ledger['unlit']['meta']['lights']['beam']
    assert ledger['beam']['meta']['lights']['beam']
    for a, b in (('control', 'angle'), ('height', 'field')):
        for left, right in zip(ledger[a]['meta']['air']['banks'], ledger[b]['meta']['air']['banks'], strict=True):
            assert {**left, 'g':right['g']} == right
    for metric in ('raw', 'summary'):
        control, angle, height, field = (ledger[k][metric] for k in ('control','angle','height','field'))
        for high, low in ((control, height), (angle, field)):
            assert low['cabinContrast'] > high['cabinContrast']+.10
        for broad, focused in ((control, angle), (height, field)):
            assert focused['hullWeber'] > broad['hullWeber']+.07
            assert focused['ribbonY'] > 1.5*broad['ribbonY']
        assert abs(field['stripes'][0]-control['stripes'][0]) < .02
        assert field['stripes'][0] > field['stripes'][1] > field['stripes'][2] > 0
        lit, unlit = (ledger[k][metric] for k in ('beam', 'unlit'))
        assert lit['beamY'] > unlit['beamY'] + .002
        assert abs(lit['adjacentY']-unlit['adjacentY']) < .0005
    for k in ('beam','unlit'):
        assert format(ledger[k]['summary']['beamY'], '.5f') in report['result']
    for k in ('control','field'):
        for value in ('hullWeber','ribbonY'):
            assert format(ledger[k]['summary'][value], '.3f') in report['result']
    if mark:
        report['status'] = 'verified'
        (HERE/'report.json').write_text(json.dumps(report, indent=2, ensure_ascii=False)+'\n', encoding='utf-8')
    print('Receipt and', len(labels), 'matched plates verified')


if __name__ == '__main__':
    paths.prediction()
    for state in ('control','field'):
        banks = exercise(state, 'dawn', True)
        for mood, enabled in (('day',True), ('night',False), ('night',True)):
            assert exercise(state, mood, enabled) == banks
    print('No emitter, host or bounds violations across eight builds')
    receipt('--mark' in sys.argv)
