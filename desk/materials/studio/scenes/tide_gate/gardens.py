"""Layered horizons, rooted plants and the maker’s marks on the surveying stair."""
from math import cos, sin, tau, sqrt
from random import Random
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from .joinery import Hull, X,Y,Z, collection, cubic
from .paint import finish
from .quay import thin


def divide(profile,rng):
    # A continuous serrated skyline. Finer cuts are smaller at each recursion.
    for scale in (.082,.049,.026,.014,.006,.003):
        pts = [profile[0]]
        for (u,p),(v,q) in zip(profile,profile[1:]):
            t = rng.uniform(.337,.671)
            h = p+(q-p)*t+rng.uniform(-1,1)*scale
            pts.extend([(u+(v-u)*t,h),(v,q)])
        profile = pts
    return profile


def mountains(group,m):
    """Hills behind both lighthouses. Leave a low gap for the rising sun."""
    rng = Random(1073)
    h = Hull(group,m,'Cauldron and distant shore')
    for j,(dist,relief,colour,outline) in enumerate((
        (253.,28.,(.272,.376,.608),
         ((-.12,.41),(.041,.655),(.131,.778),(.18,.58),(.218,.876),(.279,.539),
          (.32,.467),(.383,.66),(.438,.413),(.527,.793),(.61,.641),(.805,.37))),
        (218.,17.,(.145,.213,.362),
         ((-.06,.474),(.145,.721),(.202,.561),(.24,.53),(.285,.252),(.339,.558),
          (.416,.418),(.476,.752),(.609,.551),(.75,.68))),
    )):
        name = 'Foothills' if j else 'Caldera'
        m[name] = finish(name,colour,.883,low=tuple(.46*c for c in colour),pattern=.27,relief=.14)
        profile = divide(list(outline),rng)
        pts,faces = [],[]
        count = len(profile)
        phase = rng.uniform(0,tau)
        for k,t in enumerate((0,.186,.34,.56,.67,.81,.92,1.)):
            for i,(u,p) in enumerate(profile):
                a = u*95+phase
                x = u*(dist+3.4)
                y = dist-(1-t)*relief*.91 + cos(a)*1.853+.67*cos(3*a)+rng.uniform(-.165,.165)
                z = (p*relief+1.6)*t-1.6+1.76*t*(1-t)*sin(2*a)
                pts.append((x,y,z))
                if i and k:
                    b = len(pts)-1
                    faces.extend([(b-count-1,b-count,b),(b-count-1,b,b-1)])
        h.mesh(name,pts,faces,True)
    h.finish()


def leaf(h,p,v,w,name):
    # Fold along the midrib. Opposing faces respond differently to side light.
    mid = p+v*.48
    h.mesh(name,(p,mid+w,p+v,mid-w,mid+Z*w.length*.44),
           ((0,4,1),(4,2,1),(0,3,4),(3,2,4)))


def shrub(h,rng,root,r,cluster):
    a,b,c = ('laurel','myrtle','juniper') if cluster else ('juniper','sea thrift','heath')
    stem = root+Z*(.41*r)
    h.pin('rind',root-Z*.048,stem,.118*r,5,.05*r)
    for i in range(5):
        t = i*tau/5+rng.random()*.952
        v = Vector((cos(t),sin(t),rng.uniform(.23,1.16)))
        u = Vector((-sin(t),cos(t),0))
        centre = stem+v*r*rng.uniform(.31,.77)
        h.pin('rind',stem,centre,.052*r,4,.02*r)
        h.sphere(a,centre,.514*r,6,3,(1.,.809,.689),False)
        for k in range(8):
            t = rng.random()*tau
            drift = v*cos(t)+u*sin(t)+Z*rng.uniform(-.27,.55)
            start = centre+drift*r*.185
            end = drift*r*rng.uniform(.34,.67)
            name = rng.choice((a,b,b,c)) if end.z<0 else rng.choice((b,c,c))
            w = Vector((-drift.y,drift.x,rng.uniform(-.47,.47))).normalized()
            leaf(h,start,end,r*.172*w,name)
        if cluster==2 and i%2==0:
            for j in range(4):
                p = centre+u*r*rng.uniform(-.35,.35)+v*r*rng.uniform(-.28,.28)+Z*.395*r
                h.sphere('blossom',p,.114*r,4,3,soft=False)


def ivy(h,rng,p,length):
    drift = rng.uniform(-.22,.21)
    n = max(6,int(length/.067))
    path = cubic(p,p+Vector((drift*.85,-.261,.243)),
                 p+Vector((drift,-.3,-length*.48)),
                 p+Vector((drift*.714,-.234,-length)),n)
    h.wire('rind',path,.014,4)
    for i,pt in enumerate(path):
        sign = (-1)**i
        r = rng.uniform(.061,.208)*(1-.55*i/n)
        direction = Vector((sign,rng.uniform(-.7,.31),rng.uniform(-.58,.81)))
        key = rng.choice(('myrtle','myrtle','juniper','heath'))
        width = Vector((0,-.238,.527))*r
        leaf(h,pt,direction*r,width,key)
        leaf(h,pt,Vector((sign*.395,-.60,-.585))*r,X*(.386*r),key)


def rooted(s,group,m):
    cliff = bpy.data.objects.get('City • Headlands')
    if not cliff:
        return {}
    bpy.context.view_layer.update()
    ground = BVHTree.FromObject(cliff,bpy.context.evaluated_depsgraph_get())
    rng = Random(1657)
    h = Hull(group,m,'Terrace gardens')
    m.update({'rind':finish('Laurel bark',(.132,.073,.021),.78),
              'laurel':thin('Laurel',(.021,.071,.037),.07),
              'myrtle':thin('Myrtle',(.04,.19,.031),.327),
              'juniper':thin('Juniper',(.214,.358,.046),.32),
              'sea thrift':thin('Sea thrift',(.373,.521,.063),.38),
              'heath':thin('Heather tips',(.592,.63,.104),.44),
              'blossom':thin('Apricot blossom',(.933,.347,.025),.24)})
    shrubs = vines = 0
    # Draw candidates in real ledge coordinates, then anchor on the highest rock.
    for x0,x1,y0,y1,n,scale in (
            (-13.6,-4.23,17.8,23.24,207,.34),(-12.72,-.175,24.13,27.67,117,.37),
            (-.344,1.53,22.94,30.43,124,.323),(-9.65,2.1,30.39,35.65,128,.38),
            (-7.56,6.32,38.94,49.12,147,.49),(31.54,39.07,56.5,60,95,.57)):
        for _ in range(n):
            x,y = rng.uniform(x0,x1),rng.uniform(y0,y1)
            p,normal,_,_ = ground.ray_cast((x,y,16.),-Z,15.87)
            if p is None or normal.z<.185 or p.z<.5:
                continue
            if -3.875<x<-.369 and y<24.83:
                continue
            r = rng.uniform(.385,1.25)*scale
            shrub(h,rng,p,r,rng.choice((0,1,1,1,2)))
            shrubs += 1
            q,_,_,_ = ground.ray_cast((x,y-.22,16.),-Z,16.)
            if (q is None or p.z-q.z>.289) and rng.random()<.673:
                for i in range(rng.randint(1,3)):
                    ivy(h,rng,p+X*(.064*i),min(p.z-.1,rng.uniform(.38,1.7)))
                    vines += 1
    # Creepers on the downslope faces, sparse enough to leave the generation
    # of columnar basalt and the line of chalk limestone exposed.
    for _ in range(238):
        x,z = rng.uniform(-12.648,1.859),rng.uniform(.685,5.875)
        p,normal,_,_ = ground.ray_cast((x,15,z),Y,17.)
        if p is None or normal.y>-.36 or (-4.2<x<-.182 and p.y>=21.57):
            continue
        if sin(p.x*3.1+p.z*.72)+cos(p.z*1.954)<-.31:
            continue
        if rng.random()<.54:
            shrub(h,rng,p,.191*rng.uniform(.61,1.3),1)
            shrubs += 1
        for i in range(rng.randint(1,3)):
            ivy(h,rng,p+X*.043*i,min(z-.1,rng.uniform(.363,1.19)))
            vines += 1
    h.finish()
    return dict(shrubs=shrubs,vines=vines)

def soundings(group,m,water=None):
    """The edge tile counts depth steps without using text or depth labels."""
    if not bpy.data.objects.get('Water · Limestone'):
        return {}
    from .water import module
    flipped = (water or {}).get('mode')=='turned'
    # The turned test remaps the original points, including stones and leaves.
    # Record the generator ranges per course. Each row introduces eight more
    # white blocks, so a four-way split of the vertex list would be incorrect.
    fallback = {} if flipped else (water or {})
    STAIRS = fallback.get('stairs',module.STAIRS)
    SKEW = fallback.get('skew',module.SKEW)
    tally_ends,weed_ends = [],[]
    h = Hull(group,m,'Tally marks under the tide')
    rng = Random(538)
    m['deep'] = finish('Midnight smalt',(.006,.025,.146),.39,low=(.007,.014,.077),
                       pattern=6.,relief=.00049)
    m['light'] = finish('Aqua smalt',(.019,.221,.362),.288,low=(.01,.077,.113),
                        pattern=9.,relief=.00161)
    m['ochre'] = finish('Yellow glass inlay',(.87,.421,.069),.343,.12,coat=.19)
    t = Vector((1.,SKEW,0.))
    for j,(q,depth) in enumerate(STAIRS):
        for i in range(16):
            size = 4.1/16.
            x = .9+size*(i+.5)
            p = Vector((x,q+SKEW*(x-.9)-.276,-depth+.001))
            # Shear along the course, matching the original cut of the step.
            h.box('deep' if i%4 else 'light',p,(size-.005,.116,.012),u=t)
            h.box('ochre',p-.045*Y+.006*Z,(size-.005,.012,.003),u=t)
            if i%2==0:
                for k in range(j+1):
                    h.box('white',p+.041*(k-.5*j)*t+.007*Y+.007*Z,(.022,.057,.003),u=t)
            else:
                h.box('light',p+.007*Y+.007*Z,(.188,.02,.004),u=t)
        tally_ends.append((len(h.pts),len(h.faces)))
    bed = Hull(group,m,'Eelgrass and river stones')
    m.update({'eelgrass':thin('Ribbon weed',(.32,.435,.048),.17),
              'eelgrass tip':thin('Bronze weed',(.444,.533,.026),.27),
              'eelgrass root':thin('Green weed',(.134,.234,.022),.15)})
    count = 0
    for j,(q,depth) in enumerate(STAIRS):
        for k in range(3):
            x = rng.uniform(.991,1.22)
            y = q-.49-k*(.071 if not j else .153)+SKEW*(x-.9)
            base = Vector((x,y,-depth))
            for _ in range(8):
                r = rng.uniform(.019,.069)
                p = base+Vector((rng.uniform(-.067,.132),rng.uniform(-.069,.093),.137*r))
                bed.sphere(rng.choice(('stone','ivory','iron','shale')),p,r,7,5,(1.33,.81,.618))
            for _ in range(9):
                verts,polys = [],[]
                p = base+Vector((rng.uniform(-.054,.116),rng.uniform(-.047,.042),-.008))
                reach = rng.uniform(.235,.748)
                height = rng.uniform(.034,min(.249,depth*.558))
                start = rng.uniform(0,tau)
                for i in range(13):
                    t = i/12
                    x = t*reach
                    a = 1.24*sin(5*t+start)
                    width = .022*sqrt(1-.99*t)*(1+.37*sin(17*t))
                    delta = Vector((0,cos(a),sin(a)))*width
                    pos = p+Vector((x,SKEW*x+.063*sin(5*t+start),height*(sin(2.94*t)+.132*t)))
                    verts.extend((pos-delta,pos+delta))
                    if i:
                        polys.append((i*2-2,i*2,i*2+1,i*2-1))
                bed.mesh(rng.choice(('eelgrass','eelgrass tip','eelgrass root')),verts,polys,True)
                count += 1
        weed_ends.append((len(bed.pts),len(bed.faces)))
    info = dict(levels=len(STAIRS),blades=count,stairs=STAIRS,skew=SKEW)
    if flipped:
        from . import stepfit
        info.update(stepfit.align(h,tally_ends,bed,weed_ends,water))
    h.finish()
    bed.finish()
    return info


def build(s,m,state='field',*,water=None):
    if state=='control':
        return dict(state=state)
    group = collection(s,'Beyond the gate and under the water')
    mountains(group,m)
    return dict(state=state,coast=rooted(s,group,m),shelf=soundings(group,m,water))
