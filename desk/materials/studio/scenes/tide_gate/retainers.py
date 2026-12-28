"""An internal bonded seat for each signal pole. No opening in the wet shell."""
import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from .joinery import Z
from .frame import cast,C


def pad(shell,part,sign,radius,inside):
    """Use the actual eight surface triangles under the four-sided seat.

    Reserve 40 microns of bond thickness along the polar axis. Taking each
    coordinate directly from the crown also handles the nonplanar quads.
    """
    mesh=shell.data
    selected={v.index:v.co.copy() for v in mesh.vertices if
              abs(v.co.x)<.019 and abs(v.co.y)<.019 and abs(sign*v.co.z-radius)<.001}
    assert len(selected)==9,('Unexpected glass patch',len(selected))
    idx={k:j for j,k in enumerate(selected)}
    corners=[tuple(idx[k] for k in reversed(poly.vertices))
             for poly in mesh.loop_triangles if all(k in selected for k in poly.vertices)]
    assert len(corners)==8
    sides=[(t[i],t[(i+1)%3]) for t in corners for i in range(3)]
    edge=[(i,j) for i,j in sides if (j,i) not in sides]
    assert len(edge)==8
    gap=.00004*(-1 if inside else 1)
    back=.3795 if inside else .39996
    verts=[C+p+Z*(sign*gap) for p in selected.values()]
    verts.extend(C+Vector((p.x,p.y,sign*back)) for p in selected.values())
    faces=corners+[(k+9,j+9,i+9) for i,j,k in corners]+[(j,i,i+9,j+9) for i,j in edge]
    assert len(verts)==18 and len(faces)==24
    part.mesh('seal',verts,faces)
    return dict(pole=sign,wall='inside' if inside else 'outside',bondMicrons=40,
                seatMM=round(1000*back,3),triangles=len(corners))


def build(s,m):
    shell=s.objects['Glass · Hollow crown']
    poles=s.objects['Signal · Polar wires']
    shell.data.calc_loop_triangles()
    tip=max(abs(v.co.z) for v in poles.data.vertices)
    assert abs(tip-.373)<.00001
    h=cast(s.objects['T0 · Polar mounts'].users_collection[0],m,'Rose sockets')
    seats=[]
    for sign in (-1,1):
        up=sign*Z
        seats.extend([pad(shell,h,sign,.382,True),pad(shell,h,sign,.398,False)])
        # A blind bore captures the polar wire inside the shell. Its bottom
        # sits 50 µm beyond the pointed end. The annular throat is 1.73 mm.
        h.lathe('brass',C,[(.366,.0031),(.3663,.0041),(.368,.0048),(.370,.0048),
                           (.372,.0043),(.37315,.006),(.3745,.0105),(.375,.0116),
                           (.376,.012),(.3785,.0144),(.37943,.0144),
                           (.37943,.00173),(.366,.00173)],28,up,cap=False,seam=True)
        h.pin('iron',C+.37305*up,C+.37945*up,.001729,24)
        h.band('gold',C+.3694*up,.00476,.00071,up,30,6)
        h.band('gold',C+.3757*up,.0119,.00087,up,36,7)
        h.band('blue',C+.377*up,.0131,.001,up,40,8)
    obj=h.finish()
    return dict(object=obj.name,wireTipMM=round(1000*tip,4),socketDepthMM=7.05,
                faceThicknessMM=16.,openings=0,seats=seats)


def inspect(s):
    """Check transformed geometry without changing the saved mesh."""
    bpy.context.view_layer.update()
    names=['T0 · Rose sockets','Glass · Hollow crown','Signal · Polar wires','T0 · Polar mounts']
    trees=[]
    for name in names:
        b=bmesh.new()
        obj=s.objects[name]
        b.from_mesh(obj.data)
        b.transform(obj.matrix_world)
        b.normal_update()
        if name==names[0]:
            invalid=sum(not e.is_manifold or not e.is_contiguous for e in b.edges)
            assert not invalid,('Non-manifold socket',invalid)
        trees.append(BVHTree.FromBMesh(b))
        b.free()
    overlaps={name:len(trees[0].overlap(t)) for name,t in zip(names[1:],trees[1:])}
    assert not any(overlaps.values()),overlaps
    centre=Vector((-.98,-.25,2.025))
    results=[]
    for sign in [-1,1]:
        d=sign*Z
        loops=[]
        for tree,start in ((trees[0],.35),(trees[1],.35),(trees[1],.43),(trees[0],.43),(trees[3],.399)):
            hit=tree.ray_cast(centre+d*start,d if start<=.399 else -d)
            assert hit[0] is not None
            loops.append(round((hit[0]-centre).dot(d)*1000,3))
        assert all(abs(q-z)<.003 for q,z in zip(loops,[373.05,382.,398.,399.96,400.])),loops
        # A ray from the middle of the bore looks up to the inner seal.
        pin=trees[0].ray_cast(centre+d*.37947,d)
        assert abs((pin[0]-centre).dot(d)-.3795)<.000004
        results.append(loops)
    return dict(intersections=overlaps,centralAxisMM=results)
