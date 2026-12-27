"""A carved crystal rim and painted celestial field around the illuminated transit."""
from math import sin, cos, pi, tau, radians, sqrt, atan2
from random import Random
from mathutils import Vector as V
from scenes.trial.workshop import UP, emittance
from scenes.trial.instrument import CENTER
from library.trial.window import Finish
from .parts import direction

# Viewing pole of the cut. The bearing and the reading indices have their own axes.
POLE = V((.233,0,.972)).normalized()
SIDE = UP.cross(POLE)


def paints(m):
    m['electrum'] = emittance('SG · gold dust',(1,.60,.20),2.6)
    m['starlight'] = emittance('SG · distant suns',(.51,.81,1),1.85)
    m['trace'] = emittance('SG · chart lines',(.95,.55,.175),1.2)
    m['silk'] = emittance('SG · coordinate net',(.24,.43,.65),.23)
    # A distant, mottled field on the concave rear surface of the flint.
    sky = Finish('SG · ultramarine and azurite')
    a = sky.grain((22,11,26),4.7,.39)
    b = sky.grain((48,35,38),4.1,.29)
    high = sky.linear(sky.add(a,b),2.8,-2.62,True)
    pigment = sky.mix(high,(.003,.006,.026,1),(.029,.125,.235,1))
    sky.wire(sky.out.inputs['Surface'],sky.node('Emission',pigment,.78).outputs[0])
    m['firmament'] = sky.material
    crystal = Finish('SG · carved shoulder')
    sapphire = crystal.node('BsdfGlass',(.49,.79,1,1),.033,1.52).outputs[0]
    flash = crystal.node('BsdfAnisotropic',(.66,.88,1,1),.077).outputs[0]
    pane = crystal.node('BsdfTransparent',(.33,.56,.78,1)).outputs[0]
    mix = crystal.node('MixShader',.16,pane,sapphire).outputs[0]
    crystal.wire(crystal.out.inputs['Surface'],crystal.node('MixShader',.39,mix,flash).outputs[0])
    m['girdle'] = crystal.material
    silver = Finish('SG · bright cut')
    mirror = silver.node('BsdfAnisotropic',(.51,.77,.96,1),.082).outputs[0]
    light = silver.node('BsdfTransparent',(.62,.83,1,1)).outputs[0]
    silver.wire(silver.out.inputs['Surface'],silver.node('MixShader',.79,light,mirror).outputs[0])
    m['bevel'] = silver.material


def cut_glass(p, cut, bright):
    """Turn the front table into a crown of staggered facets. Units in mm.

    A single closed outer skin and a concentric closed inner skin. The ground
    foot is cut from both by the same dimensionless plane before scaling.
    """
    points, faces = [],[]
    def vertex(v):
        points.append(v)
        return len(points)-1
    def add(face,slot='cover',smooth=True):
        faces.append((face,slot,smooth))
    def facet(a,b,c):
        if not bright:
            add((a,b,c))
            return
        # The leading bevel descends into a shared cut line. A second land
        # breaks the highlight before the broad, plane-polished triangular face.
        prev = (a,b,c)
        centre = (points[a]+points[b]+points[c])/3
        for shrink, rise, slot in [(.095,1.76,'bevel'),(.13,2.1,'girdle')]:
            ring = tuple(vertex(points[i].lerp(centre,shrink) + points[i].normalized()*rise) for i in (a,b,c))
            for j in range(3):
                add((prev[j-1],prev[j],ring[j],ring[j-1]),slot,False)
            prev = ring
        add(prev,'girdle',False)
    n = 16 if cut=='table' else 20
    start = 42 if cut=='table' else 33
    # Only smooth surfaces are re-sampled. Each shoulder keeps its exact
    # hand-cut triangular lands, stagger, slope and two bevels.
    steps = 16 if p.fine else 4
    rings = 36 if p.fine else 9
    count = steps*n
    prev = [vertex(POLE*107)]
    levels = [(start*i/rings,count,0,107) for i in range(1,rings+1)]
    levels += [(start+1.4,n,0,105.15),((76+start)/2,n,.5,105.15),(76,n,0,105.15)]
    levels += [(78,count,0,107)]
    if p.fine:
        levels += [(i,count,0,107) for i in range(79,109)]
        levels += [(i*.5,count,0,107) for i in range(219,360,3)]
    else:
        levels += [(i,count,0,107) for i in range(80,103,2)]
        levels += [(i,count,0,107) for i in range(108,180,6)]
    for row,(angle,k,phase,r) in enumerate(levels):
        v = radians(angle)
        ids = [vertex(r*(POLE*cos(v)+sin(v)*direction(SIDE,UP,360*(i+phase)/k))) for i in range(k)]
        if len(prev)==1:
            for i in range(k):
                add((prev[0],ids[i-1],ids[i]))
        elif k==len(prev):
            for i in range(k):
                a,b,c,d = prev[i-1],ids[i-1],ids[i],prev[i]
                if k==n:
                    if phase:
                        facet(a,b,d)
                        facet(b,c,d)
                    else:
                        facet(a,b,c)
                        facet(a,c,d)
                else:
                    add((a,b,c,d),'firmament' if angle>108 else 'cover')
        else:
            # Fan from the ends of the broad land to the fine clear pole.
            inner,outer = (prev,ids) if len(prev)>k else (ids,prev)
            stride = 1 if k==n else -1
            for i in range(n):
                base = steps*i
                for j in range(steps):
                    f = (inner[(base+j)%count],outer[(i+(j>=steps//2))%n],inner[(base+j+1)%count])
                    add(f[::stride],'bevel' if bright else 'cover',False)
                f = (inner[base+steps//2],outer[i],outer[(i+1)%n])
                add(f[::stride],'bevel' if bright else 'cover',False)
        prev = ids
    rear = vertex(-POLE*107)
    for i in range(count):
        add((prev[i-1],rear,prev[i]),'firmament')

    # Clip each boundary-crossing edge only once. The horizontal closure is
    # a real load surface even in the lower-density prism variant.
    cuts = {}
    def cross(a,b):
        edge = tuple(sorted((a,b)))
        if edge not in cuts:
            t = (-105-points[a].y)/(points[b].y-points[a].y)
            q = points[a].lerp(points[b],t)
            q.y = -105
            cuts[edge] = vertex(q)
        return cuts[edge]
    clipped = []
    for face,slot,smooth in faces:
        poly = []
        for a,b in zip(face[-1:]+face[:-1],face):
            if (points[a].y < -105) != (points[b].y < -105):
                poly.append(cross(a,b))
            if points[b].y>=-105:
                poly.append(b)
        if poly:
            clipped.append((poly,slot,smooth))
    clipped.append((sorted(cuts.values(),key=lambda i:atan2(points[i].z,points[i].x)),'cover',False))
    used = sorted({i for face,_,_ in clipped for i in face})
    remap = {i:j for j,i in enumerate(used)}
    coords = [CENTER+points[i]*s for s in (1,102/107) for i in used]
    polys = [[remap[i]+offset for i in face[::sign]] for offset,sign in ((0,1),(len(used),-1))
             for face,_,_ in clipped]
    obj = p.solid('shell',coords,polys,'cover')
    slots = ['cover','girdle','bevel','firmament']
    for slot in slots[1:]:
        obj.data.materials.append(p.m[slot])
    for i,poly in enumerate(obj.data.polygons):
        _,slot,smooth = clipped[i%len(clipped)]
        if i>=len(clipped) and slot in ('bevel','girdle'):
            slot = 'cover'
        poly.material_index = slots.index(slot)
        poly.use_smooth = smooth


def celestial_chart(p, quiet=True):
    """A painted map in three depths. Keep the transit itself optically clear."""
    def on(x,y,r=95):
        return CENTER+SIDE*x+UP*y-POLE*sqrt(r*r-x*x-y*y)
    # Two local asterisms, the open crown and the sounding lead.
    traces = [[(-64,23),(-52,46),(-32,33),(-21,62),(-1,46),(17,58)],
              [(-16,-19),(6,-9),(20,-20),(42,-11),(49,4),(62,-1),(56,-15),(42,-11)]]
    for i,xy in enumerate(traces):
        path = [on(x,y,82) for x,y in xy]
        p.line('figure%d'%i,path,.51 if i==0 else .44,'trace')
        for j,q in enumerate(path[:6 if i==0 else 7]):
            strong = j in (1,3,5)
            p.bead('chart%d.%d'%(i,j),q,1.76 if strong else 1.15,'electrum',32 if 'pearl' in p.m else 16)
            if strong:
                for k,axis in enumerate([SIDE,UP]):
                    d = (3.4 if k==0 else 4.7)*axis
                    p.line('point%d.%d.%d'%(i,j,k),[(*(q-d),.05),(*q,1),(*(q+d),.05)],.78,'electrum')
    # A broken polar grid. Keep the primary pair and their end reticles clear.
    paths = []
    for t in range(0,360,20):
        v = direction(SIDE,UP,t)
        paths.append([CENTER+v*radius-POLE*sqrt(95**2-radius**2) for radius in range(66,86,2)])
    for r in (67,82):
        paths.append([on(r*cos(tau*i/128),r*sin(tau*i/128)) for i in range(129)])
    p.strokes('margin',paths,.21,'silk')
    rng = Random(1229)
    # Fine field in a tilted band, with gaps and a handful of bright individuals.
    flecks = []
    for _ in range(480):
        x = rng.uniform(-85,85)
        y = rng.gauss(33-x*.69,10.5) if rng.random()<.66 else rng.uniform(-80,80)
        if x*x+y*y>85**2 or (-51<x<61 and abs(y-x*.36-12)<13):
            continue
        r = rng.uniform(.14,.46)
        q = on(x,y,rng.uniform(89,96))
        # Sample first so clearing the pocket around the east figure leaves
        # every other point of light in the exact same position.
        if quiet and ((x-62)/18)**2+((y+2)/13)**2 < 1:
            continue
        flecks.append([(*(q-UP*r),.18),(*q,1),(*(q+UP*r),.18)])
    p.strokes('galaxy',flecks,.39,'starlight')
