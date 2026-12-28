"""Check the dressed forward end with both choices of rear end, using CPU geometry."""
from argparse import ArgumentParser
from collections import Counter
import json
from math import sin, cos, tan, radians
from pathlib import Path

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from check import directions, frozen, load, original_state, world_mesh
from tail import check_bends,loop


BASE = 2*494*28
STOP = BASE+127*28
BEARINGS = (21.,22.5,25.)


def audit(scene,before,after,binding,patches,ranks,bank,deps):
    active = {v.index for v in after.data.vertices if v.co!=before.data.vertices[v.index].co}
    assert active==set(range(BASE,STOP))
    assert all(f.material_index==before.data.polygons[f.index].material_index
               for f in after.data.polygons if f.index<27624 or f.index>=31160)
    for vertex in after.data.vertices:
        key = vertex.index
        if key in active:
            continue
        a = before.data.attributes['laid_hemp'].data[key].vector
        b = after.data.attributes['laid_hemp'].data[key].vector
        assert tuple(a)==tuple(b)
    check_bends(after,binding,127,BASE)
    first,second,tag = patches
    assert not tag.overlap(tag) and not tag.overlap(second)
    old_counts = [len(first.overlap(tree)) for tree in ranks]
    new_counts = [len(second.overlap(tree)) for tree in ranks]
    assert old_counts==[0,771,0] and new_counts==[0,0,0]
    assert not any(tag.overlap(tree) for tree in ranks)
    touched = {}
    bundle = [ob.matrix_world@ob.data.vertices[i].co for ob in (before,after)
              for i in active]+[binding.matrix_world@v.co for v in binding.data.vertices]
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
        a,b,c = (len(static.overlap(tree)) for tree in patches)
        if a or b or c:
            touched[name] = (a,b,c)
    print('Modified patch intersections',touched)
    assert not touched
    gap = {}
    for key in ('Slippery running boards','Dowel plugs and dog spikes','Salt spray on the landing'):
        tree = world_mesh([scene.objects['T0 · '+key]],deps)
        gap[key] = round(1000*min(tree.find_nearest(after.matrix_world@after.data.vertices[v].co)[3]
                                     for v in active),4)
    for key,bvh in [('twine',second),('support',ranks[1])]:
        gap[key] = round(1000*min(bvh.find_nearest(binding.matrix_world@v.co)[3]
                                     for v in binding.data.vertices),4)
    assert gap['Slippery running boards']<.5 and gap['support']<.5
    return dict(gaps_mm=gap,contacts=touched,checked=inspected,priorLoopPairs=old_counts,
                currentLoopPairs=new_counts,individualStrands=4)


def louvres(scene,deps,bank,post,patches):
    """Probe the cabinet slit and the three downward opals independently."""
    from scenes.tide_gate.bench import paths
    from scenes.tide_gate.expose import VIEWS
    from scenes.tide_gate.dust import module as dust
    solids = [o for o in scene.objects if o.name.startswith(dust.PREFIX)
              and o.name not in (dust.PREFIX+dust.MOTES,dust.PREFIX+dust.AIR)]
    locker = world_mesh(solids,deps)
    blind = world_mesh(solids,deps,slide=True)
    eyes = (scene.camera.location,Vector(VIEWS['hatch'][0]))
    out = {}
    samples = []
    for angle in BEARINGS:
        d = paths.axis(angle,8.2)
        a = radians(angle)+dust.PHI
        counts = Counter()
        for k in range(17):
            u = -.023+.108*k/16
            h = (.42742-u)/sin(a)
            p = Vector(dust.world((u,.17003-h*cos(a),1.077-h*tan(radians(8.2)))))
            samples.append(p)
            assert blind.ray_cast(p,d,4.)[0] is not None
            counts['closed'] += 1
            counts['open'] += int(locker.ray_cast(p,d,4.)[0] is None)
            assert paths.trace(bank,p,d)==paths.trace(post,p,d)
            counts['sunlit'] += int(paths.trace(post,p,d)[0] is None)
            for eye in eyes:
                ray = eye-p
                assert paths.trace(bank,p,ray.normalized(),ray.length)==paths.trace(post,p,ray.normalized(),ray.length)
        out[str(angle)] = dict(counts)
    # Check every path from centres on the lamp's lower face to the cotton,
    # slit, tally and two raised screws. Any occlusion by the old cabinet stays.
    shoe = scene.objects['T0 · Lamp shoe']
    opals = [f for f in shoe.data.polygons
             if shoe.data.materials[f.material_index].name.endswith('Reading lamp lower opal')]
    assert len(opals)==3
    targets = samples+[Vector(dust.world(p)) for p,_,_ in dust.layout()]
    for theta,z in ((-27.4,.9265),(27.4,.9265),(36.1,1.017)):
        a = radians(theta)
        targets.append(Vector(dust.world((.469*sin(a),-.469*cos(a),z))))
    count = 0
    for face in opals:
        pts = [shoe.matrix_world@shoe.data.vertices[i].co for i in face.vertices]
        for j in range(5):
            for k in range(3):
                u,v = (k+.5)/3,(j+.5)/5
                q = pts[0].lerp(pts[1],u).lerp(pts[3].lerp(pts[2],u),v)
                for target in targets:
                    ray = target-q
                    assert not any(t.ray_cast(q,ray.normalized(),ray.length)[0] for t in patches)
                    count += 1
    out['shoe'] = dict(opals=len(opals),paths=count)
    return out

def frusta(views,patches,scale,external,unchanged,verts,tag,scene):
    from scenes.tide_gate.bench.paths import trace
    result = {}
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
        region,visibility,old_labels,new_labels = [],Counter(),Counter(),Counter()
        tops = {}
        for j in range(y0,y1):
            base = f+u*((yres/2-.5-j)/focus)
            for i in range(x0,x1):
                d = (base+r*((i+.5-xres/2)/focus)).normalized()
                hits = [tree.ray_cast(eye,d) for tree in patches]
                if all(hit[0] is None for hit in hits):
                    continue
                # One of the changed meshes may be hidden by an unchanged turn.
                fixed = min((tree.ray_cast(eye,d)[-1] or 800. for tree in unchanged))
                if all(h[-1] is None or h[-1]>=fixed for h in hits):
                    continue
                who,where = trace(external,eye,d,fixed)
                old = hits[0][0] is not None and hits[0][3]<where
                new = min(((h[3],k) for k,h in enumerate(hits[1:],1)
                           if h[0] is not None and h[3]<where),default=None)
                if old or new:
                    region.append((i,j))
                    visibility['old'] += int(old)
                    visibility['new'] += int(bool(new))
                    cell = who or 'mooring line'
                    if ('Copper register' in cell or 'Dust · ' in cell
                            or 'Wetfoot · Rope seat' in cell):
                        hit = scene.objects[cell].matrix_world.inverted_safe()@(eye+d*where)
                        tops[cell] = max(tops.get(cell,-1.),round(hit.z,6))
                        # The drum trim and the ends of the rope shelf are visible
                        # behind both lays. Keep the two screws and rebate exposed.
                        assert 'Copper register' not in cell and hit.z<.902,(cell,hit)
                    if old:
                        old_labels[cell] += 1
                    if new:
                        new_labels[cell] += 1
                    if new and new[1]==2:
                        tone = tag.data.polygons[hits[2][2]].material_index
                        visibility[['tar','marker'][tone]] += 1
        bounds = None
        if region:
            bounds = [min(q[0] for q in region),min(q[1] for q in region),
                      max(q[0] for q in region),max(q[1] for q in region)]
        result[name] = dict(bounds=bounds,grid=(x1-x0)*(y1-y0),
                         pixels=dict(visibility),oldOver=dict(old_labels),newOver=dict(new_labels),maximumHeight=tops)
    return result



def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot',type=Path,required=True)
    parser.add_argument('--report',type=Path)
    parser.add_argument('--leave-rear',action='store_true')
    opt = parser.parse_args()
    scene,record,expose = frozen(opt.snapshot)
    from scenes.tide_gate.bench import paths
    w = load()
    base = w.build(scene)
    selected = None if opt.leave_rear else w.seat_tail(scene)
    bpy.context.view_layer.update()
    deps = bpy.context.evaluated_depsgraph_get()
    original = scene.objects[base['objects'][4] if not selected else selected['objects'][0]]
    names = [o.name for o in scene.objects]
    before = original_state(scene,names)
    mats = tuple(m.name for m in bpy.data.materials)
    signature = expose.signatures(scene)
    bank = list(paths.visible_shells(scene,deps))
    targets = paths.channel(scene,bank)
    old_tree = world_mesh([original],deps)
    report = w.lay_end(scene)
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
    for angle in BEARINGS:
        assert paths.sun(scene,bank,angle,8.2)==paths.sun(scene,post,angle,8.2)
    assert paths.sun(scene,bank,38.,37.)==paths.sun(scene,post,38.,37.)
    patches = [loop(original,2),loop(line,2),world_mesh([binding],deps)]
    ranks = [loop(original,i) for i in (0,1,3)]
    report.update(mechanics=audit(scene,original,line,binding,patches,ranks,bank,deps))
    print(report['mechanics'],flush=True)
    report.update(louvres=louvres(scene,deps,bank,post,patches))
    print(report['louvres'],flush=True)
    report['views'] = {}
    verts = [ob.matrix_world@ob.data.vertices[i].co for ob in (original,line)
             for i in range(BASE,STOP)]+[binding.matrix_world@v.co for v in binding.data.vertices]
    for k in (1,2):
        row = frusta(expose.VIEWS,patches,k,static,ranks,verts,binding,scene)
        print(k,row,flush=True)
        assert all(v in ('outside','behind') for key,v in row.items() if key!='inlet')
        report['views'][k] = row
    report.update(routes=directions(original,[line,binding],deps,scene,bank,old_tree,BEARINGS))
    print(report['routes'],flush=True)
    if opt.report:
        opt.report.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    main()

