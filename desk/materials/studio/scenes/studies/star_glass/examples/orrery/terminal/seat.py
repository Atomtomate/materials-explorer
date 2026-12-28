"""Is the inclined feed still inside its plug and clear of the dish?

Read-only. Test the actual triangles in both fabrication settings. The
inlet is modelled by a solid head with the end of the fibre embedded in
it. This checks the engagement and the free opening. It cannot verify
bonding, bend strength or an assembly procedure.
"""
from math import ceil

import bpy
import numpy as np

from scenes.studies.star_glass import check
from scenes.trial import workshop
from .. import almanac, receiver, vault
from . import study


def probe(parts,angle):
    holes=almanac.layout(vault.index_mask())
    base,_,_=receiver.centre(holes[12],15.)
    _,positions,_=study.setting(angle)
    end,axis,r=positions[12]
    assert (base+15.*axis-end).length<.001
    base=np.array(base,dtype=float)
    axis=np.array(axis,dtype=float)
    axis/=np.linalg.norm(axis)
    pin=parts['stars.fibre'+str(study.N)]
    plug=parts['stars.ports'+str(holes[12][3])]
    plate=parts['stars.vault']
    assert pin.hits(plug) and not pin.hits(plate)
    delta=pin.xyz-base
    z=delta@axis
    radii=np.linalg.norm(delta-z[:,None]*axis,axis=1)
    assert abs(z.min())<.001 and abs(z.max()-15.+.898*r)<.001
    limit=radii.max()
    assert abs(limit-.093)<.001
    # Distance to a set of triangles can decrease by at most the distance
    # travelled. Allow half of one sample interval and the entire envelope.
    step=(z.max()-z.min())/ceil((z.max()-z.min())/.005)
    points=base+np.linspace(z.min(),z.max(),1+int(round((z.max()-z.min())/step)))[:,None]*axis
    dist=np.array([plate.tree.find_nearest(c)[3] for c in points])
    allowance=.0005
    gap=dist.min()-step/2-limit-allowance
    # Intersect the actual sides of the plug from each vertex of the
    # end face and its centre. Rays in both directions must leave the solid.
    vertices=pin.xyz[z<.001]
    tip=np.vstack((base,vertices))
    def departures(direction):
        hits=[plug.tree.ray_cast(p,direction,.95) for p in tip]
        assert all(point is not None and np.dot(n,direction)>0 for point,n,_,_ in hits)
        return np.array([hit[3] for hit in hits])
    front,rear=departures(axis),departures(-axis)
    print('Turn',angle,'degrees. Radius, sample step and minimum gap in mm',
          *np.round([limit,step,gap],5))
    print('Probe points',len(tip),'axis depth, front range, rear range',
          *np.round([front[0],front.min(),front.max(),rear.min(),rear.max()],5))
    assert gap>.01 and front.min()>.008 and rear.min()>.25


def run():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with workshop.section('02 · Star glass'):
        root=study.fixed.build(workshop.materials())
    group=bpy.data.collections['02 · Star glass']
    for angle in (0,-15):
        if angle:
            study.refit(root,angle)
        bpy.context.view_layer.update()
        probe(check.snapshot(group),angle)
    print('Passed both seats')


if __name__=='__main__':
    run()
