"""Geometry and camera checks for the one locked-off view, independent of pixels."""
from hashlib import sha256
import bpy
import numpy as np
from bpy_extras.object_utils import world_to_camera_view

from library.components.host_qa import bvh
from library.components.test_gauge import coordinates, transformed
from .workshop import project
from .reading import BOOK, TEA, BULB
from .instrument import CENTER


def measure(scene):
    graph=bpy.context.evaluated_depsgraph_get()
    digest=sha256()
    vertices=pieces=0
    contacts={}
    feet={}
    seat=bvh(scene.objects['Walnut writing surface'].evaluated_get(graph))
    supports={'Spun foot','Left board','Right board','Lamp foot','Saucer foot','Magnifying glass'}
    for part in sorted(scene.objects,key=lambda o:o.name):
        if part.type not in ('MESH','CURVE') or part.name=='Outer sky':
            continue
        obj=part.evaluated_get(graph)
        assert not obj.hide_render
        geometry=obj.to_mesh()
        try:
            xyz=coordinates(geometry)
            assert np.isfinite(xyz).all() and len(xyz),part.name
            digest.update(part.name.encode())
            digest.update(np.asarray(obj.matrix_world,dtype='<f4').tobytes())
            digest.update(xyz.astype('<f4',copy=False).tobytes())
            for elements,key in ((geometry.loops,'vertex_index'),(geometry.polygons,'loop_start'),
                                 (geometry.polygons,'material_index')):
                indices=np.empty(len(elements),dtype='<i4')
                elements.foreach_get(key,indices)
                digest.update(indices.tobytes())
            digest.update('|'.join(s.material.name for s in obj.material_slots if s.material).encode())
            vertices+=len(xyz)
            pieces+=1
            if part.name in supports:
                pts=transformed(xyz,obj.matrix_world)
                if part.name in ('Lamp foot','Saucer foot'):
                    plan=pts[:,[0,2]]
                    center=(plan.max(axis=0)+plan.min(axis=0))*.5
                    feet[part.name]=center,np.linalg.norm(plan-center,axis=1).max()
                low=pts[:,1].min()
                base=pts[pts[:,1]<=low+.001]
                gaps=[]
                for x,y,z in base:
                    hit=seat.ray_cast((x,4,z),(0,-1,0))[0]
                    assert hit is not None,part.name
                    gaps.append(abs(y-hit.y))
                assert max(gaps)<.005,(part.name,max(gaps))
                contacts[part.name]={'points':len(base),'maxAbsGapMm':round(float(max(gaps)),7)}
        finally:
            obj.to_mesh_clear()
    assert supports==set(contacts)
    a,ra=feet['Lamp foot']
    b,rb=feet['Saucer foot']
    clearance=float(np.linalg.norm(a-b)-ra-rb)
    assert clearance>0,'Lamp and saucer feet overlap'
    camera=scene.camera
    framed={}
    for name,p in [('glass',CENTER),('cup',TEA),('atlas',BOOK),('bulb',BULB)]:
        proj=world_to_camera_view(scene,camera,p)
        xy=(proj.x,1-proj.y)
        assert max(abs(coord-master) for coord,master in zip(xy,project(p)))<1e-5
        assert min(xy)>0 and max(xy)<1 and proj.z>0
        framed[name]=[round(v,6) for v in xy]
    return {
        'pieces':pieces,'vertices':vertices,'geometrySHA256':digest.hexdigest(),
        'contacts':dict(sorted(contacts.items())),'lampSaucerClearanceMm':round(clearance,4),'framing':framed,
        'eyeMm':list(camera.location),'lensMm':round(camera.data.lens,6),
        'shiftY':round(camera.data.shift_y,7),'exposureEV':scene.view_settings.exposure,
        'transform':scene.view_settings.view_transform,'look':scene.view_settings.look,
        'seed':scene.cycles.seed
    }
