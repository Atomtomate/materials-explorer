"""Cap the actual solids in a disposable transverse section through 40."""
from math import radians
import bmesh
from mathutils import Matrix
from scenes.studies.star_glass.study import ZERO,AXIS,CENTER,START

from .geometry import Z
KEYS=('equator.face','equator.number40','equator.silver')


def clip(bm,point,normal,slot,count):
    tools=bm.verts[:]+bm.edges[:]+bm.faces[:]
    split=bmesh.ops.bisect_plane(bm,geom=tools,dist=.000003,plane_co=point,
                                 plane_no=normal,clear_outer=True)
    del tools
    edges=[e for e in split['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
    assert edges
    caps=bmesh.ops.holes_fill(bm,edges=edges)['faces']
    assert len(caps)==count,(len(caps),count)
    for face in caps:
        face.material_index=slot
        face.smooth=False
        face.normal_update()
        assert face.normal.dot(normal)>.999,(face.normal,normal)
    pieces=bmesh.ops.triangulate(bm,faces=caps)['faces']
    assert not any(e.is_boundary for e in bm.edges)
    return len(edges),len(pieces)


def section(obj):
    # Both cuts around 40 miss the graduations and lozenges. This leaves an
    # actual arc with two end faces instead of an annulus capped by two disks.
    for key,o in obj.items():
        if key.startswith('equator.') and key not in KEYS:
            o.hide_render=True
    for key in KEYS:
        mesh=obj[key].data
        bm=bmesh.new()
        bm.from_mesh(mesh)
        ismetal=key=='equator.silver'
        glyph=key=='equator.number40'
        slot=int(ismetal)
        if not glyph:
            for index in (1,-1):
                radial=Matrix.Rotation(radians(START+40+4.45*index),3,AXIS)@ZERO
                side=AXIS.cross(radial)*index
                print('Side',key,index,clip(bm,CENTER,side,slot,2 if index==1 else 1),flush=True)
        # A 1 micron step at the silver cut avoids two coplanar caps over
        # the 3 micron numerical overlap behind the active glass boundary.
        plane=Z-(.001 if ismetal else 0.)
        print('Section',key,clip(bm,CENTER+plane*AXIS,-AXIS,slot,4 if glyph else 1),flush=True)
        bm.normal_update()
        assert all(e.is_manifold and e.is_contiguous for e in bm.edges)
        bm.to_mesh(mesh)
        bm.free()
        mesh.update()
        print('Cut',key,len(mesh.vertices),len(mesh.loop_triangles),flush=True)
