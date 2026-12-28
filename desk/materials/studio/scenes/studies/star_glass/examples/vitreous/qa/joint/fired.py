"""Use the same triangles on the two sides of an enamel joint.

These are isolated inspection options. The chosen room assembly and the recut
control remain unchanged. All coordinates and all exposed surfaces are kept.
"""
import numpy as np
from library.trial.window import Finish
from scenes.studies.star_glass.study import ZERO,EAST,AXIS,CENTER
from ... import study
from ...form import land


def data(mesh):
    xyz=np.empty((len(mesh.vertices),3),'f')
    mesh.vertices.foreach_get('co',xyz.ravel())
    ids=np.empty(len(mesh.loops),'i')
    starts=np.empty(len(mesh.polygons),'i')
    mesh.loops.foreach_get('vertex_index',ids)
    mesh.polygons.foreach_get('loop_start',starts)
    return xyz,ids,starts,np.diff(np.r_[starts,len(ids)])


def contact(xyz,ids,starts,size):
    # Only faces bounded by both inlay solids. The top 35 microns of
    # every pocket and the white face itself stay open to the room.
    x,y,z=((xyz-np.asarray(CENTER))@np.asarray([ZERO,EAST,AXIS]).T).T
    depth=166.+land(z,.805)[0]-np.hypot(x,y)
    band=(z>-1.)&(z<5.55)
    floor=band&(abs(depth-.115)<.0002)
    rim=band&(abs(depth-.035)<.0002)
    bed=(size==3)&np.logical_and.reduceat(floor[ids],starts)
    tally=lambda hit:np.add.reduceat(hit[ids].astype('i'),starts)
    sides=(size==4)&(tally(floor)==2)&(tally(rim)==2)
    return bed|sides


def aligned(mesh,xyz,ids,starts,sizes):
    # Reverse winding is not enough on a warped quad. Start each white
    # wall at the same upper vertex as the wall in the blue. The evaluated
    # pairs will then share their first-to-third diagonal exactly.
    quad=starts[sizes==4,None]+np.arange(4)
    order=np.arange(len(ids))
    order[quad]=np.roll(quad,1,axis=1)
    normal=np.empty((len(ids),3),'f')
    mesh.corner_normals.foreach_get('vector',normal.ravel())
    study._bulk(mesh,xyz,ids[order],starts,normal[order])


def bond(inside):
    # Model the opaque enamel body at the buried contact. The two
    # compatible glasses meet directly. There is no polished air-facing
    # coat within this bond. Match the return from either coincident face.
    g=Finish('SG · buried ivory '+('blue side' if inside else 'white side'))
    powder=g.noise(.263,2.5)
    cloud=g.noise(.72,2.3)
    tone=g.mix(g.linear(g.add(powder,g.mul(cloud,.58)),1.54,-.74,True),
               (.732,.527,.29,1),(.948,.835,.647,1))
    body=g.node('BsdfDiffuse')
    g.wire(body.inputs['Color'],tone)
    g.wire(g.out.inputs['Surface'],body.outputs[0])
    g.tree.nodes.remove(g.bs)
    if inside:
        study._absorb(g,study.TRIALS[study.SELECTED])
    return g.material


def bind(objects,opaque):
    glass=objects['equator.face'].data
    assert len(glass.materials)==1 and len(glass.loop_triangles)==1029260
    hit=contact(*data(glass))
    assert np.count_nonzero(hit)==65232+24284
    if opaque:
        glass.materials.append(bond(True))
        glass.polygons.foreach_set('material_index',hit.astype('i'))
        glass.update()
        white=bond(False)
    count=0
    for index in range(0,360,10):
        mesh=objects['equator.number'+str(index)].data
        xyz,indices,starts,size=data(mesh)
        mask=contact(xyz,indices,starts,size)
        assert np.all(mask[size==4]) and len(mesh.materials)==1
        aligned(mesh,xyz,indices,starts,size)
        if opaque:
            mesh.materials.append(white)
            mesh.polygons.foreach_set('material_index',mask.astype('i'))
            mesh.update()
        count+=np.count_nonzero(mask)
    assert count==np.count_nonzero(hit)
    print('Bound',count,'paired polygons. Opaque contact',opaque,flush=True)
