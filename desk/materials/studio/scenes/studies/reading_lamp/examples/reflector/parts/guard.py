"""Check meridians, new boundaries and the lamp-panel clearance without rendering."""
import argparse
from itertools import combinations
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
import numpy as np
from scenes.studies.reading_lamp.examples.fitting import check
from scenes.studies.reading_lamp.examples.fitting.hardware import coordinates
from scenes.studies.reading_lamp import check_detail
from . import turning as study,turn

HEAD=('shade','socket','socket.nut','shade.liner','globe.neck','globe.keeper','globe.envelope','bulb')


def local(obj,T):
    h=T@obj.matrix_world
    xyz=coordinates(obj.data)
    return xyz@np.asarray(h.to_3x3()).T+np.asarray(h.translation)


def audit(version,shape='bell'):
    root=study.experiment(check.setup(),{'shade':shape},version)
    bpy.context.view_layer.update()
    p=turn.parts(root)
    assert len(p)==len([o for o in root.children_recursive if o.get('partId')])
    print(len(p),'parts',shape,version,flush=True)
    ref=p['bulb'].matrix_world.inverted()
    panel=V((-7,-18,0))
    target=V((277,0,85))
    center=p['bulb'].matrix_world.translation+panel
    n=(target-center).normalized()
    coords=ref@center
    normal=ref.to_3x3()@n
    t={}
    for key in HEAD:
        if key not in p:
            continue
        data=p[key].data
        xyz=local(p[key],ref)
        tree,a,faces=check_detail.geometry(data)
        t[key]=(BVHTree.FromPolygons(xyz.tolist(),faces.tolist(),all_triangles=True),faces,xyz)
        crossings=tree.overlap(tree)
        print(key,len(a),'vertices;',len(crossings),'crossings, plane',
              round(float(((np.asarray(coords)-xyz)@np.asarray(normal)).min()),4))
        assert not crossings
    for a,b in combinations(t,2):
        hit=t[a][0].overlap(t[b][0])
        if not hit:
            continue
        z=[]
        for i,k in hit:
            lo,hi=[],[]
            for obj,index in [(a,i),(b,k)]:
                x=t[obj][2][np.asarray(t[obj][1][index]),2]
                lo.append(min(x));hi.append(max(x))
            z.append(min(hi)-max(lo))
        print(a,b,'pairs:',len(hit),'max local height overlap',round(float(max(z)),5))
        assert max(z)<.0002,(a,b)
    print('passed',version,shape,flush=True)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('jobs',nargs='+')
    options=parser.parse_args()
    for spec in options.jobs:
        audit(*spec.split(':'))
