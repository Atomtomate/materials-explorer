"""Remove a real sector for the plate illustrating the bond. No display overrides."""
from math import radians
import bmesh
from mathutils import Matrix
from scenes.studies.star_glass.study import AXIS,ZERO,CENTER,START
from .silver import expose


def show(root):
    # Cut exactly between two incised divisions. The cut also crosses the
    # rear of the hoop between two divisions and misses all applied lozenges.
    normal=Matrix.Rotation(radians(START+42.55),3,AXIS) @ ZERO
    plane=AXIS.cross(normal)
    for obj in root.children_recursive:
        if obj.get('partId')!='equator':
            continue
        key=obj['pieceId']
        if key=='equator.silver':
            expose(obj.data.materials[0],plane)
        if key.startswith(('equator.number','equator.diamond')):
            start=key.startswith('equator.number')
            angle=float(key.split('number' if start else 'diamond')[1])+(0 if start else 5)
            if (angle-42.55)%360 <180:
                obj.hide_render=True
        if key not in ('equator.face','equator.ticks','equator.line'):
            continue
        mesh=obj.data
        bm=bmesh.new()
        bm.from_mesh(mesh)
        split=bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],
                     dist=.00001,plane_co=CENTER,plane_no=plane,clear_outer=True)
        boundary=[e for e in split['geom_cut'] if isinstance(e,bmesh.types.BMEdge) and e.is_boundary]
        if boundary:
            caps=bmesh.ops.holes_fill(bm,edges=boundary)['faces']
            assert len(caps)==2,key
            for face in caps:
                face.material_index=0
                face.smooth=False
            bm.normal_update()
            for face in caps:
                assert face.normal.dot(plane)>.999,(key,face.normal)
            bmesh.ops.triangulate(bm,faces=caps)
        assert not any(e.is_boundary for e in bm.edges)
        print('Section',key,len(boundary),'boundary edges,',len(bm.faces),'sealed faces',flush=True)
        bm.to_mesh(mesh)
        mesh.update()
        bm.free()

