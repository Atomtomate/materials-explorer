"""Blender geometry and receiver checks for the optional airborne spring.

Run from Studio, with the packaged bpy on PYTHONPATH. --snapshot points to
the saved code/ directory. The spring itself always comes from this checkout.
No renderer, frames, or temporary blend files are required.
"""
import argparse
from array import array
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys
import time

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree


HERE = Path(__file__).resolve().parents[2]


def load(snapshot):
    if snapshot:
        sys.path.insert(0,str(snapshot))
    import cycles_device
    from scenes.tide_gate import cascade
    from scenes.tide_gate.water import module
    if snapshot:
        assert Path(cascade.__file__).resolve().is_relative_to(snapshot.resolve())
        assert Path(module.__file__).resolve().is_relative_to(snapshot.resolve())
    spec = importlib.util.spec_from_file_location('scenes.tide_gate.spring',HERE/'spring.py')
    spring = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(spring)
    return cycles_device, cascade, module, spring


def vertices(obj):
    pts = array('f',[0])*(3*len(obj.data.vertices))
    obj.data.vertices.foreach_get('co',pts)
    return pts


def verify_kept(old, first, last, new):
    # Compare actual source vertices and materials as well as end-cap counts.
    assert old.matrix_world == new.matrix_world
    assert vertices(old)[3*first:3*last] == vertices(new)
    assert list(old.data.materials) == list(new.data.materials)
    subset = [p for p in old.data.polygons if first <= p.vertices[0] < last]
    assert len(subset)==len(new.data.polygons)
    for a,b in zip(subset,new.data.polygons):
        assert tuple(i-first for i in a.vertices)==b.vertices[:]
        assert a.material_index==b.material_index
        assert a.use_smooth==b.use_smooth
    return {'vertices':last-first, 'faces':len(subset)}


def verify_mesh(obj):
    assert obj.type=='MESH'
    assert not obj.data.validate(), obj.name
    bm = bmesh.new()
    try:
        bm.from_mesh(obj.data)
        assert all(e.is_contiguous for e in bm.edges), obj.name
        assert all(v.is_manifold for v in bm.verts), obj.name
        assert min(f.calc_area() for f in bm.faces)>1e-10, obj.name
        volume = bm.calc_volume(signed=True)
        assert volume>0, obj.name
    finally:
        bm.free()
    for mat in obj.data.materials:
        for node in mat.node_tree.nodes:
            assert node.type not in ('EMISSION','TEX_IMAGE','LIGHT_PATH','TEX_ENVIRONMENT','CAMERA')
            if node.type=='BSDF_PRINCIPLED':
                assert node.inputs['Emission Strength'].default_value==0
    return round(volume,6)


def crossings(obj):
    """Count collisions between faces of the free sheet sharing no vertices."""
    mesh = obj.data
    sets = [set(p.vertices) for p in mesh.polygons]
    tree = BVHTree.FromPolygons([v.co[:] for v in mesh.vertices],
                                [p.vertices[:] for p in mesh.polygons])
    pairs = [(a,b) for a,b in tree.overlap(tree)
             if a<b and sets[a].isdisjoint(sets[b])]
    if pairs:
        print('First nonadjacent pairs',[(a,b,mesh.polygons[a].center[:]) for a,b in pairs[:5]])
    return len(pairs)


def measure_across(obj):
    """Direct geometric section along +Y, restricted to the bulk of the fall."""
    m = obj.data
    bv = BVHTree.FromPolygons([v.co[:] for v in m.vertices],[p.vertices[:] for p in m.polygons])
    results = []
    for z in (3.92,3.43,2.70,1.85,.94,.37):
        x = [-3.65+.005*i for i in range(851)]
        hits = [a for a in x if bv.ray_cast((a,16.9,z),(0,1,0),6.)[0] is not None]
        assert hits
        span = hits[-1]-hits[0]+.005
        width = .005*len(hits)
        clear = sum((b-a)>.035 for a,b in zip(hits,hits[1:]))
        results.append([z,round(span,3),round(width,3),round(1-width/span,3),clear])
    return results


def survey(spring):
    noise = spring._noise()
    for t,target in ((0,spring.C.LIP),(1,spring.C.IMPACT)):
        p = spring._sample(noise,0,t)[0]
        assert (p-Vector(target)).length < 1e-6 and spring._distance(0,t)>0
    cuts = []
    for t in (0.,.36,.54,.73,.87,.96):
        count = 1001
        valid = [spring._distance(2*i/(count-1)-1,t)>=0 for i in range(count)]
        pieces = sum(b and not a for a,b in zip([False]+valid,valid))
        depth = spring._sample(noise,0,t)[2]
        cuts.append([t,round(4*(1-t*t),3),pieces,
                     round(sum(valid)/count,4),round(depth,4)])
    assert cuts[0][2:4]==[1,1.] and cuts[1][2]==1
    assert cuts[-1][2]>=3 and cuts[-1][-1] < .45*cuts[0][-1]
    return cuts


def check(snapshot, seconds, state):
    device,c,sea,spring = load(snapshot)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    adapter = device.configure(s)
    s['tideMood'],s['tideWaterTime'] = 'day',seconds
    water = sea.build(s)
    first = c.build(s,'field',spillway=True,water=water)
    assert first['arcs']==39 and first['vanes']==13 and first['filaments']==63
    base = s.collection.children[first['collection']]
    old, keep = spring._pieces(base)
    held = {o.name:vertices(o) for o in s.objects if o not in old}
    def signature():
        return (s.world,s.camera,s.render.engine,s.cycles.samples,s.view_settings.exposure,
                s.render.resolution_x,s.render.resolution_y,tuple(s.items()))
    before = signature()
    start = time.monotonic()
    report = spring.replace(s,water,state=state)
    report['elapsed_s'] = round(time.monotonic()-start,3)
    assert signature()==before
    assert all(vertices(s.objects[name])==pts for name,pts in held.items())
    assert all(o.hide_render and o.hide_viewport for o in old)
    assert all(o.type=='MESH' for o in s.objects)
    assert len(s.objects)==len(held)+len(old)+5
    assert report['maxTriangulationError_m']<.003
    assert report['maxLandingError_m']<.0002
    assert report['lip_m']==[-1.92,21.6,4.] and report['impact_m']==[-1.17,19.,0.]
    lo,hi = report['newAirBounds_m']
    assert all(a<=b<c<=d for a,b,c,d in zip((-4.08,17.2,-.061),lo,hi,(.68,22.4,4.14)))
    assert report['minImmersion_m']>report['maxTriangulationError_m']
    highest = max(v.co.z for obj in s.objects if obj.name.startswith(sea.PREFIX+'Spring ')
                  for v in obj.data.vertices)
    report['minPlumeClearance_m'] = round(lo[2]-highest,5)
    assert report['minPlumeClearance_m']>.005
    report['kept'] = [verify_kept(source,a,b,s.objects[name])
                      for name,(source,a,b,_) in zip(report['keptObjects'],keep)]
    report['volumes_m3'] = {name:verify_mesh(s.objects[name])
                            for name in report['airObjects']+report['keptObjects']}
    held_points = sha256()
    for name in report['airObjects']+report['keptObjects']:
        held_points.update(vertices(s.objects[name]))
    report['vertexDigest'] = held_points.hexdigest()
    sheet = s.objects[report['airObjects'][0]]
    inputs = sheet.data.materials[0].node_tree.nodes
    reads = sum(n.type=='ATTRIBUTE' and n.attribute_name=='entrained_air' for n in inputs)
    assert reads==int(state=='field')
    report['previousSections'] = measure_across(old[0])
    report['newSections'] = measure_across(sheet)
    report['sheetCrossings'] = crossings(sheet)
    report['cuts'] = survey(spring)
    report['device'] = adapter
    report['seconds'] = seconds
    report['reference'] = str(c.__file__)
    print(json.dumps(report,indent=2,allow_nan=False))
    assert not report['sheetCrossings']


if __name__=='__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--snapshot',type=Path)
    args.add_argument('--seconds',type=float,default=0.)
    args.add_argument('--state',choices=('field','control'),default='field')
    request = args.parse_args()
    check(request.snapshot,request.seconds,request.state)

