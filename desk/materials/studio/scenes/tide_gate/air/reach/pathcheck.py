"""Non-rendering sightline, hull-mask and optical-depth checks on the assembled inlet."""
from argparse import ArgumentParser
from collections import Counter
import json
from itertools import groupby
from math import acos, ceil, cos, degrees, exp, hypot, radians
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from harbour import freeze, assemble, LOCK, HERE, load_wind


def mesh_value(obj, index):
    return obj.data.materials[obj.data.polygons[index].material_index].name


def surface(shells, origin, ray, limit=900.):
    """Nearest surface, skipping pure medium boxes. Treat glass as a surface."""
    who, face = None, None
    for name, inv, bvh in shells:
        direction = inv.to_3x3()@ray
        length = direction.length
        hit, _, i, d = bvh.ray_cast(inv@origin, direction.normalized(), limit*length)
        if hit is not None:
            who, face, limit = name, i, d/length
    return who, face, limit


def hull_mask(s, shells, eye, camera_ray, rays, width=1536):
    """Require the centre and four inset corners to hit the dark enamel."""
    boat = [q for q in shells if q[0].startswith('Tide Ferry')]
    keep = ('Midnight vitreous enamel', 'Keel blue')
    runs = []
    total = 0
    for y in range(500,566):
        xs = []
        for x in range(742,1056):
            for ox,oy in ((.5,.5),(.2,.2),(.8,.2),(.8,.8),(.2,.8)):
                who,i,_ = surface(boat,eye,camera_ray(x+ox,y+oy))
                if not who or not who.endswith('Enamel and gold') or not mesh_value(s.objects[who],i).endswith(keep):
                    break
            else:
                # Check that the host didn't place a nearer opaque prop.
                direction = camera_ray(x+.5,y+.5)
                hit,_,t = surface(shells,eye,direction)
                if hit==who:
                    xs.append(x)
                    rays[f'enamel-{x}-{y}'] = (tuple(eye),tuple(eye+t*direction))
        total += len(xs)
        for _, row in groupby(enumerate(xs), lambda q:q[1]-q[0]):
            values = [x for i,x in row]
            runs.append([y,values[0],values[-1]+1])
    print('Hull mask',total,'pixels')
    assert total>100
    return dict(pixels=total, gateWidth=width, scanlines=runs)


def hull_paths(rays,fine,baseline=None):
    """Keep the original height calibration distinct from nearby dark enamel."""
    names = [name for name in rays if name.startswith('enamel-')]
    def summary(a):
        x=np.array(a)
        return dict(n=len(x),mean=float(x.mean()),percentiles=np.percentile(x,[0,10,50,90,100]).tolist())
    report={'measuredField':summary([fine[k]['T'] for k in names]),
            'banks':dict(Counter(name for k in names for name in fine[k]['banks']))}
    if not baseline:
        return report
    labels = ['hull','hullEnamel','cabin']
    # Exact chord integral of sigma*(1-r^2)^2 through the smooth ellipsoid.
    # The density is zero outside. Clip both endpoints to the camera segment.
    def calculate(low):
        b = baseline._banks(low=low,focused=True)[0]
        assert b.name=='Skimming drift' and not b.texture
        start,stop = np.asarray([rays[k] for k in names+labels]).transpose(1,0,2)
        length = np.linalg.norm(stop-start,axis=1)
        offset = (start-b.centre)/b.radii
        d = (stop-start)/length[:,None]/b.radii
        rate = np.linalg.norm(d,axis=1)
        closest = -np.sum(offset*d,axis=1)/(rate*rate)
        peak = np.maximum(0,1-np.sum((offset+closest[:,None]*d)**2,axis=1))
        radius = np.sqrt(peak)
        def primitive(x):
            u = np.clip((x-closest)*rate,-radius,radius)
            return (peak**2*u-2/3*peak*u**3+.2*u**5)*b.extinction/rate
        tau = primitive(length)-primitive(0)
        ts = np.exp(-tau)
        row = dict(height_m=b.centre[2],driftOnly=summary(ts[:-len(labels)]),
                   probes=dict(zip(labels,ts[-len(labels):].tolist())))
        if low:
            exact = np.array([exp(-fine[k]['banks'].get('T1 · Skimming drift',0.))
                              for k in names+labels])
            row['maxErrorVsGraph']=float(np.max(abs(exact-ts)))
            assert row['maxErrorVsGraph']<1.e-5
        return row
    report['high']=calculate(False)
    report['low']=calculate(True)
    return report


def coverage(s, shells, eye, camera_ray, rays):
    """Resolve the actual struts and band edges at subpixel scale."""
    spec = json.loads((HERE/'windows.json').read_text(encoding='utf-8'))
    buoy = [q for q in shells if q[0]=='T0 · Mooring lights']
    assert len(buoy)==1
    result = {}
    for scale in (1,4):
        bands = {}
        for i,(x,y) in enumerate(spec['buoys']):
            if scale==4 and i==0:
                continue
            for label in ('white','blue'):
                z,r = spec['stripes'][label]
                d,h = y-r+3.4,z-1.64
                ppm = 1536*scale*32/36/(d+.012*h)
                u = 768*scale+ppm*hypot(1,.012)*x
                v = 432*scale+ppm*(.012*d-h)
                dx = spec['stripes']['halfWidth']*ppm
                dy = spec['stripes']['halfHeight']*ppm
                box = [ceil(q-.5) for q in (u-dx,v-dy,u+dx,v+dy)]
                material, front, exterior, foreground = Counter(), Counter(), Counter(), Counter()
                footprint = []
                # Centre rays address individual pixels for the attenuation
                # test. Subpixel probes below separately check the edges.
                for j in range(box[1],box[3]):
                    for k in range(box[0],box[2]):
                        d = camera_ray((k+.5)/scale,(j+.5)/scale)
                        name,idx,t = surface(shells,eye,d)
                        front[mesh_value(s.objects[name],idx) if name else 'miss'] += 1
                        key = f'pixel-{scale}-{i+1}-{label}-{j}-{k}'
                        rays[key] = (tuple(eye),tuple(eye+t*d))
                        footprint.append(key)
                # Check the immediate one-pixel ring around the far samples
                # as a sensitivity probe. It is not a reconstruction kernel.
                a = int(i==2)
                for j in range(4*(box[1]-a),4*(box[3]+a)):
                    for k in range(4*(box[0]-a),4*(box[2]+a)):
                        ray = camera_ray((k+.5)/(4*scale),(j+.5)/(4*scale))
                        name,idx,_ = surface(buoy,eye,ray)
                        paint = mesh_value(s.objects[name],idx) if name else 'miss'
                        if 4*box[1]<=j<4*box[3] and 4*box[0]<=k<4*box[2]:
                            material[paint] += 1
                            if i==2:
                                host,face,_ = surface(shells,eye,ray)
                                foreground[mesh_value(s.objects[host],face) if host else 'miss'] += 1
                        else:
                            exterior[paint] += 1
                bands[f'buoy{i+1}-{label}'] = dict(box=box,subpixels=dict(material),
                    firstContact=dict(front),firstSubpixels=dict(foreground),
                    adjacentBuoySubpixels=dict(exterior),footprint=footprint)
        result[str(1536*scale)] = bands
    return result


def through_cone(eye,lamp,axis,direction,t,limit):
    """Is any point on the visible segment inside a point spot?"""
    origin = eye-lamp
    a,c = origin.dot(axis),origin.length_squared
    b,d = direction.dot(axis),origin.dot(direction)
    def cosine(T):
        return (a+b*T)/max(1.e-9,c+T*(2*d+T))**.5
    critical = (b*c-a*d)/(a-b*d) if abs(a-b*d)>1.e-9 else 0
    return max(cosine(0),cosine(t),cosine(min(t,max(critical,0))))>=limit,cosine(t)


def water_masks(shells,eye,camera_ray,lamp,axis,half_angle,water):
    """A wider direct-lit core and neighbouring unlit water on the same rows."""
    spec = {k:dict(pixels=0,scanlines=[]) for k in ('waterCore','waterOutside')}
    for y in range(485,503):
        row = {k:[] for k in spec}
        for x in range(1180,1510):
            direction = camera_ray(x+.5,y+.5)
            name,idx,t = surface(shells,eye,direction)
            if name!=water:
                continue
            visible,c = through_cone(eye,lamp,axis,direction,t,cos(radians(half_angle)))
            ratio = degrees(acos(max(-1.,min(c,1.))))/half_angle
            if ratio<=.7:
                to = eye+t*direction-lamp
                block,_,_ = surface(shells,lamp,to.normalized(),to.length-.015)
                if not block:
                    row['waterCore'].append(x)
            elif 1.3<=ratio<=1.9 and not visible:
                row['waterOutside'].append(x)
        if all(row.values()):
            for name,xs in row.items():
                spec[name]['pixels'] += len(xs)
                for _,segment in groupby(enumerate(xs),lambda q:q[1]-q[0]):
                    line = [x for i,x in segment]
                    spec[name]['scanlines'].append([y,line[0],line[-1]+1])
    assert min(q['pixels'] for q in spec.values())>50
    print('Water masks',{k:q['pixels'] for k,q in spec.items()})
    return spec


def cone_on_stripes(patches,rays,lamp,axis,half_angle,shells):
    """Distinguish a lit buoy from a visible ray cutting the throw en route."""
    limit=cos(radians(half_angle))
    for spec in patches.values():
        for band in spec.values():
            crossings = 0
            contacts,angles,chords,clear = [],[],[],0
            for name in band['footprint']:
                eye,end=map(Vector,rays[name])
                direction = end-eye
                v=direction.normalized()
                length=direction.length
                hit,c=through_cone(eye,lamp,axis,v,length,limit)
                crossings += int(hit)
                contacts.append(degrees(acos(max(-1.,min(c,1.)))))
                if not hit:
                    continue
                # Intersect this sightline with the nominal cone analytically.
                u=eye-lamp
                a,b,c,d=u.dot(axis),v.dot(axis),u.dot(u),u.dot(v)
                k=limit**2
                aa,bb,cc=b*b-k, a*b-k*d, a*a-k*c
                root=(bb*bb-aa*cc)**.5
                t0,t1 = sorted(((-bb-root)/aa,(-bb+root)/aa))
                lo,hi=max(0.,t0),min(length,t1)
                assert hi>lo and min(a+b*lo,a+b*hi)>0
                rays['cone-'+name]=(tuple(eye+lo*v),tuple(eye+hi*v))
                chords.append(hi-lo)
                mid=(b*c-a*d)/(a-b*d)
                to=eye+min(hi,max(lo,mid))*v-lamp
                angles.append(degrees(acos(max(-1.,min(to.normalized().dot(axis),1.)))))
                obstacle,_,_=surface(shells,lamp,to.normalized(),to.length-.015)
                clear+=int(obstacle is None)
            band['cone']=dict(pixels=len(contacts),halfAngle=half_angle,
                              onSightline=crossings,onReceiver=sum(x<=half_angle for x in contacts),
                              receiverAngle=[min(contacts),max(contacts)])
            if angles:
                band['cone'].update(bestAngle=[min(angles),max(angles)],clearToBestAngle=clear,
                                    length_m=[min(chords),max(chords)],meanTau={})


def witnesses(s, shells, eye, camera_ray, lamp, axis, degrees, rays):
    """Trace selected pixels through the spot cone to the first solid.

    The extrema of cos(theta) = (a+b*t)/sqrt(c+2*d*t+t*t) along a
    normalized eye ray have at most one stationary point. This treats
    the finite spot as a point and ignores blend, penumbra and material.
    """
    spec = json.loads((HERE/'windows.json').read_text(encoding='utf-8'))
    limit = cos(radians(.5*degrees))
    result = {}
    for k,(x0,y0,x1,y1) in spec['areas'].items():
        count = on_axis = inside = 0
        interval = 1 if k in ('waterAxis','waterHit','darkWater','outerWater','nearRock','rockWater') else 2
        patches = Counter()
        for y in range(y0,y1,interval):
            for x in range(x0,x1,interval):
                direction = camera_ray(x+.5,y+.5)
                name,index,t = surface(shells,eye,direction)
                material = mesh_value(s.objects[name],index) if name else 'clear'
                patches[material]+=1
                count+=1
                inside_ray,c = through_cone(eye,lamp,axis,direction,t,limit)
                if inside_ray:
                    inside+=1
                if name and c>=limit:
                    on_axis+=1
        centre = camera_ray(.5*(x0+x1),.5*(y0+y1))
        name,idx,t = surface(shells,eye,centre)
        point = eye+t*centre
        rays['view-'+k] = (tuple(eye),tuple(point))
        result[k] = dict(n=count,stride=interval,coneOnSightline=inside,receiverInCone=on_axis,
                         object=name,centre=tuple(point),materials=dict(patches))
    return result


def density_graph(material, origin=None, radii=None):
    """Copy the upstream density graph onto a world-space point mesh on CPU.

    T1 uses Position, Vector Math, Noise and scalar Math. Frozen T2 adds
    object coordinates and T0 outer air uses a smooth Map Range.
    """
    nodes = material.node_tree.nodes
    src = next(n for n in nodes if n.type=='VOLUME_SCATTER')
    g = bpy.data.node_groups.new('T1 · Optical sampler','GeometryNodeTree')
    g.interface.new_socket(name='Geometry', in_out='INPUT', socket_type='NodeSocketGeometry')
    g.interface.new_socket(name='Geometry', in_out='OUTPUT', socket_type='NodeSocketGeometry')
    begin = g.nodes.new('NodeGroupInput')
    end = g.nodes.new('NodeGroupOutput')
    store = g.nodes.new('GeometryNodeStoreNamedAttribute')
    store.data_type, store.domain = 'FLOAT','POINT'
    store.inputs['Name'].default_value = 'sigma_t'
    g.links.new(begin.outputs[0], store.inputs['Geometry'])
    g.links.new(store.outputs['Geometry'], end.inputs[0])
    known = {}
    def copy_output(link):
        old = link.from_node
        if old.type=='TEX_COORD':
            assert link.from_socket.name=='Object' and origin is not None
            p = g.nodes.new('GeometryNodeInputPosition')
            vector = p.outputs['Position']
            for operation,constant in (('SUBTRACT',origin),('DIVIDE',radii)):
                xyz = g.nodes.new('ShaderNodeVectorMath')
                xyz.operation = operation
                g.links.new(vector,xyz.inputs[0])
                xyz.inputs[1].default_value = tuple(constant)
                vector = xyz.outputs[0]
            return vector
        if old not in known:
            if old.type == 'NEW_GEOMETRY':
                assert link.from_socket.name == 'Position'
                known[old] = g.nodes.new('GeometryNodeInputPosition')
            else:
                assert old.type in ('MATH','VECT_MATH','TEX_NOISE','MAP_RANGE'),old.type
                new = known[old] = g.nodes.new(old.bl_idname)
                for attr in ('operation','use_clamp','noise_dimensions','noise_type','normalize',
                             'interpolation_type','clamp'):
                    if hasattr(old,attr):
                        setattr(new,attr,getattr(old,attr))
                for i,socket in enumerate(old.inputs):
                    if socket.is_linked:
                        g.links.new(copy_output(socket.links[0]),new.inputs[i])
                    elif socket.enabled and hasattr(socket,'default_value'):
                        new.inputs[i].default_value = socket.default_value
        return known[old].outputs[link.from_socket.name]
    g.links.new(copy_output(src.inputs['Density'].links[0]),store.inputs['Value'])
    return g


def values(s, material, points, origin=None, radii=None):
    mesh = bpy.data.meshes.new('T1 · CPU samples')
    mesh.vertices.add(len(points))
    mesh.vertices.foreach_set('co',np.asarray(points,dtype=np.float32).reshape(-1))
    mesh.update()
    probe = bpy.data.objects.new('T1 · CPU samples',mesh)
    s.collection.objects.link(probe)
    mod = probe.modifiers.new('T1 · Probe','NODES')
    group = density_graph(material,origin,radii)
    mod.node_group = group
    deps = bpy.context.evaluated_depsgraph_get()
    data = probe.evaluated_get(deps).data
    result = np.zeros(len(points),dtype=np.float32)
    data.attributes['sigma_t'].data.foreach_get('value',result)
    assert np.isfinite(result).all() and result.min() >= 0
    bpy.data.objects.remove(probe,do_unlink=True)
    bpy.data.meshes.remove(mesh)
    bpy.data.node_groups.remove(group)
    return result


def transmission(s, objs, rays, dx):
    """Clip each sightline to each box. Integrate along the entire chord."""
    tau = {key:{} for key in rays}
    for obj in objs:
        assert not any(obj.rotation_euler)
        vertices = np.array([v.co[:] for v in obj.data.vertices])*np.array(obj.scale)+np.array(obj.location)
        lo,hi = vertices.min(axis=0),vertices.max(axis=0)
        p,r = .5*(lo+hi),.5*(hi-lo)
        xyz, bounds = [], []
        for key,(a,b) in rays.items():
            a,b = np.array(a),np.array(b)
            length = np.linalg.norm(b-a)
            d = (b-a)/length
            k = np.where(np.abs(d)<1.e-10,1.e-10,d)
            lower,upper = (p-r-a)/k,(p+r-a)/k
            near = max(0.,np.minimum(lower,upper).max())
            far = min(length,np.maximum(lower,upper).min())
            if far <= near:
                continue
            n = int(ceil((far-near)/dx))
            step = (far-near)/n
            xyz.append(a+((np.arange(n)+.5)*step+near)[:,None]*d)
            bounds.append((key,n,step))
        if not xyz:
            continue
        # Bound mesh allocation independently of the number of unobscured
        # solar samples or of the length of a cloud chord.
        block = []
        samples = []
        count = 0
        for points in xyz:
            block.append(points)
            count += len(points)
            if count>=900000:
                samples.append(values(s,obj.active_material,np.concatenate(block),p,r))
                block.clear()
                count = 0
        if block:
            samples.append(values(s,obj.active_material,np.concatenate(block),p,r))
        sigmas = np.concatenate(samples)
        index = 0
        for key,n,step in bounds:
            depth = float(sigmas[index:index+n].sum(dtype=np.float64)*step)
            if depth>1.e-10:
                tau[key][obj.name] = depth
            index += n
    return {k:dict(banks=v,tau=sum(v.values()),T=exp(-sum(v.values()))) for k,v in tau.items()}


def directional_checks(rays, data, objects, sources):
    """HG diagnostic for a collimated source. No visibility assumption."""
    ps = {}
    for ob in objects:
        sc = next(n for n in ob.active_material.node_tree.nodes if n.type=='VOLUME_SCATTER')
        ps[ob.name] = sc.inputs['Anisotropy'].default_value
    result = {}
    for key in ('hull','hullEnamel','cabin','buoy1-white','buoy2-white','buoy3-white','shaftView','gate'):
        start,stop = rays[key]
        direction = (Vector(stop)-Vector(start)).normalized()
        tests = {}
        for label,source in sources.items():
            if label=='Beam' and key!='shaftView':
                continue
            mu = min(1.,max(-1.,direction.dot(source)))
            relative = {name:(1-g*g)/(1+g*g-2*g*mu)**1.5
                        for name,g in ps.items() if name in data[key]['banks']}
            tests[label] = dict(angle=degrees(acos(mu)),relativeToIsotropic=relative)
        result[key] = tests
    return result


def sunlight(s, sun_data, clear_paths, fields, count):
    """Direct fraction of the finite disc after geometry and three media.

    All unobscured rays are sampled. Their fraction of the whole disc is
    kept separate from attenuation. The cloud and T1 are neutral in total
    extinction. T0 outer air uses RGB scattering with no absorption node.
    """
    clouds = [o for o in s.objects if o.name.startswith('sky') and 'Billow' in o.name]
    outer = [o for o in s.objects if o.name.endswith('Air beyond the gate')]
    assert len(clouds)==23 and len(outer)==1
    scatter = next(n for n in outer[0].active_material.node_tree.nodes if n.type=='VOLUME_SCATTER')
    colour = np.array(scatter.inputs['Color'].default_value[:3])
    results = {}
    both = {}
    for label,objects,step in [('sky',clouds,.05),('outer',outer,.5),
                               *((label,objects,.03) for label,objects in fields.items())]:
        # Doubling the step on one ray in 23 bounds the cost of a repeat.
        # This is a convergence check on that subsample, not an error bound.
        sample = dict(list(clear_paths.items())[::23])
        coarse = transmission(s,objects,sample,2*step)
        fine = transmission(s,objects,clear_paths,step)
        err = max(abs(v['T']-fine[k]['T']) for k,v in coarse.items())
        print('Sun',label,len(fine),'rays',round(err,6),flush=True)
        results[label] = dict(step_m=step,checked=len(sample),maxSampleDifference=err)
        both[label] = fine
    for key,record in sun_data.items():
        ids = [i for i in clear_paths if i[0]==key]
        assert len(ids)==record['tests']['22.5']['counts'].get('clear',0)
        if not ids:
            record['disc'] = dict(open=0,**{name:[0.]*3 for name in fields})
            continue
        def depth(label):
            return np.array([both[label][i]['tau'] for i in ids])[:,None]
        cover = np.exp(-depth('sky'))
        base = cover*np.exp(-depth('outer')*colour)
        through = dict(open=len(ids)/count,skyGivenOpen=float(cover.mean()),
                       skyAndOuter=(base.sum(axis=0)/count).tolist())
        for state in fields:
            t = base*np.exp(-depth(state))
            through[state] = (t.sum(axis=0)/count).tolist()
        record['disc'] = through
        print('Solar',key,round(through['skyGivenOpen'],5),
            round(through['original'][1],4),round(through['wind'][1],4),flush=True)
    return dict(extinctionRGB=colour.tolist(),checks=results)


def shoot(args):
    host,baseline = freeze(args.root)
    s,rec = assemble(host,baseline,'dawn','original','inlet',True,1827,24)
    from scenes.tide_gate.bench import solar,paths
    from scenes.tide_gate import port
    from scenes.tide_gate.dust import module as dust
    eye = s.camera.location.copy()
    rotation = s.camera.matrix_world.to_quaternion()
    def camera_ray(x,y):
        return (rotation@Vector((x-768,432-y,-1536*32/36))).normalized()
    deps = bpy.context.evaluated_depsgraph_get()
    shells = list(paths.visible_shells(s, deps))
    rays, contacts = {},{}
    mask = hull_mask(s,shells,eye,camera_ray,rays)
    stripes = coverage(s,shells,eye,camera_ray,rays)
    def cast(key,p,expected=None):
        d = (Vector(p)-eye).normalized()
        name,i,t = surface(shells,eye,d)
        m = mesh_value(s.objects[name],i) if name else None
        if expected and (not m or expected not in m):
            raise ValueError((key,expected,name,m))
        target = eye+t*d
        rays[key] = (tuple(eye),tuple(target))
        contacts[key] = dict(target=tuple(target),object=name,material=m,distance=t)
    for i,(x,y) in enumerate(port.BUOYS):
        for label,z,r,paint in (('white',.4255,.361,'Porcelain'),('blue',.5945,.288,'Cobalt')):
            cast(f'buoy{i+1}-{label}',(x,y-r,z),paint)
    for key,p in [('nearTower',port.TOWERS['Near'][0]),('farTower',port.TOWERS['Far'][0]),
                  ('gatePupil',port.GATE[0]),('hull',(1.8,14.5,.65)),('cabin',(1.8,14.5,1.08))]:
        cast(key,p)
    cast('hullEnamel',eye+20*camera_ray(895.5,543.5))
    assert contacts['hullEnamel']['material'].endswith(('Midnight vitreous enamel','Keel blue'))
    pupil,aim = Vector(port.GATE[0]),Vector(port.GATE[1])
    exit_ = Vector(rec['parts']['port']['lights']['Beam']['exit'])
    axis = (aim-pupil).normalized()
    stop,idx,length = surface(shells,exit_,axis)
    water = exit_+axis*length
    contacts['receiver'] = dict(target=tuple(water),object=stop,material=mesh_value(s.objects[stop],idx))
    rays['throw'] = (tuple(exit_),tuple(water))
    rays['waterView'] = (tuple(eye),tuple(water))
    mid = pupil.lerp(aim,.55)
    rays['shaftView'] = (tuple(eye),tuple(mid))
    rays['shaftLight'] = (tuple(exit_),tuple(mid))
    rays['gate'] = (tuple(eye),(21.5,65.,7.4))
    regions = witnesses(s,shells,eye,camera_ray,exit_,axis,port.GATE[-1],rays)
    cone_on_stripes(stripes,rays,exit_,axis,.5*port.GATE[-1],shells)
    water_masks_ = water_masks(shells,eye,camera_ray,exit_,axis,.5*port.GATE[-1],stop)
    for y,x0,x1 in water_masks_['waterCore']['scanlines']:
        for x in range(x0,x1):
            d = camera_ray(x+.5,y+.5)
            name,face,t = surface(shells,eye,d)
            assert name==stop
            receiver = tuple(eye+d*t)
            rays[f'core-light-{x}-{y}'] = (tuple(exit_),receiver)
            rays[f'core-eye-{x}-{y}'] = (tuple(eye),receiver)
    for region in ('shaft','darkAir','waterAxis','waterHit','outerWater','nearPupil','throughGate'):
        print(region,regions[region],flush=True)
    # Verify the gap beneath the two tower pupils across the real sightline.
    for index,x in enumerate(range(840,1411,6)):
        for y in (424,436,448,460,472):
            d = camera_ray(x+.5,y+.5)
            name,face,t = surface(shells,eye,d)
            rays[f'row{x}-{y}'] = (tuple(eye),tuple(eye+d*t))
    for label,(left,top,right,bottom) in json.loads(
            (HERE/'windows.json').read_text(encoding='utf-8'))['wallProfiles'].items():
        for x in range(left+4,right,8):
            for y in range(top+3,bottom,6):
                d = camera_ray(x,y)
                name,face,t = surface(shells,eye,d)
                rays[f'profile-{label}-{x}-{y}'] = (tuple(eye),tuple(eye+d*t))
    # Rays originating at the shutter are different from those at the
    # camera or channel. Keep the dry chamber in its original field state.
    direction = paths.axis(22.5,8.2)
    chamber = paths.sun(s,shells,22.5,8.2)
    for i,(p,_,_) in enumerate(dust.layout()):
        point = Vector(dust.world(p))
        if not paths.trace(shells,point,direction)[0]:
            rays[f'locker-{i}'] = (tuple(point),tuple(point+200*direction))
    assert sum(k.startswith('locker-') for k in rays)==chamber['blockers']['clear']
    sun_data, clear_paths = {},{}
    def on_path(key,y):
        target = Vector(contacts[key]['target'])
        return eye.lerp(target,(y-eye.y)/(target.y-eye.y))
    for key,source in (('eye',eye),('shaft',mid),('water',water+Vector((0,0,.005))),
                       ('nearDrift',on_path('hull',8.6)),
                       ('stripeInner',on_path('buoy3-white',24.7)),
                       ('stripeOuter',on_path('buoy3-white',43.1)),
                       ('firstStrand',(11.7,24.7,.76)),('secondStrand',(17.8,44.9,.84)),
                       ('behindFerry',(1.66,26.8,1.49)),('pierWash',(6.91,34.4,1.13)),
                       ('windwardHook',(23.55,49.4,1.62)),('lowHook',(23.55,49.4,1.00)),
                       ('springLee',(-3.65,19.65,1.22)),
                       ('wallBase',(11.27,57.65,1.73)),('wallCrest',(12.29,57.65,2.48)),
                       ('rightCrest',(22.95,49.4,1.925)),
                       ('firstLampAir',(7.4,12.4,2.1)),
                       ('farBuoyAir',(22.3,56.,.65))):
        point = Vector(source)
        tests = {}
        for angle in ((22.5,25.) if key=='eye' else (22.5,)):
            direction = paths.axis(angle,8.2)
            centre = paths.trace(shells,point,direction)[0] or 'clear'
            stops = Counter()
            free = []
            for idx,ray in enumerate(solar.disc(direction,.65,args.rays)):
                hit = paths.trace(shells,point,ray)[0]
                stops[hit or 'clear'] += 1
                if not hit:
                    free.append((tuple(point),tuple(ray)))
                    if angle==22.5:
                        clear_paths[(key,idx)] = tuple(point),tuple(point+720*ray)
            envelope = solar.envelopes(free)
            tests[str(angle)] = dict(centre=centre,counts=dict(stops),
                cloudEnvelope=envelope['possible'] if envelope else 0)
            if angle==22.5:
                rays['towardSun-'+key] = (tuple(point),tuple(point+200*direction))
        noon = paths.axis(38.,37.)
        day_contact = paths.trace(shells,point,noon)[0] or 'clear'
        sun_data[key] = dict(start=tuple(point),tests=tests,dayAxisOnSameGeometry=day_contact)
        print(key,tests,flush=True)
    result = dict(hostLock=rec['hostLock'],device=rec['device'],version=rec['version'],
                  camera=rec['camera'],key=rec['natural'],mask=mask,contacts=contacts,coverage=stripes,
                  solar=sun_data,samples=args.rays,witnesses=regions,chamber=chamber,
                  receiverMasks=water_masks_,integrals={})
    result['filter'] = dict(cyclesType=getattr(s.cycles,'pixel_filter_type',None),
                            cyclesWidth=getattr(s.cycles,'filter_width',None),
                            renderSize=getattr(s.render,'filter_size',None))
    result['helpers'] = {
        'cycles_device.py':host.digest(args.root/'cycles_device.py'),
        'scenes/tide_gate/bench/paths.py':host.digest(Path(paths.__file__)),
        'scenes/tide_gate/bench/solar.py':host.digest(Path(solar.__file__)),
    }
    fields = {}
    studies = {'original':None}
    if args.wall:
        studies['wall'] = args.wall
    studies['wind'] = args.wind or (HERE.parent/'wind.py')
    for state,w in studies.items():
        if w is not None:
            new = load_wind(w)
            previous = set(s.objects)
            kind = new.build(s)['variant']
            assert kind==state
            objects = [o for o in s.objects if o not in previous]
            source = host.digest(w)
        else:
            objects = [o for o in s.objects if o.name.startswith('T1')]
            source = rec['variantHash']
            kind = 'original'
        fields[state] = objects
        coarse = transmission(s,objects,rays,.02)
        fine = transmission(s,objects,rays,.01)
        err = max(abs(v['T']-coarse[k]['T']) for k,v in fine.items())
        data = {k:v for k,v in fine.items() if not k.startswith(('row','pixel-','profile-','locker-','core-','enamel-','cone-'))}
        rows = {k:round(v['T'],6) for k,v in fine.items() if k.startswith('row')}
        wall_profiles = {k:round(v['T'],7) for k,v in fine.items() if k.startswith('profile-')}
        locker = {k:round(v['T'],7) for k,v in fine.items() if k.startswith('locker-')}
        core = {k:round(v['T'],7) for k,v in fine.items() if k.startswith('core-')}
        for bands in stripes.values():
            for record in bands.values():
                record[state]=[round(fine[k]['T'],7) for k in record['footprint']]
                if record['cone']['onSightline']:
                    parts=Counter()
                    for k in record['footprint']:
                        if 'cone-'+k in fine:
                            parts.update(fine['cone-'+k]['banks'])
                    record['cone']['meanTau'][state]={k:v/len(record['footprint']) for k,v in parts.items()}
        angular = directional_checks(rays,data,objects,dict(dawn=paths.axis(22.5,8.2),
                   day=paths.axis(38.,37.),Beam=(exit_-mid).normalized()))
        hull = hull_paths(rays,fine,baseline if state=='original' else None)
        result['integrals'][state] = dict(source=source,variant=kind,maxError=err,probes=data,hull=hull,
                                          angular=angular,rows=rows,profiles=wall_profiles,
                                          locker=locker,receiver=core)
        print(state,err, {k:round(v['T'],4) for k,v in data.items() if not k.startswith('view-')},flush=True)
    for bands in stripes.values():
        for record in bands.values():
            del record['footprint']
    result['solarIntegration'] = sunlight(s,sun_data,clear_paths,fields,args.rays)
    args.output.write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')


if __name__ == '__main__':
    p = ArgumentParser(description=__doc__)
    p.add_argument('output',type=Path)
    p.add_argument('--root',type=Path,default=LOCK)
    p.add_argument('--rays',type=int,default=997)
    p.add_argument('--wind',type=Path)
    p.add_argument('--wall',type=Path,help='Also trace the optional wall curls on the same receivers')
    shoot(p.parse_args())
