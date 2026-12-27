"""Second forming die. Sampling is independent of every material recipe."""
from math import cos, sin, hypot, radians, pi, tau


# Setbacks along each adjacent face, in mm. Keep the unrounded bearing lands.
_EDGES = {
    'foot': (.215, {1,2,3,4,5,6,7,8,9,10,11,12,13,14,15,16,17,20,21,22,23,24,25,26}),
    'pivot.boss': (.043, {1,2,3,4,5,6,7,8,9,10,11,12}),
    'pivot.wheel': (.166, set(range(1,10))),
    'pivot.cheek': (.43, {1,2}),
    'pivot.plate': (.13, {1,2}),
    'pivot.welt': (.085, {1,2}),
    'socket': (.16, {1,2,3,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21}),
    'neck.union': (.14, {1,2,3,4,5,6,7}),
    'socket.gland': (.16, {1,2,3,4,5}),
    'stem.gland': (.19,{1,2,3,4,5}),
    'switch.bezel': (.118,{1,2,3,4,5}),
    'switch.button': (.17,{1,2,3,4}),
    'balance.weight': (.38,set(range(1,15))),
    'balance.finial': (.18,{1,2,3,4}),
}


def finish_edges(key,profile,density):
    """Quadratic eased corners tangent to both adjoining straight segments.

    Sample the same quadratic at 2 or 6 intervals. Split the material run
    half way round, so both versions have the same finish boundaries.
    """
    if key not in _EDGES:
        return profile
    setback, selected = _EDGES[key]
    result = []
    steps = 6 if density==2 else 2
    for i, row in enumerate(profile):
        if i not in selected:
            result.append(row)
            continue
        def step(neighbour):
            dh, dr = neighbour[0]-row[0], neighbour[1]-row[1]
            amount = min(setback/hypot(dh,dr), .35)
            return dh*amount, dr*amount
        h0,r0 = step(profile[i-1])
        h1,r1 = step(profile[i+1])
        for j in range(steps+1):
            t = j/steps
            material = (profile[i-1] if j < steps//2 else row)[2:]
            result.append((row[0]+(1-t)**2*h0+t*t*h1,
                           row[1]+(1-t)**2*r0+t*t*r1,*material))
    return result


def _shoulder(outer, divisions):
    """C1 cubic meridian through the original tooling dimensions.

    Offset the return 0.8 along the nominal meridian normal. Carry the
    same pressed ribs through both faces. Station 5 is the 22.5 mm crest.
    """
    stations = [(2.35,50.38)] + outer + [(35.5,14.4)]
    for j in range(len(outer)-1):
        left, (h,r), (k,s), right = stations[j:j+4]
        m0 = (s-left[1])/(k-left[0])
        m1 = (right[1]-r)/(right[0]-h)
        a = m0*(k-h)
        b = 3*(s-r)-2*a-m1*(k-h)
        c = 2*(r-s)+a+m1*(k-h)
        for i in range(divisions+int(j==9)):
            t = i/divisions
            slope = (a+2*b*t+3*c*t*t)/(k-h)
            yield (h+(k-h)*t, r+(a+(b+c*t)*t)*t,
                   slope, .36*sin((j+t)*pi/10)**2)


def shell(shop,p,n,outer):
    """One continuous shell from the tooling seat to the hollow turned edge."""
    fine = shop.density == 2
    per_side = 576 if fine else 288
    profile, ribs = [], {}
    def row(h,r,slot='bright',rib=0):
        if rib:
            ribs[len(profile)] = rib
        profile.append((h,r,slot))
    # Traverse the free end of the outward curl, follow its inner bore,
    # then the skirt, crown and reverse, returning via the large radius.
    # Split the arcs at all four extrema shared by both samplings.
    arc = []
    for lo,hi in ((-180,-90),(-90,0),(0,60)):
        steps = (12 if fine else 3) if hi-lo==90 else (8 if fine else 2)
        arc += [radians(lo+(hi-lo)*i/steps) for i in range(steps)]
    arc.append(radians(60))
    for a in reversed(arc):
        row(-7.25+.85*sin(a),52.57+.85*cos(a))
    row(-6.76,51.74)
    row(-6.14,51.93)
    row(-5.65,52.2,'oxide')
    row(-5.35,52.29,'oxide')
    if shop.m.get('raised_rails'):
        from .glaze import border
        border(row,shop.m.get('pooled',False))
    else:
        row(-5.12,52.28)
        row(-4.81,52.2025,'ink')
        row(1.61,50.5975)
        row(2.09,50.48,'oxide')
    row(2.35,50.38,'shade')
    body = list(_shoulder(outer,4 if fine else 1))
    for h,r,slope,rib in body:
        row(h,r,'shade',rib)
    # Thickened annulus clamped between socket cap and retaining ring.
    row(35.28,15.46)
    row(35.5,14.4)
    row(35.5,10.15)
    row(33.85,10.15)
    row(33.85,14.05,'return')
    row(33.94,15.15,'return')
    for h,r,slope,rib in reversed(body):
        d = .8 / hypot(slope,1)
        # Leave the room's original warm inner crown around the socket.
        # The lower reflector receives an independently coloured enamel.
        row(h+slope*d,r-d,'return' if h>28.2 else 'lining',rib)
    row(1.84,49.65,'lining')
    row(-4.99,51.42,'lining')
    row(-5.32,51.41,'lining')
    row(-5.76,51.23,'lining')
    row(-6.32,51.02,'return')
    row(-6.82,50.93)
    for a in arc:
        row(-7.25+1.65*sin(a),52.57+1.65*cos(a))
    shop.lathe('shade',p,n,profile,'bright',count=per_side,hole=True,
               name='Spun shade',flute=lambda i,a:ribs.get(i,0)*(cos(24*a)-.4))


def diffuser(shop,p,n,alpha):
    """Two closed, concentric solids in the same part. Retain the host emitter.

    The emitting core sits 0.18 mm below the frosted envelope. The outer
    latitude meets the offset glass neck exactly at z=11.6 in either mesh.
    """
    fine = shop.density == 2
    count,steps = (192,80) if fine else (96,40)
    v,faces = [],[]
    for radius in (13.82,14):
        begin = len(v)
        for j in range(1,steps+1):
            t=(pi/2+alpha)*j/steps
            r,h = radius*sin(t),-radius*cos(t)
            v.extend((r*cos(tau*i/count),r*sin(tau*i/count),h) for i in range(count))
            if j>1:
                b = len(v)-count
                for i in range(count):
                    k = (i+1)%count
                    faces.append((b-count+i,b-count+k,b+k,b+i))
        faces.extend((tuple(reversed(range(begin,begin+count))),tuple(range(len(v)-count,len(v)))))
    obj=shop.shape('bulb',p,n,v,faces,'bulb',name='Frosted bulb')
    obj.data.materials.append(shop.m['diffuser'])
    half=len(faces)//2
    obj.data.polygons.foreach_set('material_index',[0]*half+[1]*half)
