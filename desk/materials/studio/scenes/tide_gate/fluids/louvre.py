"""Experimental light shields set into the paired oil recesses."""
from math import asin,cos,degrees,hypot,pi,radians,sin,sqrt
import bpy
from . import module as m, vessel

RADII=(32.4,34.9)
INNER=4.
OUTER=4.24
BORE=4.17
ASPECT=2.
SLOPE=.25
PITCH=.75
GAUGE=.125
COUNT=10


def drill():
    """Cut the two real bores through the mould, keeping its depth attribute."""
    obj=bpy.data.objects[m.PREFIX+'Oil crown']
    old=obj.data
    _,u0,v0,R,_,lo,hi,*_=m.COLUMNS[0]
    A,H=vessel.stations()
    nz=len(H)
    j=H.index(1/3)
    centres=[A.index(x) for x in (-18.,18.)]
    verts,faces,slots=[],[],[]
    index={}
    def pair(points):
        key=len(verts)
        verts.extend(points)
        return key
    def face(ids,slot):
        faces.append(ids)
        slots.append(slot)
    # Keep every position outside the two rectangles surrounding the bores.
    for i in range(len(A)):
        for t in range(nz):
            if abs(t-j)<8 and any(abs(i-c)<8 for c in centres):
                continue
            k=2*(i*nz+t)
            dst=pair([tuple(old.vertices[k+s].co) for s in (0,1)])
            index[k],index[k+1]=dst,dst+1
    for p in old.polygons:
        if all(v in index for v in p.vertices):
            face(tuple(index[v] for v in p.vertices),p.material_index)
    radius=R+vessel.BACK
    for c in centres:
        boundary=[(c+i,j-8) for i in range(-8,8)]
        boundary+=[(c+8,j+i) for i in range(-8,8)]
        boundary+=[(c+i,j+8) for i in range(8,-8,-1)]
        boundary+=[(c-8,j+i) for i in range(8,-8,-1)]
        ring=[]
        for i,k in boundary:
            dx=radius*sin(radians(A[i]-A[c]))
            dz=(H[k]-1/3)*(hi-lo)
            scale=BORE/hypot(dx,dz/ASPECT)
            x,z=dx*scale,dz*scale
            # Intersect the oval punch with both formed surfaces.
            r=radius
            for _ in range(5):
                alpha=A[c]+degrees(asin(x/r))
                r=radius-vessel.section(alpha,1/3+z/(hi-lo),vessel.SHIFT)
            def point(depth):
                a=radians(A[c])+asin(x/depth)
                return ((u0+depth*sin(a))*.001,(v0+depth*cos(a))*.001,
                        (lo+(hi-lo)/3+z)*.001)
            ring.append((index[2*(i*nz+k)],pair((point(r),point(radius)))))
        for (outer,inner),(adjacent,inside) in zip(ring,ring[1:]+ring[:1]):
            face((outer,adjacent,inside,inner),0)
            face((inner+1,inside+1,adjacent+1,outer+1),1)
            face((inner,inside,inside+1,inner+1),1)
    mesh=bpy.data.meshes.new(m.PREFIX+'Bored crown')
    mesh.from_pydata(verts,[],faces)
    mesh.materials.append(old.materials[0])
    mesh.materials.append(old.materials[1])
    mesh.polygons.foreach_set('use_smooth',[True]*len(faces))
    mesh.polygons.foreach_set('material_index',slots)
    mesh.set_sharp_from_angle(angle=.65)
    depths=[]
    for i in range(0,len(mesh.vertices),2):
        d=(mesh.vertices[i].co-mesh.vertices[i+1].co).length*1000
        depths.extend((d,d))
    depth=mesh.attributes.new('pressedThickness_mm','FLOAT','POINT')
    depth.data.foreach_set('value',depths)
    obj.data=mesh
    if not old.users:
        bpy.data.meshes.remove(old)
    return mesh


def baffle(parts,side,glass):
    """A pair of oval ferrules with parallel opal blades."""
    _,x,v,R,_,lo,hi,*_=m.COLUMNS[0]
    theta=radians(side*18.)
    def xyz(u,y,z):
        return (x+u*cos(theta)+y*sin(theta),v-u*sin(theta)+y*cos(theta),lo+(hi-lo)/3+z)
    ivory=bpy.data.materials[m.PREFIX+'Porcelain heel']
    verts,faces=[],[]
    n=64
    for i in range(n):
        t=2*pi*i/n
        for r in (INNER,OUTER):
            for y in RADII:
                verts.append(xyz(r*cos(t),y,ASPECT*r*sin(t)))
        a,b=4*i,4*((i+1)%n)
        faces.extend(((a,b,b+1,a+1),(a+2,a+3,b+3,b+2),
                      (a,a+2,b+2,b),(a+1,b+1,b+3,a+3)))
    obj=parts.mesh("Oil ferrule insert",verts,faces,ivory,True)
    obj.data.set_sharp_from_angle(angle=.65)
    verts,faces,slots=[],[],[]
    n=12
    for k in range(-COUNT,COUNT+1):
        a=len(verts)
        for i in range(n+1):
            y=RADII[0]+(RADII[1]-RADII[0])*i/n
            h=k*PITCH+SLOPE*(y-sum(RADII)/2)
            for sign,xside in [(-1,-1),(-1,1),(1,1),(1,-1)]:
                z=h+sign*GAUGE/2
                u=xside*sqrt((INNER+.045)**2-(z/ASPECT)**2)
                verts.append(xyz(u,y,z))
            if i:
                b=a+4*(i-1)
                for j,slot in enumerate((1,2,0,2)):
                    p,q=b+j,b+(j+1)%4
                    faces.append((p,p+4,q+4,q))
                    slots.append(slot)
        end=a+4*n
        faces.extend(((a,a+1,a+2,a+3),(end+3,end+2,end+1,end)))
        slots.extend((2,2))
    obj=parts.mesh("Oil slats",verts,faces,glass.materials[0])
    mesh=obj.data
    mesh.materials.append(glass.materials[1])
    mesh.materials.append(ivory)
    mesh.polygons.foreach_set('material_index',slots)
    depth=mesh.attributes.new('pressedThickness_mm','FLOAT','POINT')
    depth.data.foreach_set('value',[GAUGE/sqrt(1+SLOPE**2)]*len(verts))


def insert(scene,mark):
    glass=drill()
    parts=m._Parts(scene,"Louvred pilot")
    for side in (-1,1):
        baffle(parts,side,glass)
    mark['crownFaces']['Oil']=len(glass.polygons)
    mark['louvres']=dict(depthRange_mm=RADII,clear_mm=[2*INNER,2*ASPECT*INNER],bore_mm=[2*BORE,2*ASPECT*BORE],
                         pitch_mm=PITCH,slope=SLOPE,gauge_mm=GAUGE,blades=2*COUNT+1)
    return mark


def fit(scene):
    return insert(scene,vessel.fit(scene))


def build(scene,state="field"):
    rec=vessel.build(scene,state)
    other=len(scene.objects)-rec['objects']
    insert(scene,rec['fitting'])
    rec['objects']=len(scene.objects)-other
    return rec
