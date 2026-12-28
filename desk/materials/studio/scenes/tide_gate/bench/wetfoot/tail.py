"""Verify the independently selectable rear tail on the complete frozen fitting."""
from argparse import ArgumentParser
import json
from pathlib import Path

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from check import directions, frozen, load, original_state, world_mesh


def loop(line,index):
    spans = (494,494,127,161)
    start = sum(spans[:index])*28
    stop = start+spans[index]*28
    pts = [line.matrix_world@v.co for v in line.data.vertices[start:stop]]
    faces = [tuple(i-start for i in p.vertices) for p in line.data.polygons
             if start<=p.vertices[0]<stop]
    return BVHTree.FromPolygons(pts,faces)


def check_bends(line,binding,stations=161,offset=None):
    for ob in (line,binding):
        bm = bmesh.new()
        bm.from_mesh(ob.data)
        assert all(e.is_contiguous for e in bm.edges)
        assert all(f.calc_area()>0 for f in bm.faces)
        bm.free()
    for strand in range(4):
        root = len(line.data.vertices)-stations*28 if offset is None else offset
        start = root+stations*7*strand
        stop = start+stations*7
        pts = [v.co for v in line.data.vertices[start:stop]]
        faces = [tuple(i-start for i in p.vertices) for p in line.data.polygons
                 if start<=p.vertices[0]<stop]
        bvh = BVHTree.FromPolygons(pts,faces)
        assert not bvh.overlap(bvh)


def audit(scene,before,after,binding,patches,ranks,bank,deps):
    active = {v.index for v in after.data.vertices if v.co!=before.data.vertices[v.index].co}
    start = len(before.data.vertices)-161*28
    assert active=={start+(s*161+j)*7+i for s in range(4) for j in range(35) for i in range(7)}
    assert all(f.material_index==before.data.polygons[f.index].material_index
               for f in after.data.polygons)
    check_bends(after,binding)
    first,second,tag = [tree for _,tree in patches]
    assert not tag.overlap(tag) and not tag.overlap(second)
    old,new = loop(before,3),loop(after,3)
    assert not tag.overlap(new)
    old_counts = [len(old.overlap(tree)) for tree in ranks]
    new_counts = [len(new.overlap(tree)) for tree in ranks]
    assert old_counts==[662,590,0] and new_counts==[0,0,0]
    assert not any(tag.overlap(tree) for tree in ranks)
    audit = {}
    bundle = [q for p,tree in patches for q in p]
    bounds = [(min(v[k] for v in bundle),max(v[k] for v in bundle)) for k in range(3)]
    inspected = 0
    for name,inv,bvh in bank:
        if name==before.name:
            continue
        obj = scene.objects[name]
        box = [obj.matrix_world@Vector(c) for c in obj.bound_box]
        if any(max(v[k] for v in box)<a or min(v[k] for v in box)>b
               for k,(a,b) in enumerate(bounds)):
            continue
        inspected += 1
        static = world_mesh([obj],deps)
        a,b,c = (len(static.overlap(tree)) for tree in (first,second,tag))
        if a or b or c:
            audit[name] = (a,b,c)
    print('Modified patch intersections',audit)
    assert audit=={'Dust · Oak': (45,0,0)}
    old_deck = world_mesh([scene.objects['T0 · Slippery running boards']],deps)
    cover = world_mesh([scene.objects['Dust · Oak']],deps)
    gap = {}
    for name,tree in [('planks',old_deck),('oak',cover),('outer',ranks[1])]:
        gap[name] = round(1000*min(tree.find_nearest(after.matrix_world@after.data.vertices[v].co)[3]
                                     for v in active),4)
    gap['twine'] = round(1000*min(new.find_nearest(pt)[3] for pt in patches[2][0]),4)
    assert set(old.overlap(old_deck))==set(new.overlap(old_deck))
    assert not new.overlap(cover) and not any(q.overlap(cover) for q in ranks)
    residual = {}
    for name in ('T0 · Slippery running boards','T0 · Spray garden','T0 · Salt spray on the landing'):
        tree = world_mesh([scene.objects[name]],deps)
        residual[name] = [len(tree.overlap(q)) for q in [*ranks,new]]
    residual['visibleEndOuter'] = len(ranks[2].overlap(ranks[1]))
    return dict(gaps_mm=gap,contacts=audit,checked=inspected,priorLoopPairs=old_counts,
                currentLoopPairs=new_counts,existingContacts=residual)

def frusta(views,patches,static,scale,external,whole):
    from scenes.tide_gate.bench.paths import trace
    result = {}
    verts = [point for mesh,tree in patches for point in mesh]
    for name,(eye,target,lens) in views.items():
        eye = Vector(eye)
        f = (Vector(target)-eye).normalized()
        r = f.cross(Vector((0,0,1))).normalized()
        u = r.cross(f)
        xres,yres = 1024*scale,576*scale
        focus = lens*xres/36
        rays = [v-eye for v in verts]
        if max(f.dot(v) for v in rays)<=0:
            result[name] = 'behind'
            continue
        if min(f.dot(v) for v in rays)<=0:
            # Frustum planes still exclude the changed piece when entirely outside.
            assert any(all((v.dot(d)*focus+k*f.dot(v))<0 for v in rays)
                       for k,d in ((xres/2,r),(xres/2,-r),(yres/2,u),(yres/2,-u))),name
            result[name] = 'outside'
            continue
        x = [xres/2+focus*r.dot(v)/f.dot(v) for v in rays]
        y = [yres/2-focus*u.dot(v)/f.dot(v) for v in rays]
        x0,x1 = max(0,int(min(x))-1),min(xres,int(max(x))+2)
        y0,y1 = max(0,int(min(y))-1),min(yres,int(max(y))+2)
        if x1<=x0 or y1<=y0:
            result[name] = 'outside'
            continue
        hits_in_gap,occupied = [],0
        for j in range(y0,y1):
            base = f+u*((yres/2-.5-j)/focus)
            for i in range(x0,x1):
                d = (base+r*((i+.5-xres/2)/focus)).normalized()
                hits = [(t,k) for k,(v,tree) in enumerate(patches)
                        if (t:=tree.ray_cast(eye,d)[-1]) is not None]
                if not hits:
                    continue
                occupied += 1
                limit,index = min(hits)
                if any(tree.ray_cast(eye,d,limit)[0] is not None for tree in static):
                    continue
                if trace(external,eye,d,limit)[0] is not None:
                    continue
                # If only the changed surface is exposed, test both complete ropes.
                # A shift between two plies still masks the same camera ray.
                old,new = [tree.ray_cast(eye,d) for tree in whole]
                assert old[0] is not None and new[0] is not None,(name,i,j)
                assert trace(external,eye,d,max(old[3],new[3]))[0] is None
                hits_in_gap.append(dict(pixel=(i,j),body=index,oldPolygon=old[2],
                                  newPolygon=new[2],depthChange_mm=round((new[3]-old[3])*1000,3)))
        result[name] = dict(bounds=(x0,y0,x1,y1),grid=(x1-x0)*(y1-y0),
                            occupied=occupied,changedOcclusion=0,sameLine=hits_in_gap)
    return result


def patch(ob,kind='tail'):
    if kind=='tail':
        start = len(ob.data.vertices)-161*28
        wanted = [start+(s*161+j)*7+i for s in range(4) for j in range(36) for i in range(7)]
    elif kind=='fixed':
        start = len(ob.data.vertices)-161*28
        wanted = [start+(s*161+j)*7+i for s in range(4) for j in range(35,161) for i in range(7)]
    else:
        wanted = list(range(len(ob.data.vertices)))
    vmap = {v:i for i,v in enumerate(wanted)}
    vertices = [ob.matrix_world@ob.data.vertices[i].co for i in wanted]
    faces = [tuple(vmap[i] for i in f.vertices) for f in ob.data.polygons
             if all(i in vmap for i in f.vertices)]
    return vertices,BVHTree.FromPolygons(vertices,faces)

def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot',type=Path,required=True)
    parser.add_argument('--report',type=Path)
    opt = parser.parse_args()
    scene,record,expose = frozen(opt.snapshot)
    from scenes.tide_gate.bench import paths
    w = load()
    base = w.build(scene)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    original = scene.objects[base['objects'][4]]
    names = [o.name for o in scene.objects]
    before = original_state(scene,names)
    mats = tuple(m.name for m in bpy.data.materials)
    signature = expose.signatures(scene)
    bank = list(paths.visible_shells(scene,deps))
    targets = paths.channel(scene,bank)
    old_tree = world_mesh([original],deps)
    report = w.seat_tail(scene)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    line,binding = [scene.objects[key] for key in report['objects']]
    after = original_state(scene,names)
    assert after[original.name][2:4]==(True,True)
    after[original.name] = after[original.name][:2]+(False,False)+after[original.name][4:]
    assert before==after and signature==expose.signatures(scene)
    assert mats==tuple(m.name for m in bpy.data.materials)
    assert before.keys()==set(o.name for o in scene.objects if o not in (line,binding))
    post = [item for item in bank if item[0]!=original.name]
    static = post.copy()
    post.extend((ob.name,ob.matrix_world.inverted_safe(),BVHTree.FromObject(ob,deps))
                for ob in (line,binding))
    assert targets==paths.channel(scene,post)
    report.update(targets=targets)
    for angle in (21.,22.5):
        assert paths.sun(scene,bank,angle,8.2)==paths.sun(scene,post,angle,8.2)
    patches = [patch(original),patch(line),patch(binding,'binding')]
    ranks = [loop(original,i) for i in range(3)]
    report.update(mechanics=audit(scene,original,line,binding,patches,ranks,bank,deps))
    print(report['mechanics'],flush=True)
    blockers = [world_mesh([scene.objects[name]],deps) for name in
                ('T0 · Spray garden','T0 · Wetfoot · Staves','T0 · Wetfoot · Runoff','Dust · Oak')]
    blockers.extend([patch(original,'fixed')[1],*ranks])
    report['views'] = {}
    whole = [old_tree,world_mesh([line],deps)]
    for k in (1,2,4,8):
        row = frusta(expose.VIEWS,patches,blockers,k,static,whole)
        assert all(v in ('outside','behind') for key,v in row.items() if key!='inlet')
        print(k,row,flush=True)
        report['views'][k] = row
    report.update(routes=directions(original,[line,binding],deps,scene,bank,old_tree))
    print(report['routes'],flush=True)
    if opt.report:
        opt.report.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    assert all(not row['inlet']['sameLine'] for k,row in report['views'].items() if k<=4)
    assert len(report['views'][8]['inlet']['sameLine'])<=2


if __name__=='__main__':
    main()

