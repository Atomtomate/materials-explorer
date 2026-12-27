"""An observing chart indexed directly into the curved paper's own UVs."""
from math import sin,cos,pi,tau
from mathutils import Vector as V,geometry
from mathutils.bvhtree import BVHTree
from random import Random
import bpy
from .craft import mesh,UP,FRONT,RIGHT,section
from ..trial.pigment import Binder


def surface(obj):
    # Project curved lines of ink from the chart's physical millimetres,
    # including the rise and fall of the actual engraved sheet at the gutter.
    data=obj.data
    data.calc_loop_triangles()
    uv=data.uv_layers.active.data
    pts=[None]*len(data.vertices)
    for loop in data.loops:
        u,v=uv[loop.index].uv
        pts[loop.vertex_index]=V((174*u,286*(1-v),0))
    tri=[tuple(p.vertices) for p in data.loop_triangles]
    tree=BVHTree.FromPolygons(pts,tri,all_triangles=True)
    def fit(x,y):
        pos,normal,idx,d=tree.ray_cast(V((x,y,1)),V((0,0,-1)))
        if pos is None:
            raise ValueError('Ink outside the plate at '+str((x,y)))
        i,j,k=tri[idx]
        actual=[data.vertices[t].co for t in (i,j,k)]
        local=geometry.barycentric_transform(pos,pts[i],pts[j],pts[k],*actual)
        return obj.matrix_world @ local+UP*.112
    return fit


class Engraving:
    def __init__(self,name):
        self.fit=surface(bpy.data.objects['Atlas · '+name])
        self.pts=[]
        self.faces=[]

    def star(self,x,y,r):
        b=len(self.pts)
        self.pts.append(self.fit(x,y))
        for i in range(16):
            size=r*(.369 if i%2 else .57 if i%4 else 1)
            self.pts.append(self.fit(x+size*cos(i*pi/8),y+size*1.63*sin(i*pi/8)))
            self.faces.append((b,b+(i+1)%16+1,b+i+1))

    def stroke(self,curve,width,n=40):
        b=len(self.pts)
        for i in range(n+1):
            t=i/n
            p=V(curve(t))
            delta=(V(curve(t+.001))-V(curve(t-.001))).normalized()
            off=V((-delta.y,delta.x))*width(t)/2
            self.pts.extend([self.fit(*(p+off)),self.fit(*(p-off))])
            if i:
                q=b+i*2
                self.faces.append((q-2,q,q+1,q-1))

    def join(self,a,b,width):
        self.stroke(lambda t:(a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])),lambda t:width,56)

    def bind(self,name,mat):
        ink=mat.copy()
        ink.name='Dry indigo · '+name
        g=Binder(ink)
        color=(.004,.012,.071,1) if name=='The linked stars' else (.026,.044,.177,1)
        dye=g.grain((1.1,.948,1.56),2.431,.518)
        g.put('Base Color',g.mix(g.cut(dye,.56,6.32),color,(.096,.091,.232,1)))
        g.put('Roughness',.881)
        g.put('Specular IOR Level',.036)
        o=mesh(name,self.pts,self.faces,ink,True)
        o.visible_shadow=False
        return o


def chart(m):
    # Broad iron-gall lines remain distinct from the original fine plate
    # underneath. These points are repeated more quietly on the press tape.
    blue=Engraving('Verso')
    stars=[(21,83,2.77),(32,133,4.27),(70,153,3.8),(91,121,5.1),(133,147,4.4),
           (138,83,3),(105,63,2.95),(72,80,3.61),(52,71,2.01),(114,186,2.2),
           (58,197,2.95),(41,167,1.71),(128,121,2.11)]
    for x,y,r in stars:
        blue.star(x,y,r*1.791)
    for i,j in [(0,1),(1,2),(2,3),(3,4),(3,7),(4,5),(5,6),(6,7),(7,8),(2,10),(9,4),(1,11),(3,12)]:
        blue.join(stars[i],stars[j],1.44 if i<5 else .96)
    rng=Random(138)
    for j in range(64):
        blue.star(rng.uniform(18,151),rng.uniform(51,210),rng.uniform(.26,.88))
    blue.bind('The linked stars',m['ink'])
    rose=Engraving('Recto')
    for j in range(75):
        c=rng.uniform(-.72,.72)+pi*(j%2)
        r=rng.uniform(4.6,52.3)
        factor=rng.uniform(1.28,3.271)
        reach=rng.uniform(.17,1.51)
        def position(t):
            a=c+reach*t+2.86*r**.36+.031*sin(9*t+j)
            rho=r+6.1*t+.703*sin(j+14*t)+.287*sin(j*.47+t*33.1)
            x=rho*cos(a)
            y=rho*sin(a)
            return (94+x,142+y*1.66-.19*x)
        rose.stroke(position,lambda t:factor*(.12+sin(pi*t)**.54),21)
    for j in range(34):
        a=tau*rng.random()
        r=rng.uniform(13,62)
        rose.star(94+r*cos(a),142+r*sin(a),rng.uniform(.44,1.68))
    rose.bind('Copperplate spiral',m['ink'])


def wash():
    # A diluted first impression and a second indigo wash on the whirlpool.
    for side in ('Verso','Recto'):
        obj=bpy.data.objects['Atlas · '+side]
        g=Binder(obj.material_slots[0].material)
        u,v,_=g.node('SeparateXYZ',g.node('TexCoord').outputs['UV']).outputs
        x=g.linear(u,174,-94 if side=='Recto' else -82)
        y=g.linear(v,-286,144 if side=='Recto' else 162)
        noise=g.grain((1.37,1.67,1.63),3.16,.393)
        fibre=g.grain((18.61,18,22),2.71,.42)
        tint=g.mix(g.cut(g.add(g.mul(noise,.39),g.mul(fibre,.604)),.39,3.78),
                   (.524,.354,.232,1),(.746,.639,.511,1))
        clean=g.source('Base Color')
        if side=='Verso':
            r=g.add(g.mul(x,x),g.mul(y,y))
            field=g.linear(r,-.00015,1.19,True)
            clean=g.mix(g.mul(field,.693),clean,tint)
        else:
            xx=g.add(x,g.linear(noise,6,-3))
            yy=g.mul(g.add(g.add(y,g.mul(x,.19)),g.linear(fibre,10,-5)),.61)
            r=g.math('SQRT',g.add(g.mul(xx,xx),g.mul(yy,yy)))
            angle=g.math('ARCTAN2',yy,xx)
            wind=g.math('POWER',r,.36)
            spiral=g.add(angle,g.mul(wind,-2.86))
            stain=g.add(g.linear(g.math('COSINE',g.mul(spiral,2)),.36,.48),g.mul(noise,.37))
            ghost=g.linear(r,-.042,2.78,True)
            trail=g.mul(ghost,g.linear(stain,.683,.39,True))
            batik=g.mix(g.cut(g.add(noise,g.mul(fibre,.89)),.819,3.79),(.011,.009,.071,1),(.048,.089,.444,1))
            clean=g.mix(g.mul(trail,.941),clean,batik)
        g.put('Base Color',clean)
        g.put('Roughness',g.linear(fibre,.29,.531))
        # Radial ink catches the same raking sun as the laid paper. Absorb
        # grazing reflections in the loose fibres so that the chart reads.
        g.put('Metallic',0.)
        g.put('Coat Weight',0.)
        g.put('Specular IOR Level',.032)
        g.put('Subsurface Weight',.006)
        g.put('Sheen Weight',.021)
        if side=='Recto':
            whorl(g,u,v)


def whorl(g,u,v):
    x=g.linear(u,174,-94)
    y=g.linear(v,-286,144)
    wobble=g.grain((1.21,.86,2.4),4.1,.69)
    knots=g.grain((11.1,3.8,12.7),3.12,.57)
    xx=g.add(x,g.linear(knots,16.3,-8.15))
    yy=g.mul(g.add(g.add(y,g.mul(x,.19)),g.linear(wobble,19,-9.5)),.61)
    radius=g.math('SQRT',g.add(g.mul(xx,xx),g.mul(yy,yy)))
    phase=g.math('ARCTAN2',yy,xx)
    trail=g.add(phase,g.linear(g.math('POWER',radius,.36),-2.86,0))
    w=g.math('COSINE',g.mul(trail,2))
    shade=g.linear(g.add(g.mul(w,.53),g.mul(wobble,.97)),1.,.049,True)
    stain=g.linear(radius,-.067,3.85,True)
    darkest=(.013,.021,.112,1)
    blue=g.mix(g.cut(g.add(g.mul(wobble,.641),g.mul(knots,.626)),.55,7.36),darkest,(.102,.142,.483,1))
    clean=g.source('Base Color')
    ground=g.mix(g.mul(stain,g.mul(shade,.951)),clean,blue)
    tint=g.mix(g.mul(stain,g.mul(g.linear(shade,-.94,1),.749)),ground,(.387,.391,.61,1))
    g.put('Base Color',tint)


def build(m):
    with section('19 · Field notes'):
        chart(m)
