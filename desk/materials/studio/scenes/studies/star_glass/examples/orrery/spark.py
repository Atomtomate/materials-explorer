"""An alternative to the big circle. Two axially fed lamps with internal mirror petals."""
from math import cos,sin,pi,tau,radians
from library.trial.window import Finish
from scenes.studies.star_glass.parts import direction
from .materials import phosphor,marble
from .orbit import diffuse_core
from .vault import X,Y,Z,O

SIZES=((3.18,.86),(3.54,1.08))


def surfaces(p):
    for i,slot in enumerate(('ice','amber')):
        color=(1.,.592,.15) if i else (.154,.573,1.)
        m=diffuse_core('crystal fire '+str(i),color,SIZES[i][0],.47)
        # Relative index of a denser cut inclusion in the carrier glass.
        # The attenuation of the enclosing medium remains in force.
        nodes=m.node_tree.nodes
        entry=nodes.new('ShaderNodeBsdfGlass')
        entry.distribution='MULTI_GGX'
        entry.inputs['Roughness'].default_value=.024
        entry.inputs['IOR'].default_value=1.81/1.485
        m.node_tree.links.new(entry.outputs[0],nodes['Material Output'].inputs['Surface'])
        p.m[slot]=m
    for i,slot in enumerate(('speculum0','speculum1')):
        g=Finish('Glass · pressed reflector '+str(i))
        polish=g.linear(g.grain((.48,.21,.56),2,.33),.086,.092)
        g.finish((.943,.783,.513,1) if i else (.857,.907,.971,1),polish,1.)
        p.m[slot]=g.material
    p.m.update({
        'north':marble('mist cover',(.42,.79,.984),.092,.014),
        'south':marble('topaz cover',(1,.85,.58),.109,.011),
        'hot':phosphor('cool spark',(.85,.96,1),12.8),
        'ember':phosphor('gilt spark',(1,.91,.71),11.7),
        'route':phosphor('shaded thread',(.424,.682,.94),.073),
        'glint':phosphor('light window',(.644,.86,1),.83),
        'pip':phosphor('blue glass pip',(.56,.77,1),1.25),
        'half':phosphor('pearl pip',(.84,.9,1),.46),
        'fifth':phosphor('gilt notch',(1,.74,.34),1.77),
    })


def body(p,q,i,radius,slot):
    """Flat polished crown faces around a clear, luminous centre."""
    verts=[Z*radius*.96]
    faces=[]
    n=24
    for j,a in enumerate((28,52,76,88,92,115,137,156)):
        phase=.5 if j in (0,2,3,4,6) else 0
        theta=radians(a)
        k=len(verts)
        for t in range(n):
            angle=360*(t+phase)/n
            d=direction(X,Y,angle)
            weight=.955+.044*cos(8*radians(angle))
            verts.append(radius*(d*(sin(theta)*weight)+Z*(.96*cos(theta))))
        for t in range(n):
            l=k+t
            h=k+(t+1)%n
            if j==0:
                faces.append((0,l,h))
            else:
                faces.extend(((l-n,l,h),(l-n,h,h-n)))
    low=len(verts)
    verts.append(-Z*radius*.96)
    faces.extend((low,k+(t+1)%n,k+t) for t in range(n))
    lens=p.solid('mantle'+str(i),verts,faces,slot)
    lens.location=q

    # An annular corrugated mirror between the inclusion and outer ball.
    # It faces inwards, so light returned through a side facet has a second
    # chance of entering a neighbouring one. No image-space spikes.
    n=32
    levels=(17,34,52,68,85)
    vertices=[]
    for depth in (0.,.157):
        for j,a in enumerate(levels):
            t=radians(a)
            for x in range(n):
                sign=x%2
                d=direction(X,Y,x*360/n)
                r=4.12+(.12+.251*sin(t))*sign+depth
                vertices.append(q+(d*sin(t)-Z*cos(t))*r)
    k=len(levels)*n
    faces=[]
    for j in range(len(levels)-1):
        for x in range(n):
            a=j*n+x
            b=j*n+(x+1)%n
            faces.append((a,a+n,b+n,b))
            faces.append((a+k,b+k,b+k+n,a+k+n))
    for x in range(n):
        y=(x+1)%n
        faces.append((x,y,y+k,x+k))
        a,b=k-n+x,k-n+y
        faces.append((b,a,a+k,b+k))
    p.solid('foil'+str(i),vertices,faces,'speculum'+str(i))


def break_lead(obj,p):
    """A continuous side-emitting lead with a sequence of exposed windows."""
    obj.data.materials.append(p.m['glint'])
    for face in obj.data.polygons:
        if face.index>=156*24:
            continue
        t=(face.index//24+.5)/156.
        interval=(t-.015)*26/.97
        i=round(interval)
        if 1<=i<=25 and abs(interval-i)<(.28 if i%5==0 else .19):
            face.material_index=1


def mount(p,old,holes,light,post,transit,pair):
    surfaces(p)
    for i,v in enumerate(pair):
        light(p,old,i,SIZES,body)
        u=v-O
        # Both backing bores lie on the viewing axis through the lamp seats.
        post(p,str(i),(u.dot(X),u.dot(Y)),v-Z*11.54,1.01)
    transit(p,broken=True)
    from . import receiver
    receiver.tips(p,holes)
