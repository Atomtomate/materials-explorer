"""An isolated geometric repair of the rolled glass. The neutral crowns stay put."""
import bpy
from . import module as m, polished


def straighten():
    """Confine smoothing of the outer roll and upper bevel to the turning."""
    for label,x,v,R,bore,lo,hi,*_ in m.COLUMNS:
        body=bpy.data.objects[m.PREFIX+label+' rolled sight']
        old=body.data
        # The existing 80-sided turning is open at both ends. Subdivide only
        # its long cylindrical face, copying every old point at full precision.
        n=80
        xyz=[tuple(p.co) for p in old.vertices]
        assert len(xyz)==15*n and len(old.polygons)==14*n
        first=9*n
        assert abs(1000*xyz[first-n][2]-lo-7.8)<.001
        assert abs(1000*xyz[first][2]-hi+4)<.001
        assert all(p[:2]==q[:2] for p,q in zip(xyz[first-n:first],xyz[first:first+n]))
        support=[(a,b,h*.001) for h in (lo+9.,hi-5.2) for a,b,_ in xyz[first-n:first]]
        pts=xyz[:first]+support+xyz[first:]
        faces=[]
        for start in range(0,len(pts)-n,n):
            for i in range(n):
                j,k=start+i,start+(i+1)%n
                faces.append((j,k,k+n,j+n))
        mesh=bpy.data.meshes.new(body.name+' support')
        mesh.from_pydata(pts,[],faces)
        mesh.materials.append(old.materials[0])
        mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
        mesh.set_sharp_from_angle(angle=.64)
        body.data=mesh
        if not old.users:
            bpy.data.meshes.remove(old)
        mesh.name=body.name
    return dict(supportRings=2,fromSeats_mm=[9.,5.2],roll_mm=1.32)


def fit(scene):
    mark=polished.fit(scene)
    mark['barrel']=straighten()
    return mark


def build(scene,state='field'):
    from . import candidate
    rec=candidate.build(scene,state)
    other=len(scene.objects)-rec['objects']
    rec['fitting']=fit(scene)
    rec['objects']=len(scene.objects)-other
    return rec
