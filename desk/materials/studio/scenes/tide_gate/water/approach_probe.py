"""Sample the actual held mesh and dock for a CPU translation search. No renders."""
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
import assembly
from turn_run import fit


def rays(scene,t,eye,aim,lens):
    mesh=scene.objects[t.P+'Open tide'].data
    mesh.calc_loop_triangles()
    vs=[v.co.copy() for v in mesh.vertices]
    ns=[n.vector.copy() for n in mesh.vertex_normals]
    faces=[tuple(f.vertices) for f in mesh.loop_triangles]
    water=BVHTree.FromPolygons(vs,faces,all_triangles=True)
    deps=bpy.context.evaluated_depsgraph_get()
    dock=[o.evaluated_get(deps) for o in scene.objects if o.name in
          ('T0 · Slippery running boards','T0 · Dowel plugs and dog spikes')]
    assert len(dock)==2
    blockers=[(BVHTree.FromObject(o,deps),o.matrix_world.inverted()) for o in dock]
    blockers=[(tree,m@Vector(eye),m.to_3x3()) for tree,m in blockers]
    eye=Vector(eye)
    f=(Vector(aim)-eye).normalized()
    right=f.cross(Vector((0,0,1))).normalized()
    up=right.cross(f)
    fac=36/(1024*lens)
    a=np.zeros((180,480,5),dtype='<f4')
    eta=1/1.333
    for v in range(396,576):
        base=f+up*((287.5-v)*fac)
        for u in range(544,1024):
            direction=(base+right*((u-511.5)*fac)).normalized()
            p,_,idx,length=water.ray_cast(eye,direction)
            if p is None or any(tree.ray_cast(start,rot@direction,length)[0] is not None
                                for tree,start,rot in blockers):
                continue
            i,j,k=faces[idx]
            n=barycentric_transform(p,vs[i],vs[j],vs[k],ns[i],ns[j],ns[k]).normalized()
            c=-direction.dot(n)
            if c<=0:
                continue
            out=eta*direction+(eta*c-(1-eta*eta*(1-c*c))**.5)*n
            a[v-396,u-544]=(*p,-out.x/out.z,-out.y/out.z)
    return a


def main():
    sys.path.insert(0,str(assembly.DEFAULT))
    from scenes.tide_gate import expose,water
    water.__path__.append(str(assembly.HERE))
    from scenes.tide_gate.water import turned as t
    spec=SimpleNamespace(view='inlet',width=1024,seed=1827,samples=24,bounces=5,ev=0.,
                         groups=False,control=[],without=[],lamps=['all'])
    s,rec=expose.assemble(spec,'day')
    source=json.loads((assembly.HERE/'assembly'/'meter.json').read_text(encoding="utf-8"))
    assert rec['source']==source['day-base']['source']
    t.apply(s)
    fit(s,t)
    bpy.context.view_layer.update()
    dest=assembly.DEST.parent/'approach'
    dest.mkdir(exist_ok=True,parents=True)
    a=rays(s,t,*expose.VIEWS['inlet'])
    assert np.isfinite(a).all() and (a[:,:,4]>0).sum()>60000
    a.tofile(dest/'paths.f32')
    print("Sampled",int((a[:,:,4]>0).sum()),"open water paths",flush=True)


if __name__=="__main__":
    main()
