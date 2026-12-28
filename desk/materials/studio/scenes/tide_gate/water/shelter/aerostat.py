"""An optional opaque survey dirigible off the upper-right edge of the dock view.

Install only with token = aerostat.apply(scene). Remove with aerostat.restore(token).
No imports of the host scene, rendering, changes to visibility, or lighting overrides.
"""
import math
import bpy
from mathutils import Vector

PREFIX="Water · Outer roadstead · "
CENTRE=(62.127,150.,61.84620500749488)
RADII=(24.,5.64,6.)
# name, linear reflectance, roughness, metallic
PALETTE=(
    ("Cobalt silk",(.009,.058,.235),.58,0.),
    ("Royal silk",(.013,.083,.324),.56,0.),
    ("Indigo keel",(.008,.028,.093),.65,0.),
    ("Blue black stays",(.015,.025,.048),.49,.34),
    ("Champagne metal",(.614,.344,.092),.31,.79),
    ("Antique brass",(.345,.144,.034),.38,.68),
    ("Vellum",(.74,.656,.435),.53,0.),
    ("Enamel",(.029,.157,.248),.22,.47),
    ("High silk",(.097,.257,.548),.59,0.),
)
SILK,ROYAL,KEEL,STAY,GOLD,BRASS,IVORY,ENAMEL,HIGH=range(len(PALETTE))
C=math.cos
S=math.sin
T=math.tau


def _finish(label,rgb,rough,metal):
    mat=bpy.data.materials.new(PREFIX+label)
    mat.use_nodes=True
    p=next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    p.inputs['Base Color'].default_value=(*rgb,1.)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    p.inputs['Emission Strength'].default_value=0.
    p.inputs['Transmission Weight'].default_value=0.
    mat.diffuse_color=(*rgb,1.)
    return mat


class _Batch:
    def __init__(self):
        self.v=[]
        self.f=[]
        self.index=[]
        self.smooth=[]

    def ring(self,points):
        start=len(self.v)
        self.v.extend([tuple(p) for p in points])
        return tuple(range(start,len(self.v)))

    def poly(self,indices,mat,smooth=False):
        self.f.append(tuple(indices))
        self.index.append(mat)
        self.smooth.append(smooth)

    def join(self,a,b,material,smooth=False):
        assert len(a)==len(b)
        for i in range(len(a)):
            j=(i+1)%len(a)
            m=material(i) if callable(material) else material
            self.poly((a[i],a[j],b[j],b[i]),m,smooth)

    def tube(self,start,end,r,mat,sides=8,r2=None):
        x,y=Vector(start),Vector(end)
        axis=(y-x).normalized()
        u=axis.orthogonal().normalized()
        v=axis.cross(u)
        def ring(p,size):
            return self.ring(p+size*(u*C(T*k/sides)+v*S(T*k/sides)) for k in range(sides))
        a,b=ring(x,r),ring(y,r if r2 is None else r2)
        self.join(a,b,mat,True)
        self.poly(a[::-1],mat)
        self.poly(b,mat)

    def prism(self,outline,shift,mat,side=None):
        pts=[Vector(p) for p in outline]
        axis=Vector(shift)
        if (pts[1]-pts[0]).cross(pts[2]-pts[1]).dot(axis)<0:
            pts.reverse()
        a=self.ring(pts)
        b=self.ring(x+axis for x in pts)
        self.join(a,b,mat if side is None else side)
        self.poly(a[::-1],mat)
        self.poly(b,mat)

    def finish(self,col,mats,name):
        mesh=bpy.data.meshes.new(PREFIX+name)
        mesh.from_pydata(self.v,[],self.f)
        for mat in mats:
            mesh.materials.append(mat)
        mesh.polygons.foreach_set('material_index',self.index)
        mesh.polygons.foreach_set('use_smooth',self.smooth)
        mesh.update()
        obj=bpy.data.objects.new(mesh.name,mesh)
        col.objects.link(obj)
        obj.location=CENTRE
        return obj


def _station(x,angle,stand=0.):
    a,b,c=RADII
    scale=math.sqrt(max(0.,1.-(x/a)**2))
    return (x,(b*scale+stand)*C(angle),(c*scale+stand)*S(angle))


def _envelope(batch):
    # The lifted central belt is lap-seamed. One closed gas cell, 48 m long.
    count=64
    stations=sorted(set([RADII[0]*S(T*(i/60-.5)*.5) for i in range(1,60)]+
                     [-23.74,-22.96,-21.55,-15.58,-7.76,0.,7.76,15.58,21.55,22.96,23.74]))
    stations=[x for i,x in enumerate(stations) if i==0 or x-stations[i-1]>.005]
    tip=batch.ring([(-24,0,0)])[0]
    prev=None
    for x in stations:
        ring=batch.ring(_station(x,T*i/count) for i in range(count))
        if prev is None:
            for i in range(count):
                batch.poly((tip,ring[(i+1)%count],ring[i]),GOLD,True)
        else:
            def slot(i):
                s=S(T*(i+.5)/count)
                if abs(x)>23.7:
                    return BRASS
                if s<-.39:
                    return KEEL
                if -.10<s<0.:
                    return GOLD
                if 0.<s<.10:
                    return IVORY
                if s>.90:
                    return HIGH
                return SILK if i%4 in (0,1) else ROYAL
            batch.join(prev,ring,slot,True)
        prev=ring
    end=batch.ring([(24,0,0)])[0]
    for i in range(count):
        batch.poly((prev[i],prev[(i+1)%count],end),GOLD,True)
    # Hooped bands over the envelope follow its curvature, with rolled edges.
    for x in (-23.45,-21.52,-15.58,-7.76,0.,7.76,15.58,21.52,23.45):
        width=.22 if abs(x)>20 else .136
        prev=None
        for offset,lift in ((-width,-.04),(-width,.021),(-.72*width,.04),
                           (.72*width,.04),(width,.021),(width,-.04)):
            ring=batch.ring(_station(x+offset,T*i/count,lift) for i in range(count))
            if prev is None:
                first=ring
            else:
                batch.join(prev,ring,BRASS if offset==width else GOLD,True)
            prev=ring
        batch.join(prev,first,BRASS,True)
    # Radial brass tide stars on both sides. Their centres follow the envelope.
    for centre in (-11.6,11.6):
        for angle in (.265,math.pi-.265):
            mid=batch.ring([_station(centre,angle,.053)])[0]
            outline=[]
            for i in range(16):
                r=.99 if i%4==0 else .58 if i%2==0 else .21
                dx=r*C(i*T/16)
                da=r*S(i*T/16)/5.25
                outline.append(_station(centre+dx,angle+da,.048))
            a=batch.ring(outline)
            for i in range(16):
                batch.poly((mid,a[(i+1)%16],a[i]),GOLD if i%2==0 else IVORY)


def _trim(batch):
    # An eight-window suspended surveying car with a shallow brass prow.
    def ring(z,x,y):
        return batch.ring([(x*C(T*i/16),y*S(T*i/16),z) for i in range(16)])
    base=ring(-8.04,4.35,.76)
    batch.poly(base[::-1],BRASS)
    for z,x,y,key in ((-7.85,5.64,1.,BRASS),(-7.73,5.91,1.10,GOLD),(-7.26,6.58,1.22,KEEL),
                      (-7.16,6.64,1.23,GOLD),(-6.48,6.56,1.21,ENAMEL),
                      (-6.36,6.72,1.32,GOLD),(-6.15,6.22,1.14,STAY)):
        end=ring(z,x,y)
        batch.join(base,end,key)
        base=end
    batch.poly(base,STAY)
    for i in range(16):
        t=T*i/16
        batch.tube((6.64*C(t),1.23*S(t),-7.17),(6.56*C(t),1.21*S(t),-6.46),.065,BRASS)
    for side in (-1,1):
        for x in (-5.85,-2.16,2.16,5.85):
            batch.tube((x,side*.64,-6.29),(x*1.35,side*2.7,-4.47),.069,BRASS)
        # Service nacelle and three static wooden blades, no light source.
        y=side*3.86
        batch.tube((1.5,side*1.,-6.71),(3.4,y,-4.71),.136,STAY)
        batch.tube((2.72,y,-4.88),(5.07,y,-4.88),.48,BRASS,16,.33)
        batch.tube((5.,y,-4.88),(5.57,y,-4.88),.32,GOLD,12,.045)
        for j in range(3):
            ang=j*T/3+.36
            def blade(r,w):
                return (5.24,y+r*C(ang)-w*S(ang),-4.88+r*S(ang)+w*C(ang))
            batch.prism([blade(.08,-.09),blade(1.33,-.126),blade(1.48,.06),
                         blade(.93,.18),blade(.08,.091)],(.086,0,0),STAY,GOLD)
    # Stabiliser plates remain within the reserved hull clearance.
    for side in (-1,1):
        outline=[(15.85,-.094,side*2.12),(21.64,-.094,side*6.79),
                 (24.55,-.094,side*6.79),(23.72,-.094,side*.64)]
        batch.prism(outline,(0,.188,0),SILK,GOLD)
        outline=[(15.8,side*2.,-.10),(21.3,side*6.02,-.10),
                 (24.33,side*6.02,-.10),(23.76,side*.59,-.10)]
        batch.prism(outline,(0,0,.2),ROYAL,GOLD)
        batch.tube((17.,side*2.,.09),(21.4,side*5.98,.09),.068,GOLD)
        batch.tube((16.2,0.,side*2.37),(21.65,0.,side*6.78),.094,GOLD)
    batch.tube((-24.52,0,0),(-23.54,0,0),.052,GOLD,12,.84)
    batch.tube((23.72,0,0),(24.65,0,0),.58,GOLD,12,.058)


def apply(scene):
    """Call once. The returned collection is the complete, reversible prop."""
    assert not bpy.data.collections.get(PREFIX+"Survey airship")
    col=bpy.data.collections.new(PREFIX+"Survey airship")
    scene.collection.children.link(col)
    mats=[_finish(*p) for p in PALETTE]
    for name,builder in (("Hooped envelope",_envelope),("Gondola and planes",_trim)):
        batch=_Batch()
        builder(batch)
        batch.finish(col,mats,name)
    return col


def restore(token):
    mats=set()
    for obj in list(token.objects):
        mesh=obj.data
        mats.update(mesh.materials)
        bpy.data.objects.remove(obj,do_unlink=True)
        if not mesh.users:
            bpy.data.meshes.remove(mesh)
    for mat in mats:
        if not mat.users:
            bpy.data.materials.remove(mat)
    bpy.data.collections.remove(token)
