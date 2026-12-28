"""An opt-in free sheet for the Tide Gate. All lengths are in metres.

Build the dressed cascade first, then call replace(scene, water). Only its
airborne water changes. Omit the call for the original composition.
"""
from bisect import bisect_right
from math import cos, sin, tau, sqrt, pi, hypot
from random import Random

import bpy
from mathutils import Vector

from . import cascade as C
from .joinery import Hull
from .spindrift import tide

_TITLE = 'Spring • '
_AIR = 'entrained_air'
_DOWN = Vector((0, 0, -C.G))
_RIPS = (
    # Cross-stream centre, drift, opening time, closing time, half width.
    (-.67, .105, .457, .774, .053),
    (-.45, -.19, .611, 1.09, .173),
    (-.079, .102, .702, .827, .067),
    ( .188, .071, .835, 1.09, .127),
    ( .318, .172, .506, .670, .043),
    ( .516, -.144, .668, .916, .083),
    ( .51, .254, .828, 1.11, .131),
)


def _clamp(t):
    return min(1., max(0., t))


def _smooth(t):
    t = _clamp(t)
    return t*t*(3-2*t)


def _noise():
    """A small fixed lattice, sampled in the plane of the moving sheet."""
    rand = Random(5186).uniform
    grid = [rand(-1, 1) for _ in range(128*128)]

    def sample(x, y):
        x, y = x+128, y+128
        i, j = int(x), int(y)
        a, b = _smooth(x-i), _smooth(y-j)
        l, r = i%128, (i+1)%128
        k, m = (j%128)*128, ((j+1)%128)*128
        return ((1-b)*((1-a)*grid[k+l]+a*grid[k+r]) +
                b*((1-a)*grid[m+l]+a*grid[m+r]))
    return sample


def _distance(u, t):
    """Signed mask for the outside edge and the irregular tears in the sheet."""
    d = _clamp(t)
    l = .13*_smooth((d-.19)/.56)+d*(.061*sin(31*d)+.042*sin(73*d))
    r = d*(.026+.036*sin(21*d+.45)+.023*sin(51*d-1.6))
    result = min(1+u-max(0., l), 1-u-max(0., r))
    for k, (p, vx, start, end, size) in enumerate(_RIPS):
        if not start < t < end:
            continue
        q = (t-start)/(end-start)
        mid = p + q*vx + .028*sin(21*t+k) + .019*sin(41*t-2*k)
        half = size*sin(pi*q)**.67*(1+.209*cos(39*t+2*k)+.141*sin(73*t-k))
        result = min(result, abs(u-mid)-half)
    return result


def _sample(noise, u, t):
    """Top, outward normal of the mean trajectory, depth and bubble coverage.

    t is elapsed time divided by the nominal flight time. u spans the lip
    from -1 to 1. Transverse folds share their coordinates with aeration.
    """
    g = max(0., t)
    d = _clamp(g)
    x, y, z = C._path(t)
    speed = hypot(C.THROW, 2*C.HEIGHT*g)
    scale = C.THROW/speed
    n = Vector((0, -2*C.HEIGHT*g/speed, scale))

    anchor = _smooth(5*abs(u)+9*min(abs(t), abs(1-t)))
    fold = noise(3.21*u+1.6*t, 4.7*t)*anchor
    shear = u+.098*fold+.041*noise(6*u-2*t, 9.5*t)
    ripple = noise(9.2*shear, 6.1*t+4.4)
    chop = noise(22.7*shear-1.81*t, 15.1*t)
    # The outer flow leaves the lip more slowly. It exposes the flank of
    # the main fall, which bows forward and draws in as it accelerates.
    bow = sin(pi*d)
    x += C.WIDTH*.5*u*(1-.228*d*d) + .126*bow*(1-.68*u*u)
    x += d*(.032*sin(4.2*u+18*t)*anchor+.028*fold)*(.47+bow)
    y += d*(.248*u*u-.14*sin(3.75*u)+.119*fold) - .158*bow
    z += (1-d)*(-.054*u+.01*fold) + .014*bow
    # Corrugations in the free face grow as the liquid core thins.
    p = Vector((x, y, z))+n*anchor*((.023+.061*d)*ripple+(.007+.026*d)*chop)
    depth = (.185-.046*(1-d)*u)*scale*(1+.18*fold+.121*chop)
    edge = 1-_smooth(max(_distance(u,t), 0.)/.074)
    depth *= 1-.36*edge*d

    # Break the highlights both along and across the stream. The mask is
    # attached to the vertices, so it travels through reflections as well.
    diffuse = .57*ripple+.32*chop+.226*noise(5.3*shear-1.62*t, 6.7*t)
    bubbles = (.047 + .848*_smooth((diffuse+.153*d*d+.19*d*edge-.102)/.409)
               + .071*d)
    return p, n, depth, min(.987, bubbles)


def _material(air):
    """A transmitting surface mixed with diffusely scattering patches."""
    mat = C._finish('Spring • Blue core', (.175,.506,.783), .062,
                    grain=19, transmission=.878)
    tree = mat.node_tree
    add, link = tree.nodes.new, tree.links.new
    core = tree.nodes['Principled BSDF']
    out = tree.nodes['Material Output']
    # Preserve the same water interface in the control. Only the bubble
    # contribution to this one surface is disabled.
    if not air:
        return mat
    white = add('ShaderNodeBsdfPrincipled')
    white.location = (70, 962)
    white.inputs['Base Color'].default_value = (.907,.968,1.,1.)
    white.inputs['Transmission Weight'].default_value = .051
    white.inputs['IOR'].default_value = 1.333
    white.inputs['Roughness'].default_value = .239
    link(core.inputs['Normal'].links[0].from_socket, white.inputs['Normal'])
    back = add('ShaderNodeBsdfTranslucent')
    back.location = (120, 1221)
    back.inputs['Color'].default_value = (.822,.961,.985,1)
    bubbly = add('ShaderNodeMixShader')
    bubbly.location = (418, 982)
    bubbly.inputs[0].default_value = .222
    link(white.outputs[0], bubbly.inputs[1])
    link(back.outputs[0], bubbly.inputs[2])
    coverage = add('ShaderNodeAttribute')
    coverage.location = (391, 533)
    coverage.attribute_name = _AIR
    mixed = add('ShaderNodeMixShader')
    mixed.location = (693, 437)
    link(coverage.outputs['Fac'], mixed.inputs[0])
    link(core.outputs[0], mixed.inputs[1])
    link(bubbly.outputs[0], mixed.inputs[2])
    out.location = (937, 437)
    link(mixed.outputs[0], out.inputs[0])
    return mat


def _sheet(group, mat, noise, height):
    """Clip in flow coordinates, join both sides around every broken rim."""
    rows = [-.289,-.22,-.16,-.107,-.063,-.032]+[i/84 for i in range(85)]
    nx = 78
    uv = [(2*i/nx-1, t) for t in rows for i in range(nx+1)]
    sdf = [_distance(*p) for p in uv]
    coords, index, faces, edges = [], {}, [], set()

    def vertex(key, p):
        if key not in index:
            index[key] = len(coords)
            coords.append(p)
        return index[key]

    def crossing(a, b):
        if b < a:
            a, b = b, a
        if not sdf[a] or not sdf[b]:
            k = a if not sdf[a] else b
            return vertex(k, uv[k])
        u, t = uv[a]
        du, dt = uv[b]
        f = max(.085, min(.915, sdf[a]/(sdf[a]-sdf[b])))
        return vertex((a,b), (u+(du-u)*f, t+(dt-t)*f))

    def patch(ids):
        loop = []
        for i, b in enumerate(ids):
            a = ids[i-1]
            if (sdf[a]<0) != (sdf[b]<0):
                loop.append(crossing(a,b))
            if sdf[b]>=0:
                loop.append(vertex(b, uv[b]))
        ring = list(dict.fromkeys(loop))
        if len(ring)<3:
            return
        faces.append(tuple(ring))
        for i, b in enumerate(ring):
            a = ring[i-1]
            if (b,a) in edges:
                edges.remove((b,a))
            else:
                edges.add((a,b))

    for j in range(len(rows)-1):
        for i in range(nx):
            a = j*(nx+1)+i
            b = a+nx+1
            q = (a,b,b+1,a+1)
            if min(sdf[k] for k in q)>=0:
                patch(q)
            elif max(sdf[k] for k in q)>=0:
                patch(q[:3])
                patch((a,b+1,a+1))

    top, underside, mask = [], [], []
    for u,t in coords:
        p, n, depth, air = _sample(noise,u,t)
        q = p-n*depth
        # End below the moving interface and above the shallowest plume
        # vertex at -66 mm. Fit both rims because the receiver has slope.
        blend = _clamp(84*t-83)
        if blend:
            for v in (p,q):
                end = max(-.060,height(v.x,v.y)-.012)
                v.z += blend*(end+C.HEIGHT*(1-t*t)-v.z)
        top.append(p)
        underside.append(q)
        mask.append(air)
    count = len(top)
    opposite = [tuple(v+count for v in reversed(face)) for face in faces]
    sides = [(b,a,a+count,b+count) for a,b in sorted(edges)]
    mesh = bpy.data.meshes.new(_TITLE+'Free sheet')
    mesh.from_pydata(top+underside, [], faces+opposite+sides)
    mesh.materials.append(mat)
    mesh.polygons.foreach_set('use_smooth', [True]*len(mesh.polygons))
    field = mesh.attributes.new(_AIR, 'FLOAT', 'POINT')
    field.data.foreach_set('value', mask+[v*.49 for v in mask])
    mesh.update()
    obj = bpy.data.objects.new(mesh.name, mesh)
    group.objects.link(obj)
    return obj, {
        'frontVertices':count, 'rimEdges':len(edges),
        'minImmersion_m':round(min(height(v.x,v.y)-v.z for j,(_,t) in enumerate(coords)
                                    if t==1. for v in (top[j],underside[j])),6),
        'airMean':round(sum(mask)/count,4),
        'clearFraction':round(sum(a<.20 for a in mask)/count,4),
        'whiteFraction':round(sum(a>.72 for a in mask)/count,4),
    }


def _waterline(scene, water):
    """Sample the inlet's regular top grid locally. Bounds bracket the splash."""
    source = scene.objects.get(water.get('surface','')) if water else None
    if not source:
        return tide(water), {'receiver':'analytic waves' if water else 'mean sea plane'}
    mesh = source.data
    nx = int(mesh.polygons[0].vertices[-1])
    vertices = mesh.vertices
    xs = [vertices[i].co.x for i in range(nx)]
    ys = []
    for i in range(0,len(vertices),nx):
        y = vertices[i].co.y
        if ys and y<=ys[-1]:
            break
        ys.append(y)
        if y>25.:
            break
    if len(ys)<2 or nx<2:
        raise ValueError('The spring needs the regular T3 sea grid')
    stats = {'receiver':source.name, 'maxTriangulationError_m':0.}

    def height(x,y):
        i, j = bisect_right(xs,x)-1, bisect_right(ys,y)-1
        if not (0<=i<nx-1 and 0<=j<len(ys)-1):
            raise ValueError('Spray left the inlet patch')
        a = (x-xs[i])/(xs[i+1]-xs[i])
        b = (y-ys[j])/(ys[j+1]-ys[j])
        p = j*nx+i
        h00,h10,h01,h11 = (vertices[p+k].co.z for k in (0,1,nx,nx+1))
        # Bilinear interpolation differs from either diagonal through the
        # quad by at most one quarter of the mixed second difference.
        stats['maxTriangulationError_m'] = max(stats['maxTriangulationError_m'],
                                               abs(h00+h11-h10-h01)*.25)
        return (1-b)*((1-a)*h00+a*h10)+b*((1-a)*h01+a*h11)
    return height, stats


def _drop(hull, key, p, velocity, r, stretch):
    """Closed, pointed along the velocity. One dot can represent a cluster."""
    r = min(r, max(.0005,(p.z+.059)/(1.094*stretch)))
    axis = velocity.normalized()
    x = axis.orthogonal().normalized()*r
    y = axis.cross(x)
    v = axis*(stretch*r)
    hull.stack(key, [[p+v*z+a*w for a in (x,y,-x,-y)]
                     for z,w in ((-.95,.294),(.12,1),(.89,.361))])


def _flight(p, v, t):
    return p+v*t+_DOWN*(.5*t*t)


def _landing(p, v, height):
    """Intersect the descending limb with the supplied wave at that x and y."""
    t = (v.z+sqrt(max(0.,v.z*v.z+2*C.G*(p.z-height(p.x,p.y)))))/C.G
    for _ in range(4):
        q = _flight(p,v,t)
        t += (q.z-height(q.x,q.y))/max(.1,C.G*t-v.z)
    return t


def _shed(hull, noise, height):
    """Variable-length ridges and ballistic breakaways along the broken rim."""
    rng = Random(26075)
    rand = rng.uniform
    beads, trails = 0, 0
    roots = []
    # Short streaks on the continuous part of the sheet. No separate cords
    # run from the crest to the foot. A few disappear into a tear.
    for i in range(54):
        start = rand(-.032,.812)
        span = rand(.065,.245) * (1.-.34*start)
        u0 = rand(-.936,.945)
        lean = rand(-.16,.116)
        radius = rand(.011,.033)
        path, radii = [], []
        for j in range(10):
            q = j/9
            u, t = u0+lean*q+.018*sin(6*q+i), start+span*q
            if _distance(u,t)<.002:
                break
            p,n,_,_ = _sample(noise,u,t)
            path.append(p+n*(.009+.039*q*q))
            radii.append(radius*(.106+.86*sin(pi*q)**.67)*rand(.57,1.51))
        if len(path)>3:
            hull.wire('fizz' if i%4 else 'rime', path, radii, sides=5)
            roots.append((path[-1],t,lean))
            trails += 1

    # Fragments depart from one of the slit rims or the outside edge.
    for i in range(49):
        if i<26:
            sign = 1 if i%2 else -1
            t = rand(.125,.849)
            u = sign*(1.-rand(.006,.057))
        else:
            c,dx,a,b,r = rng.choice(_RIPS)
            sign = rng.choice((-1,1))
            q = rand(.08,.81)
            t = min(.91,a+q*(b-a))
            u = c+q*dx+sign*r*sin(pi*q)**.67
        # Snap the emission point to the surviving liquid, away from a slit.
        for _ in range(18):
            if _distance(u,t)>=.009:
                break
            u += -.019 if u>.78 else (.019 if u<-.78 else sign*.019)
        if _distance(u,t)>=0:
            roots.append((_sample(noise,u,t)[0],t,sign*rand(.39,1.)))

    for i,(p,t,lean) in enumerate(roots):
        v = Vector((C.DRIFT/C.FLIGHT + 1.16*lean + rand(-.28,.29),
                    -C.THROW/C.FLIGHT - rand(.187,1.03),
                    -C.G*C.FLIGHT*max(t,0)+rand(-.317,.483)))
        duration = min(rand(.049,.238), .936*_landing(p,v,height))
        if duration<=.009:
            continue
        if i%3==0:
            path = [_flight(p,v,duration*j*.082) for j in range(7)]
            base = rand(.014,.032)
            radii = [base*k*rand(.65,1.29) for k in (.62,1,.69,.83,.44,.53,.27)]
            hull.wire('fizz' if i%2 else 'spume',path,radii,sides=5)
            trails += 1
        count = rng.randint(3,8)
        scale = rand(.012,.036)
        for j in range(count):
            dt = duration*(j+rand(.073,.893))/count
            launch = v+Vector((rand(-.324,.335),rand(-.16,.08),rand(-.19,.28)))
            q = _flight(p,launch,dt)
            if q.z<height(q.x,q.y):
                continue
            r = scale*rand(.42,1.17)*(1-.476*dt/duration)
            _drop(hull,'spume' if j%4 else 'rime',q,launch+_DOWN*dt,r,rand(1.21,2.38))
            beads += 1
    return {'shedDrops':beads,'shortRidges':trails}


def _rebound(hull,height):
    """Ejected sheets turn into droplets before their ballistic apices."""
    rng = Random(84127)
    rand = rng.uniform
    px,py,_ = C.IMPACT
    drops, worst, high = 0, 0., 0.
    # A stronger tongue rebounds out to the left bank. The lip by the ferry
    # stays low enough for the fine silhouette of the bow and runners.
    for i in range(25):
        if i<8:
            x,y = px+rand(-.828,-.535), py+rand(-.066,.139)
            vx, vz = rand(-2.51,-1.34), rand(3.21,4.92)
        else:
            x,y = px+rand(-.756,.78), py+rand(-.227,.083)
            vx = .759*(x-px)+rand(-1.26,.775)
            vz = rand(1.61,3.83)
        origin = Vector((x,y,height(x,y)))
        vy = rand(-1.616,.373)
        v = Vector((vx,vy,vz))
        cross = Vector((-vy,vx,0)).normalized()
        duration = rand(.23,.52)*vz/C.G
        radius = rand(.048,.131)
        # Broad at the base with a scalloped edge that lifts away in
        # separate directions. Unequal heights keep the front irregular.
        normal = v.cross(cross).normalized()
        sections = []
        for j in range(8):
            f = j/7
            t = -.041/vz+(duration+.041/vz)*f
            p = _flight(origin,v,t)+cross*(.039*sin(5*f+i))
            width = radius*(1.046-.57*f+.29*sin(5*f+2*i))
            depth = radius*(.489-.32*f)
            ring = [p+width*cos(a)*cross+depth*sin(a)*normal
                    for a in (k*tau/8 for k in range(8))]
            for q in ring:
                if j==0:
                    q.z = max(-.06,height(q.x,q.y)-.011)
                elif j<3:
                    q.z = max(q.z,height(q.x,q.y))
            sections.append(ring)
        hull.stack('fizz' if i%3 else 'rime',sections)
        for j in range(rng.randint(17,29)):
            w = v+Vector((rand(-.397,.419),rand(-.452,.39),rand(-.702,.659)))
            end = _landing(origin,w,height)
            hit = _flight(origin,w,end)
            if not (-3.944<hit.x<.565 and 17.476<hit.y<20.068):
                continue
            worst = max(worst,abs(hit.z-height(hit.x,hit.y)))
            t = end*rand(.058,.992)
            p = _flight(origin,w,t)
            high = max(high,p.z)
            r = (.008+.027*rng.random()**1.95)*(1.24-.62*t/end)
            _drop(hull,'spume' if j%4 else 'fizz',p,w+_DOWN*t,r,rand(1.,1.54))
            drops += 1
    return {'fans':25,'reboundDrops':drops,'highestRebound_m':round(high,4),
            'maxLandingError_m':round(worst,8)}


def _pieces(group):
    """Recognise the model-6b batches before making changes.

    Their air and surface geometry share two meshes. The 95 shoreline
    clumps have twelve-sided end caps. The 63 old airborne filaments end
    in pentagons before the first of the 39 hexagonal downstream arcs.
    """
    prefix = C.PREFIX
    body = group.objects[prefix+'Falling tongues']
    churn = group.objects[prefix+'Aeration, roller and rebound']
    drops = group.objects[prefix+'Falling and rebounding droplets']
    lace = group.objects['T0 · Spring lace']

    def caps(obj,n,expected):
        polys = [p for p in obj.data.polygons if len(p.vertices)==n]
        if len(polys)!=2*expected:
            raise ValueError(f'Unexpected spring mesh layout in {obj.name!r}')
        return polys

    shore = caps(churn,12,95)
    split = max(caps(lace,5,63)[-1].vertices)+1
    arcs = caps(lace,6,39)
    if min(arcs[0].vertices)<split:
        raise ValueError('Surface arcs and falling filaments overlap')
    keep = ((churn,min(shore[0].vertices),max(shore[-1].vertices)+1,'Waterline foam'),
            (lace,split,len(lace.data.vertices),'Outgoing foam arcs'))
    return (body,churn,drops,lace), keep


def _keep(group,src,lo,hi,name):
    """Keep the original coordinates, material slots and triangle winding."""
    mesh = src.data
    out = bpy.data.meshes.new(_TITLE+name)
    verts = [mesh.vertices[i].co[:] for i in range(lo,hi)]
    polys = [p for p in mesh.polygons if lo<=p.vertices[0]<hi]
    faces = [tuple(i-lo for i in p.vertices) for p in polys]
    if any(v<0 or v>=len(verts) for f in faces for v in f):
        raise ValueError('A surface polygon crosses the expected component boundary')
    out.from_pydata(verts,[],faces)
    for mat in mesh.materials:
        out.materials.append(mat)
    out.polygons.foreach_set('use_smooth',[p.use_smooth for p in polys])
    out.polygons.foreach_set('material_index',[p.material_index for p in polys])
    out.update()
    obj = bpy.data.objects.new(out.name,out)
    obj.matrix_world = src.matrix_world
    group.objects.link(obj)
    return obj


def replace(scene, water=None, *, state='field'):
    """Install the airborne spring over a dressed field spillway, once.

    The optional control suppresses aeration shading on the main sheet.
    It keeps the same spray, water, foam, geometry and lighting.
    """
    if state not in ('control','field'):
        raise ValueError(f'Unknown spring state {state!r}')
    base = scene.collection.children[C.PREFIX+'Spillway']
    old, keep = _pieces(base)
    if any(ob.hide_render or ob.hide_viewport for ob in old):
        raise ValueError('Install the spring once, immediately after the dressed field cascade')
    level, stats = _waterline(scene,water)
    noise = _noise()
    group = bpy.data.collections.new(_TITLE+'Broken sheet')
    scene.collection.children.link(group)
    kept = [_keep(group,*part) for part in keep]
    sheet, body = _sheet(group,_material(state=='field'),noise,level)
    materials = {
        'spume':C._finish('Spring • Beads',(.966,.988,1.),.207,transmission=.079,scatter=.27),
        'fizz':C._finish('Spring • White water',(.83,.938,1.),.224,transmission=.149,scatter=.23),
        'rime':C._finish('Spring • Clear rim',(.283,.643,.87),.096,transmission=.71,scatter=.086),
    }
    fine = Hull(group,materials,'Spring • Breaking rims')
    jets = Hull(group,materials,'Spring • Rebound')
    air = _shed(fine,noise,level)
    plunge = _rebound(jets,level)
    added = [sheet,fine.finish(),jets.finish()]
    for ob in old:
        ob.hide_render = True
        ob.hide_viewport = True

    def extent(objs,extreme):
        return [round(extreme(v.co[i] for obj in objs for v in obj.data.vertices),4)
                for i in range(3)]

    return {'state':state, 'collection':group.name, 'lights':0,
            'lip_m':list(C.LIP),'impact_m':list(C.IMPACT),'flight_s':round(C.FLIGHT,6),
            'newAirBounds_m':[extent(added,min),extent(added,max)],
            'airFaces':sum(len(obj.data.polygons) for obj in added),
            'keptWaterlineFaces':sum(len(obj.data.polygons) for obj in kept),
            'airObjects':[obj.name for obj in added], 'keptObjects':[obj.name for obj in kept],
            'hiddenObjects':[obj.name for obj in old], **body, **stats, **air, **plunge}

