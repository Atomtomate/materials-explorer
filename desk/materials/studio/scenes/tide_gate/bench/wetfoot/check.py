"""Evaluate the frozen inlet, rope contact, two sun discs and both viewing paths.

Uses the complete assembly on CPU without calling a renderer.
"""
from argparse import ArgumentParser, Namespace
from collections import Counter
import importlib.util
import json
from math import atan2, cos, radians, sin
from pathlib import Path
import sys
import time

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree


HERE = Path(__file__).resolve().parents[2]


def load():
    spec = importlib.util.spec_from_file_location('scenes.tide_gate.wetfoot',HERE/'wetfoot.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def frozen(snapshot):
    shot = json.loads((snapshot.parent/'dawn.json').read_text(encoding='utf-8'))
    sys.path.insert(0,str(snapshot))
    from scenes.tide_gate import expose
    assert Path(expose.__file__).resolve().is_relative_to(snapshot.resolve())
    focusing = shot['parts']['focusing']
    opts = Namespace(view=shot['view'],width=shot['size'][0],seed=shot['seed'],
           samples=shot['samples'],bounces=shot['volumeBounces'],ev=shot['exposure'],
           lamps=[k for k,active in shot['lights'].items() if active],
           groups=bool(shot['lightgroups']),without=[],control=[],
           fit=list(shot['fit'].values()),fittings=shot['fittings'],craft=shot['craft'],
           dawn_key=(shot['natural']['azimuth'],shot['natural']['elevation']),
           focus=focusing['mode'],sub=focusing['measure']['sub'],
           flux_seed=focusing['measure']['seed'],spectrum=focusing['spectrum'])
    s,record = expose.assemble(opts,'dawn',dict(backend='CPU',device='CPU'))
    for key in ('fit','fittings','craft','size','exposure','lights','seed','samples',
                'vertices','faces','materials','objects'):
        assert record[key]==shot[key],key
    assert record['parts']['dust']==shot['parts']['dust']
    assert record['parts']['focusing']['measure']['rays']==focusing['measure']['rays']
    return s,record,expose


def world_mesh(items,deps,slide=False):
    pts,faces = [],[]
    for item in items:
        ob = item.evaluated_get(deps)
        mesh = ob.data
        start = len(pts)
        basis = ob.matrix_world.copy()
        if slide and item.name=='Dust · Slide':
            basis.translation.z += .064
        pts.extend(basis@v.co for v in mesh.vertices)
        faces.extend(tuple(i+start for i in p.vertices) for p in mesh.polygons)
    return BVHTree.FromPolygons(pts,faces)


def directions(original,added,deps,scene,bank,old_tree,bearings=(21.,22.5)):
    from scenes.tide_gate.bench import paths,solar
    from scenes.tide_gate.dust import module as dust
    # The T7 medium has no opaque surface. Keep the lint out of its own test.
    solids = [o for o in scene.objects if o.name.startswith(dust.PREFIX)
              and o.name not in (dust.PREFIX+dust.MOTES,dust.PREFIX+dust.AIR)]
    locker = world_mesh(solids,deps)
    blind = world_mesh(solids,deps,slide=True)
    change = world_mesh(added,deps)
    external = [q for q in bank if not q[0].startswith(dust.PREFIX) and q[0]!=original.name]
    centres = [Vector(dust.world(p)) for p,_,_ in dust.layout()]
    assert len(centres)==234
    info = {}
    for angle in bearings:
        d = paths.axis(angle,8.2)
        samples = [d]+list(solar.disc(d,.65,197))
        open_axis,full_axis,open_disc,clear_disc,shut = 0,0,0,0,0
        # The old and lifted lines and all new detail appear only in the
        # delta test. If unchanged, the rest of the finite paths are identical.
        for p in centres:
            for i,ray in enumerate(samples):
                cab = locker.ray_cast(p,ray,4.)[-1]
                upper = 800. if cab is None else cab+.000002
                blind_cut = blind.ray_cast(p,ray,4.)[-1]
                upper = max(upper,800. if blind_cut is None else blind_cut+.000002)
                shut += int(blind_cut is None)
                prev = old_tree.ray_cast(p,ray,upper)[0]
                now = change.ray_cast(p,ray,upper)[0]
                assert prev is None and now is None,(angle,p,i)
                if cab is not None:
                    continue
                if i==0:
                    open_axis += 1
                    full_axis += int(not paths.trace(external,p,ray)[0])
                else:
                    open_disc += 1
                    clear_disc += int(not paths.trace(external,p,ray)[0])
        info[str(angle)] = dict(centres=len(centres),axisCabinet=open_axis,
            axisHarbour=full_axis,discCabinet=open_disc,discHarbour=clear_disc,
            discRays=197*len(centres),shutterLeaks=shut)
        assert shut==0
    from scenes.tide_gate.expose import VIEWS
    close = Vector(VIEWS['hatch'][0])
    for title,eye in (('inlet',scene.camera.location),('study',close)):
        visible = 0
        for p in centres:
            v = eye-p
            ray = v.normalized()
            d = locker.ray_cast(p,ray,v.length)[3]
            limit = d if d is not None else v.length
            assert old_tree.ray_cast(p,ray,limit)[0] is None
            assert change.ray_cast(p,ray,limit)[0] is None
            if d is None and not paths.trace(external,p,ray,v.length)[0]:
                visible += 1
        for x in range(81):
            a = radians((x-40)*.486)
            for y in range(61):
                q = Vector(dust.world((.463*sin(a),-.463*cos(a),.922+.196*y/60)))
                v = eye-q
                assert not old_tree.ray_cast(q,v.normalized(),v.length)[0]
                assert not change.ray_cast(q,v.normalized(),v.length)[0],(title,q)
        info[title] = dict(tested=len(centres),visible=visible,window=81*61)
    return info

def original_state(scene,names):
    from array import array
    from hashlib import sha256
    result = {}
    for key in names:
        ob = scene.objects[key]
        anchor = (ob.data.as_pointer() if ob.data else None,
                  tuple(tuple(row) for row in ob.matrix_world),ob.hide_render,ob.hide_viewport)
        if ob.type=='LIGHT':
            anchor += (ob.data.energy,tuple(ob.data.color),)
        elif ob.type=='MESH':
            mesh = ob.data
            anchor += (tuple(slot.material for slot in ob.material_slots),
                       len(mesh.vertices),len(mesh.polygons))
            if key.startswith(('Dust · ','T0 · Wetfoot · ')) or key=='T0 · Mooring lines':
                pos = array('f',[0])*(3*len(mesh.vertices))
                loops = array('i',[0])*len(mesh.loops)
                mids = array('i',[0])*len(mesh.polygons)
                mesh.vertices.foreach_get('co',pos)
                mesh.loops.foreach_get('vertex_index',loops)
                mesh.polygons.foreach_get('material_index',mids)
                anchor += tuple(sha256(a).digest() for a in (pos,loops,mids))
        result[key] = anchor
    return result


def mechanics(w,original,added,deps,scene):
    oak,rail,id_plate,salt,line,hemp,rain = added
    for part in added:
        assert part.type=='MESH'
        bm = bmesh.new()
        bm.from_mesh(part.data)
        assert all(e.is_contiguous for e in bm.edges),part.name
        assert all(f.calc_area()>0 for f in bm.faces),part.name
        bm.free()
    surfaces = [m for m in bpy.data.materials if m.name.startswith('T0 · Wetfoot · ')]
    assert len(surfaces)==10
    for m in surfaces:
        for n in m.node_tree.nodes:
            assert n.type!='EMISSION'
            if n.type=='BSDF_PRINCIPLED':
                link = n.inputs['Emission Strength']
                assert not link.is_linked and link.default_value==0
    # The outer loop, the bitter ends and the hidden original stay untouched.
    moved = [v.index for v in line.data.vertices if v.co!=original.data.vertices[v.index].co]
    assert len(moved)==238*4*7 and max(moved)<4*w._WRAP
    assert all(f.material_index==original.data.polygons[f.index].material_index
               for f in line.data.polygons if f.index>=4*((w._N-1)*w._SIDES+2))
    brass = world_mesh([rail],deps)
    for part in (line,hemp):
        assert not world_mesh([part],deps).overlap(brass)
    gap = min(brass.find_nearest(line.matrix_world@line.data.vertices[index].co)[3]
              for index in moved)
    assert gap<.0005
    support = world_mesh([scene.objects['Dust · Oak.001'],oak],deps)
    contacts = {}
    for ob,span,count in ((rain,29,44),(salt,18,120)):
        touches = {i//span for i,j in world_mesh([ob],deps).overlap(support)}
        assert len(touches)==count,(ob.name,touches)
        contacts[ob.name]=len(touches)
    shell = world_mesh([scene.objects['Dust · Oak']],deps)
    old_line,new_line = world_mesh([original],deps),world_mesh([line],deps)
    prior = set(old_line.overlap(shell))
    current = set(new_line.overlap(shell))
    assert prior==current
    protected = [ob for ob in scene.objects if ob.name in ('Dust · Slide','Dust · Dry air',
                     'Dust · Cotton lint','T0 · Oil reader','T0 · Fired mantle')]
    clearance = {}
    detail = world_mesh(added[:-3]+added[-2:],deps)
    for device in protected:
        body = world_mesh([device],deps)
        clearance[device.name] = len(detail.overlap(body))
        assert not clearance[device.name]
        assert set(old_line.overlap(body))==set(new_line.overlap(body))
    return dict(contacts=contacts,bodyPairs=clearance,oldOakPairs=len(prior),minimumVertexGap_mm=round(1000*gap,4),
                movedVertices=len(moved),extraVertices=sum(len(o.data.vertices) for o in added)
                -len(original.data.vertices))


def projection(s,w,original,added,deps,bank):
    # Test the central 44-degree run under the hatch against the real bottom crop.
    cam = s.camera
    forward = cam.matrix_world.to_3x3()@Vector((0,0,-1))
    right = cam.matrix_world.to_3x3()@Vector((1,0,0))
    up = right.cross(forward).normalized()
    xres,yres = s.render.resolution_x,s.render.resolution_y
    focal = xres*cam.data.lens/cam.data.sensor_width
    eye = cam.location
    def rows(obj):
        screen = []
        for v in obj.data.vertices:
            if v.index>=4*w._WRAP or abs(atan2(v.co.x,-v.co.y))>radians(22.):
                continue
            ray = obj.matrix_world@v.co-eye
            screen.append(yres/2-focal*ray.dot(up)/ray.dot(forward))
        return [round(min(screen),2),round(max(screen),2)]
    old_rows,lifted_rows = rows(original),rows(added[4])
    assert old_rows[-1]>yres and lifted_rows[-1]<yres
    # Each projection ray stops at the near side of the nearest actual surface.
    new = [(o,world_mesh([o],deps)) for o in added]
    near = []
    for name,inv,bvh in bank:
        obj = s.objects[name]
        if obj==original:
            continue
        bounds = [obj.matrix_world@Vector(corner) for corner in obj.bound_box]
        if (min(p.y for p in bounds)<=.46 and min(p.x for p in bounds)<=0. and
               max(p.x for p in bounds)>=-1.97 and max(p.z for p in bounds)>.66 and
               min(p.z for p in bounds)<1.66):
            near.append((name,inv,bvh))
    from scenes.tide_gate.bench.paths import trace
    pixels = Counter()
    seat_cells = Counter()
    region = (64,410,394,576)
    for j in range(region[1],region[3]):
        base = forward+up*((yres/2-.5-j)/focal)
        for i in range(region[0],region[2]):
            ray = (base+right*((i+.5-xres/2)/focal)).normalized()
            who,first,face = None,4.2,None
            for ob,tree in new:
                p,n,f,d = tree.ray_cast(eye,ray,first)
                if p is not None:
                    who,first,face = ob,d,f
            if who is None or trace(near,eye,ray,first)[0]:
                continue
            mat = who.data.materials[who.data.polygons[face].material_index]
            if who==added[1]:
                spot = who.data.polygons[face].center
                if spot.z>=.904:
                    seat_cells['L' if spot.x<0. else 'R'] += 1
                elif spot.z<.864:
                    seat_cells['belowRope'] += 1
            pixels[who.name.split(' · ')[-1]+' / '+mat.name.split(' · ')[-1]] += 1
    assert seat_cells['L']>10 and seat_cells['R']>10 and seat_cells['belowRope']>0
    return dict(seatAreas=dict(seat_cells),oldRows=old_rows,raisedRows=lifted_rows,nearObjects=len(near),
                sample=region,pixels=dict(pixels))

def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot',type=Path,required=True)
    parser.add_argument('--report',type=Path)
    opt = parser.parse_args()
    scene,record,expose = frozen(opt.snapshot)
    from scenes.tide_gate.bench import paths
    w = load()
    original = scene.objects['T0 · Mooring lines']
    signature = expose.signatures(scene)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    names = [o.name for o in scene.objects]
    before = original_state(scene,names)
    bank = list(paths.visible_shells(scene,deps))
    old_tree = world_mesh([original],deps)
    channels = paths.channel(scene,bank)
    start = time.monotonic()
    report = w.build(scene)
    bpy.context.view_layer.update()
    report.update(build_s=round(time.monotonic()-start,3),baseline=record['faces'])
    print(report,flush=True)
    deps = bpy.context.evaluated_depsgraph_get()
    added = [scene.objects[key] for key in report['objects']]
    after = original_state(scene,names)
    assert after[original.name][2:4]==(True,True)
    after[original.name] = after[original.name][:2]+(False,False)+after[original.name][4:]
    assert before==after and signature==expose.signatures(scene)
    assert before.keys()==set(o.name for o in scene.objects if o not in added)
    post = [item for item in bank if item[0]!=original.name]
    post.extend((ob.name,ob.matrix_world.inverted_safe(),BVHTree.FromObject(ob,deps))
                for ob in added)
    assert channels==paths.channel(scene,post)
    for angle in (21.,22.5):
        old = paths.sun(scene,bank,angle,8.2)
        assert old==paths.sun(scene,post,angle,8.2)
    report.update(targets=channels)
    report.update(mechanics=mechanics(w,original,added,deps,scene))
    print(report['mechanics'],flush=True)
    report.update(routes=directions(original,added,deps,scene,bank,old_tree))
    print(report['routes'],flush=True)
    report.update(projection=projection(scene,w,original,added,deps,bank))
    print(report['projection'],flush=True)
    if opt.report:
        opt.report.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()

