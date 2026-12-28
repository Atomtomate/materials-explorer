"""The harbour landing, two courses between the causeway and the turned flight.

Install once after the staff in place of Strand. This fitting adds a closed
stone bearing and dressed caps, without modifying an existing receiver.
"""
from math import cos, pi, sin
from random import Random

from .joinery import Hull, collection
from .paint import finish, material


_NAME='Causeway · Sea stair'
# West corner X, rake in X per q, upper riser, rear limit, the two heights,
# setback along the upper edge, q at the first exposed blue band.
_SIZE=(4.33,.291,1.9,3.54,.122,.278,.17,10.43)
# The longer apron clears both 8.2-degree solar discs from the upper tread.
_SHELL=(4.708,.298,1.568,2.938,.099,.251,.119,11.653)
_SPAN=2.94
_JOINT=9.291
_ROOT=-11.90


def _stone(label,rgb):
    """Ivory stone with worn beds and a darkening salt edge near the water."""
    m,g=material('Causeway · '+label)
    p=g.add('BsdfPrincipled')
    point=g.add('NewGeometry','Quarry beds in metres',0).outputs['Position']
    xyz=g.add('SeparateXYZ','Elevation')
    g.link(point,xyz.inputs[0])
    z=g.place(xyz).outputs[2]
    pore=g.noise(point,91.,2.8,.56,.18,'Shell fragments')
    bed=g.noise(g.vec('MULTIPLY',point,(1.,1.4,6.1)),5.9,4.5,.57,.45,'Cross bedding')
    dry=g.smooth(g.op('MULTIPLY_ADD',bed,.098,z),.065,.169,'Damp edge')
    mineral=g.op('MULTIPLY_ADD',pore,.304,g.op('MULTIPLY',bed,.696))
    colour=g.ramp(mineral,[(a,tuple(b*v for v in rgb)) for a,b in
                          ((.207,.472),(.38,.866),(.533,.978),(.727,1.079))],
                  'Pale shell limestone')
    g.link(g.mix(dry,g.vec('SCALE',colour,.53),colour),p.inputs['Base Color'])
    g.link(g.op('MULTIPLY_ADD',dry,.289,.243),p.inputs['Roughness'])
    g.link(g.op('MULTIPLY_ADD',g.smooth(z,-.023,.024),.316,1.165),p.inputs['IOR'])
    g.link(g.op('MULTIPLY_ADD',dry,-.343,.384),p.inputs['Coat Weight'])
    p.inputs['Coat Roughness'].default_value=.148
    bump=g.add('Bump','Pitting')
    bump.inputs['Strength'].default_value=.376
    bump.inputs['Distance'].default_value=.00187
    g.link(g.op('MULTIPLY_ADD',pore,.65,g.op('MULTIPLY',bed,.35)),bump.inputs['Height'])
    g.link(g.place(bump).outputs[0],p.inputs['Normal'])
    g.finish(g.place(p))
    return m


def _palette():
    return dict(
        core=finish('Causeway · Bedding',(.186,.187,.144),.617,
                    low=(.037,.066,.059),ior=1.18,pattern=6.,relief=.005),
        ivory=_stone('Quarry face',(.895,.779,.581)),
        cream=_stone('Warm shell',(.909,.855,.7)),
        sand=_stone('Pale flint',(.789,.673,.488)),
        blue=finish('Causeway · Lapis',(.012,.087,.456),.221,
                    low=(.003,.009,.061),pattern=14.,coat=.47,relief=.00049),
        ink=finish('Causeway · Smalt',(.006,.035,.231),.247,
                   low=(.002,.005,.046),pattern=21.,coat=.59,relief=.00057),
        glass=finish('Causeway · Sea glass',(.024,.394,.477),.189,.23,
                     low=(.003,.09,.157),pattern=19.,coat=.6,relief=.00032),
        gold=finish('Causeway · Gold ribbon',(.978,.637,.185),.247,.74,
                    low=(.56,.252,.038),pattern=33.,relief=.00023),
        brass=finish('Causeway · Bronze',(.783,.398,.076),.311,.81,
                     low=(.21,.068,.015),patina=(.024,.098,.083),pattern=16.,relief=.00043))


def _chart(size):
    west,splay,_,_,_,_,_,front=size
    def p(t,r,z):
        x=west+t+splay*r
        return (x,front+r-1.02*(x-.9),z)
    return p


def _bearing(h,p,size):
    """Continuous closed footing to the sounding. A low stone apron spans the joint."""
    _,_,cut,last,low,high,step,front=size
    toe=_JOINT-front
    profile=((0.,toe),(_SPAN,toe),(_SPAN,last),(step,last),(step,cut),(0.,cut))
    h.stack('core',[[p(t,r,z) for t,r in profile] for z in (_ROOT,-.173)],soft=False)
    sill=((toe+.005,-.221),(.135,-.221),(.135,-.117),
          (.056,-.117),(toe+.045,-.145),(toe+.005,-.151))
    for j in range(6):
        a,b=j*_SPAN/6,(j+1)*_SPAN/6
        h.stack('sand' if j%2 else 'ivory',
                [[p(t,r,z) for r,z in sill] for t in (a+.004,b-.004)],soft=False)
    for t0,a,b,z in ((0.,0.,cut,low),(step,cut,last,high)):
        # The two bearings overlap the plinth. Their top faces and the
        # tile backs remain recessed even beneath the worn corners.
        sections=((a+.041,-.204),(b-.006,-.204),(b-.006,z-.057),(a+.041,z-.057))
        h.stack('core',[[p(t,r,y) for r,y in sections]
                        for t in (t0+.006,_SPAN-.006)],soft=False)
        # Exposed limestone under each blue band.
        sections=((a+.014,-.191),(a+.112,-.191),(a+.112,z-.063),
                  (a+.021,z-.063),(a+.014,z-.068))
        for i in range(6):
            w=(_SPAN-t0)/6
            h.stack(('ivory','cream','sand')[i%3],
                    [[p(t,r,y) for r,y in sections] for t in
                     (t0+i*w+.003,t0+(i+1)*w-.003)],soft=False)


def _slab(h,p,key,left,right,front,back,top,rng,apron):
    gap=.0044
    a,b=left+gap,right-gap
    x,y=front+gap,back-gap
    # Straight chisel cuts at the corners break the perimeter of each slab.
    cuts=[rng.uniform(.008,.025) for _ in range(4)]
    def edge(u,v,z):
        A,B,C,D=cuts
        return [p(i,r,z) for i,r in (
            (a+u+A,x+v),(b-u-B,x+v),(b-u,x+v+B),(b-u,y-v-C),
            (b-u-C,y-v),(a+u+D,y-v),(a+u,y-v-D),(a+u,x+v+A))]
    h.stack(key,[edge(.001,.001,top-(.033 if apron else .084)),
                 edge(0.,0.,top-.0091),edge(.006,.009,top)],soft=False)


def _flags(h,p,left,start,back,z,rng):
    # Offset joints in the coping and in the three broader courses.
    front=start+.173
    cuts=[start-.023,front]+[front+i*(back-front)/3 for i in range(1,4)]
    count=0
    for j,(a,b) in enumerate(zip(cuts,cuts[1:])):
        n=(7,6,7,5)[j]
        stops=[left]+[left+(_SPAN-left)*(i+rng.uniform(-.234,.234))/n
                      for i in range(1,n)]+[_SPAN]
        for x,y in zip(stops,stops[1:]):
            key=rng.choice(('cream','cream','ivory','ivory','sand')) if j else 'cream'
            _slab(h,p,key,x,y,a,b,z+rng.uniform(-.0021,.0011),rng,j==0)
            count+=1
    return count


def _return(h,p,size,rng):
    """The upper walk curves round the mooring and continues along the quay."""
    rear,height=size[3],size[5]
    start=.81
    def bend(t,r,z):
        d=r-rear
        return p(t+(.328-size[1])*d+.013*d*d,r,z)
    rows=8
    # The bearing is swept in one piece. Its first bay keys into the
    # upper landing below the coping, at the same bed depth.
    section=((start,height-.05),(_SPAN,height-.05),(_SPAN,_ROOT+.003),(start,_ROOT+.003))
    h.stack('core',[[bend(t,r,z) for t,z in section]
                    for r in [rear-.047]+[rear+j*.945 for j in range(1,rows+1)]],soft=False)
    for i in range(rows):
        a,b=rear+i*.945,rear+(i+1)*.945
        # Three staggered rows turn with the coping. A lapis and gold strip
        # is flush with the top, clear of the main walking surface.
        w=_SPAN-start
        for line in range(2):
            lo,hi=a+line*.4725,a+(line+1)*.4725
            for j in range(5):
                _slab(h,bend,('ivory','cream','sand')[(2*j+i+line)%3],start+j*w/5,
                      start+(j+1)*w/5,lo,hi,height+rng.uniform(-.002,.001),rng,False)
        for t1,t2,k in ((.046,.112,'ink'),(.041,.052,'gold'),(.106,.117,'gold')):
            h.stack(k,[[bend(t+start,r,z) for t,r in
                       ((t1,a+.007),(t2,a+.007),(t2,b-.007),(t1,b-.007))]
                       for z in (height-(.023 if k=='ink' else .017),height+(.0017 if k=='ink' else .0045))],soft=False)
    return rows*10


def _chain(h,p,u0,a,b,top,number,z0,rng):
    """Separate blue tesserae, projecting gold lozenges and alternating points."""
    width=(_SPAN-u0)/number
    crown=top-.028
    height=crown-z0
    z=.5*(z0+crown)
    def moulding(key,L,R,profile):
        h.stack(key,[[p(t,a+r,y) for r,y in profile] for t in (L,R)],soft=False)

    # Roll the two brass rails back into the mortar at each lip.
    for y,key,w in ((z0,'brass',.011),(crown,'gold',.009)):
        moulding(key,u0,_SPAN,((-.014,y-w),(.068,y-w),(.068,y+w),(-.019,y+w),
                                (-.027,y+.45*w),(-.027,y-.45*w)))
    # Short return around the cut end, including a fine line along its top.
    h.stack('ink',[[p(t,r,y) for r,y in
             ((a+.009,z0-.004),(b-.007,z0-.004),(b-.007,crown+.003),(a+.009,crown+.003))]
             for t in (u0-.009,u0+.013)],soft=False)
    h.stack('gold',[[p(t,r,y) for r,y in
             ((a,crown-.006),(b-.005,crown-.006),(b-.005,crown+.008),(a,crown+.008))]
             for t in (u0-.011,u0+.011)],soft=False)
    for i in range(number):
        start=u0+i*width
        end=start+width
        c=.5*(start+end)
        key=('blue','ink','blue','blue','ink')[i%5]
        face=-.018+rng.uniform(-.0016,.0012)
        moulding(key,start+.0017,end-.0017,(
            (.002,z0-.005),(.197,z0-.005),(.197,crown+.011),
            (.004,crown+.011),(face+.005,crown+.004),
            (face,crown-.011),(face,z0+.011),(face+.005,z0+.003)))
        # A continuous, solid band with a hollow centre. A shallow bevel
        # on each side splits off a fine highlight on the sunward edge.
        def diamond(offset,dt,dz):
            return [p(c+x,a+face+offset,z+y) for x,y in
                    ((dt,0.),(0.,dz),(-dt,0.),(0.,-dz))]
        dx,dy=.487*width,.491*height
        h.stack('gold',[
            diamond(.008,dx,dy),diamond(-.004,dx,dy),
            diamond(-.007,dx-.003,dy-.002),
            diamond(-.007,dx-.013,dy-.010),
            diamond(.008,dx-.016,dy-.012)],
            cap=False,seam=True,soft=False)
        # A sun in every third lozenge. The other centres alternate between
        # a sea-glass drop and a smaller bright brass point.
        if i%3==0:
            glyph=[]
            for j in range(8):
                r=.659 if j%2==0 else .233
                glyph.append((dx*r*cos(j*pi/4),dy*r*sin(j*pi/4)))
            h.stack('gold',[[p(c+x*scale,a+face+offset,z+y*scale) for x,y in glyph]
                        for offset,scale in ((.007,1.),(-.005,1.),(-.01,.71))],soft=False)
        else:
            rx,rz=(.024,.019) if i%3==1 else (.017,.014)
            h.stack('glass' if i%3==1 else 'gold',
                    [diamond(.006,rx,rz),diamond(-.008,rx,rz),
                     diamond(-.013,.42*rx,.42*rz)],soft=False)
    return number


def _structure(h,size):
    p=_chart(size)
    _,_,cut,last,low,high,step,_=size
    rng=Random(6012)
    _bearing(h,p,size)
    flags=tiles=0
    for u,a,b,z,n,bottom in ((0.,0.,cut,low,20,low-.131),
                             (step,cut,last,high,17,high-.155)):
        flags+=_flags(h,p,u,a,b,z,rng)
        tiles+=_chain(h,p,u,a,b,z,n,bottom,rng)
    flags+=_return(h,p,size,rng)
    return dict(paving=flags,tesserae=tiles)


def build(s,water,*,profile='arc'):
    """Replace Strand after the staff. Shell leaves more of the flight in sun."""
    if profile not in ('arc','shell'):
        raise ValueError('Choose the arc or shell profile')
    size=_SIZE if profile=='arc' else _SHELL
    if (not water or water.get('mode')!='turned' or
        tuple(water.get('back',()))!=(9.28,8.38,7.23,6.26) or
        water.get('skew')!=-1.02 or
        not all(key in s.objects for key in ('Water · Open tide','Water · Limestone'))):
        return dict(state='absent',objects=[],lights=0)
    if 'T0 · '+_NAME in s.collection.children:
        return dict(state='installed',objects=[],lights=0)
    if 'T0 · Strand · Landing stone' in s.collection.children:
        return dict(state='strand',objects=[],lights=0)
    group=collection(s,_NAME)
    h=Hull(group,_palette(),'Causeway · Lapis return')
    details=_structure(h,size)
    obj=h.finish()
    return dict(state='field',collection=group.name,objects=[obj.name],lights=0,profile=profile,
                faces=len(obj.data.polygons),triangles=len(obj.data.loop_triangles),
                rootM=_ROOT,jointQ=_JOINT,risersQ=[size[7],size[7]+size[2]],
                elevationsM=list(size[4:6]),widthX=_SPAN,**details)
