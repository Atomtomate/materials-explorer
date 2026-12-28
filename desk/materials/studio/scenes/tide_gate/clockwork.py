"""An illuminated departure board and an enamel tide clock on the inner rail.

The two opal panels face out across the dock. A face belongs to Pilot only
at dawn and night. All of the structure remains when current is cut. Picture
the same fitting from across the landing with --view departure.
"""
from math import cos,sin,pi,tau
from mathutils import Vector
from .quay import HEAD,A,B,Z
from .joinery import Hull,X,Y,torus,collection,roundline
from .paint import finish

RAIL=-3.29
ROSE=(-.412,2.786)
BOARD=-1.396
COLOUR=(1.,.51,.196)
PAPER=(.975,.762,.454)
POWER=(7.85,4.52)


def opal(name,hue,lum):
    m=finish(name,(.831,.718,.511),.296,coat=.223,colour=hue)
    tree=m.node_tree
    body=next(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
    geo=tree.nodes.new('ShaderNodeNewGeometry')
    gate=tree.nodes.new('ShaderNodeMath')
    gate.operation='MULTIPLY_ADD'
    gate.inputs[1].default_value=-lum
    gate.inputs[2].default_value=lum
    tree.links.new(geo.outputs['Backfacing'],gate.inputs[0])
    tree.links.new(gate.outputs[0],body.inputs['Emission Strength'])
    geo.location,gate.location=(-641,-458),(-410,-458)
    m.cycles.emission_sampling='FRONT' if lum else 'NONE'
    return m


def case(scene,materials):
    col=collection(scene,'Departure board')
    origin=HEAD+RAIL*B
    iron=Hull(col,materials,'Standard and cantilever',origin,A,B)
    trim=Hull(col,materials,'Board and hands',origin,A,B)
    light=Hull(col,materials,'First and last ferry',origin,A,B,circuit='Pilot')
    return iron,trim,light


def face(light,key,path):
    # Positive rotation in X,Z would face land. Reverse to illuminate the quay.
    center=sum((Vector(p) for p in path),Vector())/len(path)
    light.mesh(key,[center,*path],[(0,(i+1)%len(path)+1,i+1) for i in range(len(path))])


def stand(h,d):
    for x in (-1.986,-.788):
        h.drum('iron',(x,-.122),-.073,2.995,.046,16,rt=.038)
        h.drum('blue',(x,-.122),.104,2.452,.062,16,rt=.044)
        h.drum('brass',(x,-.122),.037,.21,.091,20,rt=.068)
        h.drum('iron',(x,-.122),-.005,.056,.135,24)
        for t in (0.,.5*pi,pi,1.5*pi):
            h.drum('gold',(x+.105*cos(t),-.122+.105*sin(t)),.055,.067,.012,6)
        for z,r in ((.179,.1),(.694,.079),(.779,.078),(1.72,.071),(2.21,.062),(2.27,.065),(2.961,.067)):
            h.drum('brass',(x,-.122),z,z+.024,r,24)
        d.sphere('gold',(x,-.122,3.027),.07,16,8,scale=(.88,.88,1.33))
    h.pin('blue',(-2.056,-.124,2.745),(-.352,-.124,2.745),.046,12)
    d.pin('gold',(-2.055,-.074,2.745),(-.352,-.074,2.745),.01,10)
    path=roundline([(-1.986,-.124,2.37),(-1.661,-.124,2.743),(-1.184,-.124,2.743),
                    (-.47,-.124,2.267),(-.295,-.124,2.535)],.186)
    d.wire('copper',path,.024,12)
    d.wire('gold',[p+.024*Y for p in path],.007,8)
    d.wire('gold',torus((-1.385,-.124,2.516),.164,n=36,u=X,v=Z),.015,10,loop=True)
    for x in (-1.537,-1.233):
        d.pin('gold',(x,-.124,2.488),(x,-.124,2.756),.007,10)
    d.pin('copper',(-1.385,-.124,2.215),(-1.385,-.124,2.753),.017,12)
    d.sphere('gold',(-1.385,-.124,2.789),.049,12,6)


def listings(h,d,o):
    x=BOARD
    rise=1.793
    def arch(r,z0):
        return [(x-r,z0),(x+r,z0)]+[(x+r*cos(a),rise+r*sin(a)) for i in range(41) for a in (pi*i/40,)]
    h.plate('brass',arch(.494,.652),-.19,-.028)
    h.plate('blue',arch(.451,.704),-.03,-.008)
    d.wire('gold',[(a,-.012,b) for a,b in arch(.466,.687)],.011,8,loop=True)
    for side in (-1,1):
        for z in (.818,1.726):
            h.pin('brass',(x+side*.418,-.111,z),(x+side*.602,-.111,z),.033,16)
    # The opaque lower panel carries a set of rotating blue and gilt shutters.
    for j in range(4):
        h.box('iron',(x,.014,.77+.064*j),(.79,.043,.058))
        for i in range(9):
            u,v=x+.083*(i-4),.77+.064*j
            d.box('blue',(u,.04,v),(.077,.021,.047))
            width=.048 if (i+j*3)%4 else .017
            d.box('inlay',(u,.052,v), (width,.005,.009))
    # Three tall opals. A dark horizontal mullion disguises the joint.
    for k in range(3):
        mid=x+.266*(k-1)
        p,q=mid-.124,mid+.124
        face(o,'opal',[(p,0,1.044),(q,0,1.044),(q,0,rise-.023),(p,0,rise-.023)])
        for a in (p-.003,q+.003):
            d.pin('gold',(a,.009,1.036),(a,.009,rise-.019),.005,8)
        d.pin('copper',(mid,.018,1.03),(mid,.018,rise-.001),.009,10)
        d.band('gold',(mid,.022,1.459),.082,.008,Y,32,8)
        d.rose('iron',(mid,.044,1.46),.127,.019,8,.159,.59)
        d.sphere('gold',(mid,.051,1.46),.024)
    radius=.399
    face(o,'opal',[(x+radius*cos(a),0,rise+.018+radius*sin(a)) for i in range(53) for a in (i*pi/52,)])
    for i in range(9):
        a=i*pi/8.
        d.pin('iron',(x,.016,rise+.018),(x+radius*cos(a),.016,rise+.018+radius*sin(a)),.009,10)
    d.wire('gold',torus((x,.025,rise+.018),.196,0,pi,36,X,Z),.01,8)
    d.wire('brass',torus((x,.022,rise+.018),radius,0,pi,48,X,Z),.018,10)
    for z in (1.019,rise-.002):
        h.box('gold',(x,.019,z),(.878,.058,.043))


def roundel(h,d,o):
    x,z=ROSE
    center=Vector((x,0.,z))
    h.lathe('brass',center,[(-.182,.341),(-.134,.383),(-.079,.383),(-.032,.367),(-.029,.362)],48,Y)
    h.pin('blue',center-.037*Y,center-.011*Y,.353,48)
    d.band('gold',center-.026*Y,.359,.009,Y,64)
    d.band('iron',center-.012*Y,.297,.021,Y,64)
    face(o,'dial',torus(center,.287,n=96,u=X,v=Z)[:-1])
    d.band('gold',center+.018*Y,.26,.004,Y,64,7)
    for k in range(48):
        a=tau*k/48.
        u=X*cos(a)+Z*sin(a)
        w=u.cross(Y)
        if k%4==0:
            h.box('iron',center+u*.247+Y*.018,(.055,.022,.014),u,Y,w)
            d.sphere('inlay',center+u*.208+Y*.021,.009)
        else:
            d.pin('brass',center+u*.245+Y*.012,center+u*.272+Y*.012,.0045,8)
    for i,(angle,length) in enumerate(((.86,.228),(2.68,.176))):
        u=X*cos(angle)+Z*sin(angle)
        d.pin('blue',center-.073*u+Y*(.037+i*.017),center+length*u+Y*(.037+i*.017),.016,6,.0065)
    d.pin('gold',center+.02*Y,center+.081*Y,.037,16)
    d.sphere('copper',center+.084*Y,.019)


def build(s,palette,open=True):
    lit=open and s['tidePilot'] and s['tideMood'] in ('dawn','night')
    gain=1. if lit else 0.
    m={**palette,'opal':opal('Sailing board opal',COLOUR,POWER[0]*gain),
       'dial':opal('Departure clock opal',PAPER,POWER[1]*gain)}
    h,d,o=case(s,m)
    stand(h,d)
    listings(h,d,o)
    roundel(h,d,o)
    frame,detail,glass=[h.finish(.0024),d.finish(),o.finish()]
    glass.lightgroup='Pilot'
    areas=[]
    for i,mat in enumerate(glass.data.materials):
        fs=[f for f in glass.data.polygons if f.material_index==i]
        assert fs and all(f.normal.y>.99999 for f in fs)
        areas.append(sum(f.area for f in fs))
    assert len(areas)==2 and .7<areas[0]<.95 and .25<areas[1]<.27
    return dict(faces=glass.name,frame=frame.name,details=detail.name,circuit='Pilot',
                areas=areas,colours=[COLOUR,PAPER],lit=bool(lit),power=[v*gain for v in POWER],
                bareAreaStrength=sum(a*v*gain for a,v in zip(areas,POWER)),choice='live' if open else 'blind')
