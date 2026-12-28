"""One reversible Buoys inspection lamp bolted to the submerged fourth landing.

Call build(scene) after the registered stair. build(scene, 'control') mounts the
identical unpowered fixture. restore(scene) only removes this optional module.
"""
from math import sin,cos,tan,radians,tau
import bpy
from mathutils import Vector

PREFIX='Water · Inspection · '
GROUP=PREFIX+'Lower landing'
LIGHT=PREFIX+'Milk glass'
CIRCUIT='Buoys'
ORIGIN=(.49,4.86,-.100)
AXIS=(79.,-34.,41.,1.3,-26.)
LENS=(.047,.012)
LENGTH=.130
COLOUR=(.84,.93,1.)
BUDGET=68.
SEAT=(.964,5.520,-1.082)
Z=Vector((0.,0.,1.))
X=Vector((1.,0.,0.))
Y=Vector((0.,1.,0.))
O=Vector(ORIGIN)
A=radians(AXIS[0])
U=Vector((cos(A),-sin(A),0.))
F=Vector((sin(A),cos(A),0.))

# Linear base colour, roughness, metallic and relative IOR in the water.
FINISHES=(
    ('Baked cobalt',(.008,.045,.159),.31,0.,1.16),
    ('Turned brass',(.526,.287,.080),.31,.84,1.15),
    ('Chamfer gold',(.818,.505,.152),.245,.91,1.15),
    ('Blackened copper',(.047,.024,.016),.48,.76,1.15),
    ('Glare baffle',(.0028,.004,.006),.78,0.,1.06),
    ('Oxide',(.023,.126,.118),.63,.18,1.19),
    ('Blue steel',(.032,.067,.104),.42,.74,1.15),
    ('Milk glass',(.56,.76,.89),.37,0.,1.13))
BLUE,BRASS,GOLD,COPPER,LINER,PATINA,STEEL,OPAL=range(len(FINISHES))


def point(x,y,z):
    return O+U*x+F*y+Z*z


def materials():
    out=[]
    for name,rgb,rough,metal,ior in FINISHES:
        mat=bpy.data.materials.new(PREFIX+name)
        mat.use_nodes=True
        mat.diffuse_color=(*rgb,1.)
        p=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
        for k,v in [('Base Color',(*rgb,1.)),('Roughness',rough),('Metallic',metal),
                    ('IOR',ior),('Emission Strength',0.)]:
            p.inputs[k].default_value=v
        if name=='Milk glass':
            p.inputs['Emission Color'].default_value=(*COLOUR,1.)
        out.append(mat)
    return out


class Body:
    def __init__(self):
        self.v=[]
        self.f=[]
        self.ids=[]
        self.smooth=[]

    def ring(self,pts):
        start=len(self.v)
        self.v.extend([tuple(p) for p in pts])
        return list(range(start,len(self.v)))

    def poly(self,f,slot,smooth=False):
        self.f.append(tuple(f))
        self.ids.append(slot)
        self.smooth.append(smooth)

    def skin(self,a,b,slot,smooth=False):
        assert len(a)==len(b)
        for i in range(len(a)):
            j=(i+1)%len(a)
            self.poly((a[i],a[j],b[j],b[i]),slot,smooth)

    def lathe(self,o,axis,profile,slot,n=24):
        axis=axis.normalized()
        v=Z if abs(axis.z)<.91 else X
        u=axis.cross(v).normalized()
        v=axis.cross(u)
        ring=None
        for d,r in profile:
            pts=[o+axis*d+r*(u*cos(tau*i/n)+v*sin(tau*i/n)) for i in range(n)]
            add=self.ring(pts)
            if ring is None:
                self.poly(add[::-1],slot)
            else:
                self.skin(ring,add,slot,n>10)
            ring=add
        self.poly(ring,slot)

    def shaft(self,p,q,r,slot,n=16,r1=None):
        d=q-p
        self.lathe(p,d,((0.,r),(d.length,r if r1 is None else r1)),slot,n)

    def bulk(self,centre,axes,slot):
        x,y,z=axes
        a=self.ring([centre+dx*x+dy*y-z for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))])
        b=self.ring([centre+dx*x+dy*y+z for dx,dy in ((-1,-1),(1,-1),(1,1),(-1,1))])
        self.poly(a[::-1],slot)
        self.skin(a,b,slot)
        self.poly(b,slot)

    def finish(self,col,title,palette):
        name=PREFIX+title
        m=bpy.data.meshes.new(name)
        m.from_pydata(self.v,[],self.f)
        assert not m.validate()
        keys=sorted(set(self.ids))
        for i in keys:
            m.materials.append(palette[i])
        m.polygons.foreach_set('material_index',[keys.index(i) for i in self.ids])
        m.polygons.foreach_set('use_smooth',self.smooth)
        m.update()
        obj=bpy.data.objects.new(name,m)
        col.objects.link(obj)
        obj['tideCircuit']=CIRCUIT
        obj.lightgroup=CIRCUIT
        return obj


def clamp(body):
    """Unpierced mounting face on the west cheek, four external hex heads."""
    seat=Vector(SEAT)
    body.bulk(seat-.006*X,(.006*X,.104*Y,.079*Z),PATINA)
    body.bulk(seat-.015*X,(.003*X,.098*Y,.073*Z),BRASS)
    for y in (-.078,.078):
        for z in (-.053,.053):
            p=seat+y*Y+z*Z
            body.shaft(p-.028*X,p-.018*X,.010,COPPER,6)
            body.shaft(p-.030*X,p-.028*X,.006,GOLD,8)
    base=point(0.,-.051,-.982)
    elbow=seat-.125*X
    body.shaft(seat-.017*X,elbow,.029,STEEL)
    body.shaft(seat-.019*X,seat-.044*X,.038,BRASS)
    body.shaft(elbow,base,.024,BLUE)
    body.shaft(elbow,base+.30*Z,.014,COPPER)
    for p in (elbow,base):
        body.lathe(p,Z,[(-.037,.024),(-.029,.036),(.026,.036),(.036,.027)],BRASS)
    body.shaft(base+.012*Z,base+.93*Z,.018,STEEL)
    body.shaft(base+.065*Z,base+.880*Z,.0195,BLUE)
    # Metal supply tube on the rear, with three union nuts.
    body.shaft(base-.021*F,base-.021*F+.934*Z,.0052,COPPER,12)
    for h in (.06,.282,.873):
        p=base+h*Z
        body.lathe(p,Z,[(-.019,.021),(-.014,.028),(.014,.028),(.019,.021)],BRASS)
        body.shaft(p-.004*Z,p+.004*Z,.0286,GOLD,24)
    body.lathe(base,Z,[(.873,.022),(.908,.028),(.923,.027),(.943,.017),(.962,.017)],BRASS)
    body.shaft(base+.921*Z-.028*U,base+.921*Z+.028*U,.009,STEEL)
    for side in (-1.,1.):
        body.shaft(base+.921*Z+side*.026*U,base+.921*Z+side*.033*U,.011,GOLD,8)
        body.shaft(base+.917*Z+side*.024*U,point(side*.024,-.051,-.009),.007,COPPER)


def head(body,opal):
    # Pressure body and ribbed bezel. The lamp greets the pilot with its
    # closed back. The opal is the only luminous face.
    body.lathe(O,F,[(-.106,.010),(-.102,.017),(-.086,.026),(-.079,.028),
                    (-.027,.028),(-.018,.030),(-.005,.030),(-.001,.027)],BLUE,32)
    for d,r in ((-.096,.021),(-.077,.030),(-.057,.029),(-.024,.031),(-.008,.032)):
        body.lathe(O,F,[(d-.003,r-.002),(d-.002,r),(d+.002,r),(d+.003,r-.002)],BRASS,32)
    body.shaft(point(0.,-.115,0.),point(0.,-.104,0.),.010,GOLD,8)
    body.bulk(point(0.,-.0012,0.),(.027*U,.00105*F,.0093*Z),LINER)
    w,h=(v*.5 for v in LENS)
    inner=opal.ring([point(x,0.,z) for x,z in ((-w,-h),(-w,h),(w,h),(w,-h))])
    opal.poly(inner,OPAL)
    # A real flared blackened tunnel limits horizontal and vertical spill.
    l,r,t,b=(LENGTH*tan(radians(v)) for v in AXIS[1:])
    def frame(s,pad):
        x0=-.024*(1-s)+s*l-pad
        x1=.024*(1-s)+s*r+pad
        z1=.0065*(1-s)+s*t+pad
        z0=-.0065*(1-s)+s*b-pad
        return [point(x,s*LENGTH,z) for x,z in ((x0,z0),(x0,z1),(x1,z1),(x1,z0))]
    i0=body.ring(frame(0.,0.))
    i1=body.ring(frame(1.,0.))
    o0=body.ring(frame(0.,.003))
    o1=body.ring(frame(1.,.003))
    body.skin(i1,i0,LINER)
    body.skin(o0,o1,BLUE)
    body.skin(o1,i1,BRASS)
    body.skin(i0,o0,COPPER)
    for a,c in zip(frame(0.,.0036),frame(1.,.0036)):
        body.shaft(a,c,.0024,BRASS,10)
    for q,radius in ((.33,.0016),(.84,.0021),(.988,.0025)):
        corners=frame(q,.0043)
        for p,c in zip(corners,corners[1:]+corners[:1]):
            body.shaft(p,c,radius,GOLD if q==.988 else BRASS,10)
    for side in (-1.,1.):
        p=point(side*.026,-.036,0.)
        body.shaft(p,p+side*.008*U,.013,BRASS,16)
        body.shaft(p+side*.007*U,p+side*.011*U,.008,STEEL,8)
        body.shaft(p+side*.011*U,p+side*.013*U,.004,GOLD,8)


def set_state(scene,state='field',*,budget=BUDGET):
    """Switch only this source, leaving the rest of the Buoys group alone."""
    if state not in ('field','control'):
        raise ValueError('Choose field or control')
    if not (0.<=budget<=1000.):
        raise ValueError('Invalid peak setting')
    live=bool(state=='field' and scene.get('tideBuoys',False)
              and scene.get('tideMood') in ('dawn','night'))
    obj=scene.objects[LIGHT]
    assert obj.get('tideCircuit')==obj.lightgroup==CIRCUIT
    m=obj.data.materials[0]
    p=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    area=LENS[0]*LENS[1]
    strength=budget/area if live else 0.
    p.inputs['Emission Strength'].default_value=strength
    return dict(state=state,lit=live,lightgroup=CIRCUIT,emitter=obj.name,aperture_m2=area,
                origin=ORIGIN,axis=AXIS,hood=LENGTH,seat=SEAT,colour=COLOUR,
                strength=p.inputs['Emission Strength'].default_value,budget=budget if live else 0.,
                objects=2,lights=0,mode='single baffled opal')


def build(scene,state='field',*,budget=BUDGET):
    """Mount and energize once. All emitting geometry belongs to the Buoys circuit."""
    assert not bpy.data.collections.get(GROUP)
    assert not any(bpy.data.materials.get(PREFIX+k[0]) for k in FINISHES)
    body,opal=Body(),Body()
    clamp(body)
    head(body,opal)
    group=bpy.data.collections.new(GROUP)
    scene.collection.children.link(group)
    paints=materials()
    body.finish(group,'Brass sector lamp',paints)
    opal.finish(group,'Milk glass',paints)
    return set_state(scene,state,budget=budget)


def restore(scene):
    group=bpy.data.collections[GROUP]
    assert group.name in scene.collection.children
    for obj in list(group.objects):
        mesh=obj.data
        bpy.data.objects.remove(obj,do_unlink=True)
        if not mesh.users:
            bpy.data.meshes.remove(mesh)
    bpy.data.collections.remove(group)
    for name,*_ in FINISHES:
        mat=bpy.data.materials[PREFIX+name]
        if not mat.users:
            bpy.data.materials.remove(mat)
