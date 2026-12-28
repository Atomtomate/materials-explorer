"""Audit the assembled meshes, independent of the lighting renders."""
from hashlib import sha256
import json
from math import cos, sin, radians, hypot, tau, tan

import bpy
import cycles_device
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from . import module as locker
from .study import CACHE, CLOSE, SUN, SKY, camera_recipe, digest, project, stage, sun_direction


def fixtures(s):
    """Combine the evaluated solid meshes in world coordinates, omitting air and lint."""
    bpy.context.view_layer.update()
    dag = bpy.context.evaluated_depsgraph_get()
    verts,polys = [],[]
    for obj in s.objects:
        if obj.type != 'MESH' or obj.name in (locker.PREFIX+locker.MOTES,locker.PREFIX+locker.AIR):
            continue
        ev = obj.evaluated_get(dag)
        mesh = ev.data
        start = len(verts)
        verts.extend(ev.matrix_world @ v.co for v in mesh.vertices)
        polys.extend(tuple(start+i for i in p.vertices) for p in mesh.polygons)
    return BVHTree.FromPolygons(verts,polys)


def clear(tree, p, direction):
    return tree.ray_cast(p,direction.normalized(),2.0)[0] is None


def inspect(width):
    s,device = stage(CLOSE,width,1,173,None)
    meta = locker.build(s)
    tree = fixtures(s)
    sun = sun_direction()
    a, e = radians(38),radians(37)
    day = Vector((sin(a)*cos(e),cos(a)*cos(e),sin(e)))
    ortho = sun.orthogonal().normalized()
    side = sun.cross(ortho)
    rim = [sun + tan(radians(SUN['diameter']/2))*(ortho*cos(i*tau/12)+side*sin(i*tau/12))
           for i in range(12)]
    specs = []
    for i,(point,u,v) in enumerate(locker.layout()):
        p = Vector(locker.world(point))
        px = project(s,point)
        c = Vector(point)
        corners = [project(s,c+d) for d in (-u,v,u,-.84*v)]
        area = abs(sum(x*q-y*r for (x,y),(r,q) in zip(corners,corners[1:]+corners[:1])))/2
        specs.append(dict(id=i,uvz=point,xy=px,lengthMM=2*u.length*1000,
                          widthMM=1.84*v.length*1000,areaPx=area,
                          visible=clear(tree,p,s.camera.location-p),sun=clear(tree,p,sun),
                          day=clear(tree,p,day),rim=sum(clear(tree,p,d) for d in rim)))
    slide = s.objects[locker.PREFIX+locker.BLIND]
    slide.location.z += .064
    blocked = fixtures(s)
    for spec in specs:
        p = Vector(locker.world(spec['uvz']))
        spec['shut'] = clear(blocked,p,sun)
        spec['shutRim'] = sum(clear(blocked,p,d) for d in rim)
    # Centre of the ray bundle entering the lower louvre gap at its outer surface.
    a = radians(SUN['azimuth'])+locker.PHI
    anchor = (.42742,.17003,1.077)
    strip = []
    for u in (-.023,.085):
        h = (anchor[0]-u)/sin(a)
        v,z = anchor[1]-h*cos(a),anchor[2]-h*tan(radians(SUN['elevation']))
        p = Vector(locker.world((u,v,z)))
        assert clear(tree,p,sun) and not clear(blocked,p,sun)
        assert clear(tree,p,s.camera.location-p)
        strip.append(project(s,(u,v,z)))
    assert not any(d['shut'] or d['shutRim'] for d in specs)
    assert sum(d['sun'] and d['visible'] for d in specs) >= 10
    s.camera.location = (0,-3.4,1.64)
    s.camera.rotation_euler = (Vector((0,15,1.8608))-s.camera.location).to_track_quat('-Z','Y').to_euler()
    s.camera.data.lens = 32
    s.render.resolution_x,s.render.resolution_y = 1920,1080
    bpy.context.view_layer.update()
    for spec,(point,u,v) in zip(specs,locker.layout()):
        c = Vector(point)
        a,b = project(s,c-u),project(s,c+u)
        spec['lengthAt1920'] = hypot(a[0]-b[0],a[1]-b[1])
    return dict(width=width,height=width*9//16,module=digest(locker.__file__),adapter=device,
                camera=camera_recipe(CLOSE),sun=SUN,sky=SKY,strip=strip,clumps=specs)


def verify_build():
    rows = []
    for state,mood in [('field','dawn'),('control','day'),('field','night')]:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = bpy.context.scene
        cycles_device.configure(s)
        s['tideMood'] = mood
        s['tidePilot'] = s['tideStar'] = True
        prior = (s.world,s.camera,s.render.engine,s.view_settings.exposure,dict(s.items()))
        res = locker.build(s,state)
        json.dumps(res)
        assert prior == (s.world,s.camera,s.render.engine,s.view_settings.exposure,dict(s.items()))
        assert res['mood']==mood and res['state']==state and res['emitters']==0
        assert all(m.name.startswith(locker.PREFIX) for o in s.objects for m in o.data.materials)
        sig = sha256()
        bpy.context.view_layer.update()
        dag = bpy.context.evaluated_depsgraph_get()
        bounds = []
        for o in sorted(s.objects,key=lambda item:item.name):
            assert o.type=='MESH' and o.name.startswith(locker.PREFIX)
            assert o.hide_render == (state=='control' and o.name in
                                     (locker.PREFIX+locker.AIR,locker.PREFIX+locker.MOTES))
            mesh = o.evaluated_get(dag).data if not o.hide_viewport else o.data
            # Unparented, unconstrained. Hidden control objects do not evaluate matrix_world.
            basis = o.matrix_basis
            sig.update(str(tuple(tuple(r) for r in basis)).encode())
            for v in mesh.vertices:
                x,y,z = basis @ v.co
                bounds.append((hypot(x+.98,y+.25),z))
            for v in o.data.vertices:
                sig.update(str(tuple(v.co)).encode())
            for p in o.data.polygons:
                sig.update(str(tuple(p.vertices)).encode())
            for m in o.data.materials:
                for n in m.node_tree.nodes:
                    assert n.type != 'EMISSION'
                    if n.type == 'BSDF_PRINCIPLED':
                        assert n.inputs['Emission Strength'].default_value == 0
        r,z = zip(*bounds)
        assert max(r)<.480001 and abs(min(z)-.805)<1e-6 and abs(max(z)-1.197)<1e-6
        rows.append(dict(meta=res,geometry=sig.hexdigest(),maxRadius=max(r),z=[min(z),max(z)]))
    assert len({row['geometry'] for row in rows})==1
    return rows


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--width',type=int,default=720)
    args = parser.parse_args()
    builds = verify_build()
    print(json.dumps(builds,indent=2))
    info = inspect(args.width)
    info['builds'] = builds
    CACHE.mkdir(parents=True,exist_ok=True)
    (CACHE/'survey.json').write_text(json.dumps(info,indent=2)+'\n',encoding='utf8')
    print('Centre rays', {k:sum(r[k] for r in info['clumps']) for k in ('visible','sun','shut','day')})
    print('Shaft strip',info['strip'])
