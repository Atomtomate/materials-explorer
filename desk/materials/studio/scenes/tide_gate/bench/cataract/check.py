"""Audit one reversible cataract fitting against the complete model 13 code."""
from argparse import ArgumentParser, Namespace
from array import array
from collections import Counter
from hashlib import sha256
import importlib.util
import json
from math import asin, degrees
from pathlib import Path
import sys
import time

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree


HERE = Path(__file__).resolve().parents[2]


def load():
    spec = importlib.util.spec_from_file_location('scenes.tide_gate.cataract',HERE/'cataract.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def frozen(snapshot):
    shot = json.loads((snapshot.parent/'dawn.json').read_text(encoding='utf-8'))
    sys.path.insert(0,str(snapshot))
    from scenes.tide_gate import expose
    assert Path(expose.__file__).resolve().is_relative_to(snapshot.resolve())
    focusing = shot['parts']['focusing']
    assert focusing['mode']=='ripple'
    opts = Namespace(view=shot['view'],width=shot['size'][0],seed=shot['seed'],
           samples=shot['samples'],bounces=shot['volumeBounces'],ev=shot['exposure'],
           lamps=[k for k,active in shot['lights'].items() if active],
           groups=bool(shot['lightgroups']),without=[],control=[],
           fit=list(shot['fit'].values()),fittings=shot['fittings'],craft=shot['craft'],
           dawn_key=(shot['natural']['azimuth'],shot['natural']['elevation']),
           focus=focusing['mode'],sub=4,flux_seed=609,spectrum=focusing['spectrum'])
    s,record = expose.assemble(opts,'dawn',dict(backend='CPU',device='CPU'))
    for key in ('fit','fittings','craft','size','exposure','lights','seed','samples',
                'vertices','faces','materials','objects','volumeBounces'):
        assert record[key]==shot[key],key
    for part in ('dust','cascade','end','wetfoot'):
        assert json.loads(json.dumps(record['parts'][part]))==shot['parts'][part],part
    return s,record,expose


def fingerprint(obj):
    m = obj.data
    d = sha256()
    if obj.type=='MESH':
        for data,prop,typecode,size in ((m.vertices,'co','f',3),(m.loops,'vertex_index','i',1),
                                        (m.polygons,'material_index','i',1)):
            buf = array(typecode,[0])*(size*len(data))
            data.foreach_get(prop,buf)
            d.update(buf)
        for mat in m.materials:
            if mat and mat.node_tree:
                d.update(str((mat.as_pointer(),len(mat.node_tree.nodes),len(mat.node_tree.links))).encode())
    if obj.type=='LIGHT':
        d.update(str((m.type,m.energy,tuple(m.color))).encode())
    return d.hexdigest(),obj.hide_viewport,obj.hide_render,tuple(tuple(row) for row in obj.matrix_world)


def mesh(ob):
    return BVHTree.FromPolygons([ob.matrix_world@v.co for v in ob.data.vertices],
                                [p.vertices[:] for p in ob.data.polygons])


def check_mesh(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    assert all(e.is_contiguous for e in bm.edges)
    assert all(v.is_manifold for v in bm.verts)
    assert all(f.calc_area()>1e-10 for f in bm.faces)
    volume = bm.calc_volume(signed=True)
    assert volume>0
    bm.free()
    return volume


def self_pairs(ob,tree):
    ids = [set(p.vertices) for p in ob.data.polygons]
    return sum(1 for a,b in tree.overlap(tree) if a<b and ids[a].isdisjoint(ids[b]))


def controls(before,after,old,new,scene,deps):
    from scenes.tide_gate import spring,whitewater,torrent
    stats = {"volumeRatios":[],"maxShift_m":[]}
    locked = 0
    for i,(a,b) in enumerate(zip(before,after)):
        ratio = check_mesh(b)/check_mesh(a)
        stats["volumeRatios"].append(round(ratio,5))
        stats["maxShift_m"].append(round(max((p.co-q.co).length for p,q in
                                zip(a.data.vertices,b.data.vertices)),5))
        for p,q in zip(a.data.vertices,b.data.vertices):
            if p.co.z<.18 or p.co.y>21.5:
                assert p.co[:]==q.co[:]
                locked += 1
        if i in (0,2,3):
            assert not self_pairs(b,new[i])
        if i in (0,3,4,5):
            key = (spring._AIR if i==0 else torrent._FIELD if i==3 else whitewater._COVER)
            assert all(0<=p.value<=1 for p in b.data.attributes[key].data)
    stats['fixedVertices'] = locked
    for name in ('Cascade • Copper barrel and brass flanges','Cascade • Stone arch and abutments',
                 'City • Headlands','T0 · Water worn abutment','T0 · Thrift at the spring'):
        tree = mesh(scene.objects[name].evaluated_get(deps))
        result = []
        for a,b in zip(old,new):
            prior = set(tree.overlap(a))
            trial = set(tree.overlap(b))
            assert prior==trial,(name,len(prior),len(trial))
            result.append(len(trial))
        stats[name] = result
    foam = mesh(scene.objects['Spring • Waterline foam'])
    froth = new[4]
    for name,tree in (('film',new[0]),('waterline',foam)):
        counts = Counter(i//102 for i,j in froth.overlap(tree) if i<408)
        assert len(counts)==4
        stats[name+'Contacts'] = dict(counts)
    for name,tree in (('sheet',new[0]),('froth',froth),('landing',foam)):
        counts = {i//1042 for i,j in new[3].overlap(tree)}
        assert len(counts)==7
        stats['lengthsTo'+name] = len(counts)
    return stats

def values(obj,key):
    if not key:
        return None
    data = [v.value for v in obj.data.attributes[key].data]
    return [sum(data[i] for i in p.vertices)/len(p.vertices) for p in obj.data.polygons]


def first(bank,eye,d,limit):
    found = None
    for name,bvh,field in bank:
        p,n,i,dist = bvh.ray_cast(eye,d,limit)
        if p is not None and dist<limit:
            found = name,p,n,(field[i] if field is not None else None),dist
            limit = dist
    return found


def spray(bank,eye,d,limit):
    distance = 0.
    gain = 1.
    for i in range(64):
        hit = first(bank,eye+d*distance,d,limit-distance) if distance<limit else None
        if not hit:
            return 1.-gain,i
        gain *= 1.-hit[3]
        distance += hit[-1]+.00018
    raise AssertionError('Too many transparent faces')


def camera(before,after,old,new,scene,deps):
    from scenes.tide_gate import spring,whitewater,torrent,port,vault
    def helper(name):
        spec = importlib.util.spec_from_file_location(name,HERE/'bench'/name/'check.py')
        obj = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(obj)
        return obj
    sight = helper('whitewater')
    race = helper('race')
    eye = sight.EYE
    held = []
    for ob in scene.objects:
        if ob.type!='MESH' or ob.hide_render or ob in after:
            continue
        if ob.name.startswith(('Cascade • ','Spring • ','T0 · Spring • ','T0 · Race • ',
                               'T0 · Whitewater • ','T0 · Torrent • ','City • Headlands',
                               'T0 · Thrift at the spring','T0 · Water worn abutment')):
            held.append((ob.name,mesh(ob.evaluated_get(deps)),None))
    keys = [spring._AIR,None,None,torrent._FIELD,whitewater._COVER,whitewater._COVER,None]
    windows = dict(turn=(410,212,486,241),flight=(420,241,500,310),
                   core=(425,312,492,346),flare=(493,315,515,349))
    states = []
    trees = []
    for objects,bvhs in ((before,old),(after,new)):
        group = [(i,bvh,values(ob,key)) for i,(ob,bvh,key) in enumerate(zip(objects,bvhs,keys))]
        clear = [row for row in group if row[0] not in (4,5)]
        haze = group[4:6]
        trees.append((clear,haze))
        states.append(dict(metal=set(),depth=[],moments={key:Counter() for key in windows}))
    clear,haze = trees[1]
    margins = race.launchers(port,vault,after,clear+haze,sight)
    for j in range(165,373):
        for i in range(365,528):
            d = (sight.FORWARD+sight.RIGHT*((i+.5-512)/sight.FOCAL)
                 +sight.UP*((287.5-j)/sight.FOCAL)).normalized()
            fixed = first(held,eye,d,40.)
            far = fixed[-1] if fixed else 40.
            for state,(hard,mist) in zip(states,trees):
                hit = first(hard,eye,d,far)
                cover,n = spray(mist,eye,d,hit[-1] if hit else far)
                if n:
                    state['depth'].append(n)
                if fixed and not n and not hit and 'Copper barrel' in fixed[0]:
                    state['metal'].add((i,j))
                for key,(x0,y0,x1,y1) in windows.items():
                    if not (x0<=i<x1 and y0<=j<y1):
                        continue
                    count = state['moments'][key]
                    count['pixels'] += 1
                    count['spray'] += cover
                    count['filled'] += int(bool(hit or n))
                    if hit and hit[0] in (0,3):
                        air = hit[3] if hit[0]==0 else 1.-hit[3]
                        count['filmRays'] += 1
                        count['filmAir'] += air
                        count['clear'] += int(air<.20)
                        count['dense'] += int(air>.74)
    save = []
    for state in states:
        depth = sorted(state['depth'])
        out = dict(metal=len(state['metal']),rays=len(depth),maxLayers=max(depth),
                   p95Layers=depth[int(.95*len(depth))])
        for key,row in state['moments'].items():
            out[key] = {k:int(v) if k in ('filmRays','pixels') else
                        round(v/row['pixels' if k in ('spray','filled') else 'filmRays'],4)
                        for k,v in row.items()}
        save.append(out)
    lost = len(states[0]['metal']-states[1]['metal'])
    result = dict(cones=margins,old=save[0],new=save[1],grilleLoss=lost)
    print(json.dumps(result))
    assert not lost and save[0]['metal']>0
    assert save[1]['maxLayers']<=scene.cycles.transparent_max_bounces
    return result

def solar(scene,water_objects):
    """Bound the whole finite disc against every fibre centre."""
    from scenes.tide_gate.bench import paths
    from scenes.tide_gate.dust import module as dust
    from scenes.tide_gate.expose import VIEWS
    pts = [obj.matrix_world@v.co for obj in water_objects for v in obj.data.vertices]
    centres = [Vector(dust.world(p)) for p,_,_ in dust.layout()]
    assert len(centres)==234
    lower = Vector([min(p[j] for p in pts) for j in range(3)])
    upper = Vector([max(p[j] for p in pts) for j in range(3)])
    mid = .5*(lower+upper)
    radius = .5*(upper-lower).length
    angles = {}
    for angle in (21.,22.5):
        d = paths.axis(angle,8.2)
        margin = min(degrees(d.angle(mid-p)-asin(radius/(mid-p).length))-.65/2
                     for p in centres)
        assert margin>0
        angles[str(angle)] = round(margin,3)
    assert max([p.y for p in centres]+[scene.camera.location.y,VIEWS['hatch'][0][1]])<lower.y
    return dict(centres=len(centres),bounds_m=[[round(c,4) for c in p] for p in (lower,upper)],
                minDiscGap_deg=angles)

def run(snapshot):
    s,record,expose = frozen(snapshot.resolve())
    from scenes.tide_gate.bench import paths

    module = load()
    stamp = expose.signatures(s)
    original = {ob.name:fingerprint(ob) for ob in s.objects}
    deps = bpy.context.evaluated_depsgraph_get()
    bank = list(paths.visible_shells(s,deps))
    before = [s.objects[k] for k in module._SOURCES]
    old = [mesh(a) for a in before]
    started = time.monotonic()
    report = module.build(s,record['parts']['water'])
    bpy.context.view_layer.update()
    report['elapsed'] = round(time.monotonic()-started,3)
    print(report)
    after = [s.objects[k] for k in report['objects']]
    new = [mesh(b) for b in after]
    assert stamp==expose.signatures(s)
    assert len(bpy.data.materials)==record['materials']+1
    assert len(s.objects)==len(original)+len(after)
    for name,val in original.items():
        check = fingerprint(s.objects[name])
        if name in module._SOURCES:
            val = val[0],True,True,val[-1]
        assert check==val,name
    assert all(len(a.data.polygons)==len(b.data.polygons) for a,b in zip(before,after))
    added = after[0].data.materials[0]
    for node in added.node_tree.nodes:
        assert node.type!='EMISSION'
        if node.type=='BSDF_PRINCIPLED':
            strength = node.inputs['Emission Strength']
            assert not strength.is_linked and strength.default_value==0
    report['fixed'] = controls(before,after,old,new,s,deps)
    print(report['fixed'])
    trial = [row for row in bank if row[0] not in report['replaced']]
    trial += [(b.name,b.matrix_world.inverted_safe(),tree) for b,tree in zip(after,new)]
    def routes(items):
        return dict(channel=paths.channel(s,items),
                    louvres=[paths.sun(s,items,a,8.2) for a in (21.,22.5)])
    report['routes'] = routes(trial)
    assert report['routes']==routes(bank)
    print('channel',len(report['routes']['channel']),report['routes']['louvres'])
    report["camera"] = camera(before,after,old,new,s,deps)
    report["solar"] = solar(s,before+after)
    report["storedFaces"] = sum(len(ob.data.polygons) for ob in after)
    print(report["solar"],report["storedFaces"])
    return report


if __name__=='__main__':
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot',type=Path,required=True)
    parser.add_argument('--report',type=Path,required=True)
    args = parser.parse_args()
    report = run(args.snapshot)
    args.report.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')

