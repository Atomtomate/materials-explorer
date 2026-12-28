"""What does an actual hole in the astronomical arch admit?

The archived full-height survey includes all opaque obstructions and the
four underwater planes. This second, much denser check against the brass
alone also checks the bore perimeter and a small range of solar positions.
"""
from pathlib import Path
from argparse import ArgumentParser
from math import sin,cos,tau,radians,tan
import bpy  # Registers standalone mathutils when run from the Studio interpreter.
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import json
from ..joinery import Hull,axes
from .. import sighting,transit,expose
from .solar import disc
from .paths import axis


def check(dest,n=2049):
    cases=[(21.,8.2),(21.1,8.2),(20.9,8.2),(21.,8.31),(21.,8.09),(22.5,8.2)]
    eye=Vector((0,-3.4,1.64))
    mirror=Vector((eye.x,eye.y,-eye.z))
    u,v,d=axes(sighting.bearing())
    origin=Vector(sighting.CENTRE)
    record=dict(samples=n,source={p.__name__:expose.digest(Path(p.__file__)) for p in (sighting,transit)},
                diameter=.65,observer=list(eye))
    assert n>=2049
    radius=(origin-eye).length*tan(radians(.325))
    for name in ('solid','bore'):
        h=Hull(None,{},'Limb')
        info=transit.rings(h,sight=name=='bore')
        b=BVHTree.FromPolygons(h.pts,h.faces)
        rows=[]
        for a,e in cases:
            rays=list(disc(axis(a,e),record['diameter'],n))
            below=[mirror-q*(mirror.z/q.z) for q in rays]
            def visible(points):
                return sum(b.ray_cast(p,q,100.)[0] is None for p,q in zip(points,rays))
            rows.append(dict(azimuth=a,elevation=e,eye=visible([eye]*n),glint=visible(below)))
        # A radial check on both sides of the intended edge.
        # n azimuthal samples at each radius, evaluated at the mid-plane.
        bands=[]
        for r in (radius,.45,.50,.53,.54,.55,.56,.57,.60,.65,.70,.76,.80,.85,.90):
            pts=[origin+r*(u*cos(tau*j/n)+v*sin(tau*j/n)) for j in range(n)]
            hits=[b.ray_cast(eye,(p-eye).normalized(),100.)[0] for p in pts]
            bands.append(dict(radius=r,open=sum(x is None for x in hits)))
        if info:
            assert all(q['open']==n for q in bands if q['radius']<=.54)
            assert all(q['open']==0 for q in bands if .57<=q['radius']<=.80)
            assert all(t['eye']==n for t in rows[:5])
        record[name]=dict(faces=len(h.faces),info=info,states=rows,perimeter=bands)
        print(name,len(h.faces),[(r['eye'],r['glint']) for r in rows],flush=True)
        print([i['open'] for i in bands],flush=True)
    for x,y in zip(record['solid']['states'][:5],record['bore']['states'][:5]):
        assert x['glint']==y['glint']
    assert not dest.exists()
    dest.write_text(json.dumps(record,indent=2)+'\n',encoding='utf8')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path)
    p.add_argument('--samples',type=int,default=2049)
    args=p.parse_args()
    check(args.dest,args.samples)
