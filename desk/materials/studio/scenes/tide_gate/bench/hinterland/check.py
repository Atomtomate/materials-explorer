"""CPU mesh checks on the frozen model-13 host. No render or GPU selection."""
import argparse
from collections import Counter
import importlib.util
import json
from math import ceil, radians, sin, exp, cos, sqrt
from hashlib import sha256
import numpy as np
import os
from pathlib import Path
import sys
from time import perf_counter

os.environ['NOCTURNE_DEVICE'] = 'CPU'
ARCHIVE = Path('D:/Constellate-render-cache/TideGate/joint/model-13')
OUT = ARCHIVE.parents[1]/'hinterland'
HOME = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ARCHIVE/'code'))

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scenes.tide_gate import city, expose, gardens, paint, port, transit, ridgeline
from scenes.tide_gate.bench import paths, sight, solar
from scenes.tide_gate.joinery import Hull, X, Z, collection

assert Path(expose.__file__).resolve().is_relative_to(ARCHIVE.resolve())
PROOF = json.loads((ARCHIVE/'dawn.json').read_text('utf-8'))
SUN = PROOF
EYE = Vector(PROOF['camera'][0])
LOOK = (Vector(PROOF['camera'][1])-EYE).normalized()
UP = X.cross(LOOK)
FOCAL = 1024*PROOF['camera'][2]/36
REGIONS = {'west':(561, 646, 199), 'saddle':(720, 887, 300), 'east':(960, 1024, 201)}


def fitting():
    spec = importlib.util.spec_from_file_location('scenes.tide_gate.hinterland', HOME/'hinterland.py')
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def launch(quick):
    if not quick:
        for path, digest in PROOF['source'].items():
            file = ARCHIVE/'code/scenes/tide_gate'/path
            assert expose.digest(file)==digest, path
        args = argparse.Namespace(view='inlet', width=PROOF['size'][0], seed=PROOF['seed'],
            samples=PROOF['samples'], bounces=PROOF['volumeBounces'], lamps=['all'], groups=True,
            without=[], control=[], fit=list(PROOF['fit'].values()), ev=PROOF['exposure'],
            fittings=PROOF['fittings'], craft=PROOF['craft'], focus='ripple', sub=4,
            flux_seed=609, spectrum='quiet', water_bend=True, dawn_key=(21.,8.2))
        s, rec = expose.assemble(args, 'dawn')
        assert rec['device']['backend'] == 'CPU'
        for key in ('objects','materials','faces','vertices','fit','fittings','craft',
                    'size','seed','exposure','samples','natural'):
            assert json.loads(json.dumps(rec[key]))==PROOF[key], (key,rec[key],PROOF[key])
        for key in ('ridge','mooring','causeway','bent','focusing','openSea'):
            assert json.loads(json.dumps(rec['parts'][key]))==PROOF['parts'][key], (key,rec['parts'][key],PROOF['parts'][key])
        return s
    s = bpy.context.scene
    city.build(s)
    m = paint.palette()
    g = collection(s, 'Isolated horizon')
    gardens.mountains(g, m)
    transit.paints(m)
    for k in port.TOWERS:
        h = Hull(g, m, k+' · Tower on the rocks')
        port.lighthouse(h, k, True)
        h.finish()
    ridgeline.build(s)
    bpy.context.view_layer.update()
    return s


def bank_for(s, names):
    deps = bpy.context.evaluated_depsgraph_get()
    return [(s.objects[k], BVHTree.FromObject(s.objects[k], deps)) for k in names]


def check_mesh(obj):
    """Require paired, opposite edges on each of the closed components."""
    assert obj.type == 'MESH' and not obj.data.validate()
    assert all(m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value==0
               for m in obj.data.materials)
    remaining = set()
    for poly in obj.data.polygons:
        assert poly.area > .0000001, (obj.name, poly.index)
        ids = list(poly.vertices)
        for a,b in zip(ids,ids[1:]+ids[:1]):
            if (b,a) in remaining:
                remaining.remove((b,a))
            else:
                assert (a,b) not in remaining
                remaining.add((a,b))
    assert not remaining, obj.name


def shot(bank, p, d, limit=900.):
    item = None
    for obj, tree in bank:
        point, n, k, dist = tree.ray_cast(p, d, limit)
        if point is not None and dist < limit:
            item, limit = (obj, point, n, k), dist
    return item


def project(p):
    q = Vector(p)-EYE
    t = FOCAL/q.dot(LOOK)
    return 512+q.x*t, 288-q.dot(UP)*t


def top_edge(bank):
    # Numerical upper envelope of projected triangle edges. No shader,
    # atmosphere, 2-D imagery or foreground object enters this measurement.
    profile = [600.]*1024
    for obj, _ in bank:
        points = [project(p.co) for p in obj.data.vertices]
        for edge in obj.data.edges:
            (a, y), (b, z) = (points[i] for i in edge.vertices)
            if a > b:
                a, b, y, z = b, a, z, y
            for i in range(max(0, ceil(a-.5)), min(1024, ceil(b-.5))):
                profile[i] = min(profile[i], y+(z-y)*(i+.5-a)/(b-a))
    return profile


def turns(edges):
    # Count changes of direction with at least a 1.1 px excursion.
    top = bottom = edges[0]
    direction = peaks = 0
    for y in edges[1:]:
        top, bottom = min(top, y), max(bottom, y)
        if y-top > 1.1 and direction != 1:
            peaks += 1
            direction, bottom = 1, y
        elif bottom-y > 1.1 and direction != -1:
            peaks += 1
            direction, top = -1, y
    return peaks



def vector(x,y):
    return (FOCAL*LOOK+(x+.5-512)*X+(288-y-.5)*UP).normalized()


def quick_silhouette(base,fit):
    old,new = top_edge(base),top_edge(fit)
    results = {}
    for kind, bank, rows in (('stock',base,old),('fit',fit,new)):
        trace = {}
        for label,(left,right,_) in REGIONS.items():
            samples = rows[left:right]
            trace[label] = dict(high=round(min(samples),2),low=round(max(samples),2),
                turns=turns(samples),upper=[round(y) for y in samples[::4]])
        for key in port.TOWERS:
            x,y = project(port.TOWERS[key][0])
            trace[key+'Gap'] = round(min(rows[round(x)-5:round(x)+6])-y,2)
        print(kind, trace,flush=True)
        results[kind] = trace
    name = OUT/'crest.csv'
    name.write_text('x,before,after\n'+''.join(
        f'{x},{old[x]:.3f},{new[x]:.3f}\n' for x in range(470,1024)),encoding='utf-8')
    return results


def throws(bank):
    results = {}
    for key, spec in PROOF['parts']['port']['lights'].items():
        p, d = Vector(spec['exit']), Vector(spec['axis'])
        hits = Counter()
        for direction in solar.disc(d, spec['degrees'], 497):
            reach = min(245., -p.z/direction.z) if direction.z < 0 else 245.
            obj = shot(bank, p, direction, reach)
            if obj:
                hits[obj[0].name] += 1
        results[key] = hits
    pupils = {k:v[0] for k,v in {**port.TOWERS,'Beam':port.GATE}.items()}
    pupils.update({'Buoy '+str(i):p for i,p in enumerate(PROOF['parts']['port']['buoyPupils'])})
    views = {}
    for k,v in pupils.items():
        P = Vector(v)
        sites = []
        for eye in (EYE, Vector((EYE.x,EYE.y,-EYE.z))):
            aim = P-eye
            for direction in solar.disc(aim.normalized(),.374,79):
                sites.append(shot(bank,eye,direction,aim.length) is None)
        views[k]=sum(sites)
    return dict(blockers=results,pupils=views)


def continuous_sun(bank,az,el):
    """Conservative bounds over the complete dawn disc, including its rim.

    Every component of a unit direction changes by no more than the chord
    of the outer angular radius. Work in X/Y and Z/Y, which are monotone on
    a straight edge at positive Y. A triangle cannot exceed its vertex bounds.
    """
    natural = SUN['natural']
    d = paths.axis(az,el)
    eps = 2*sin(radians(natural['angle'])/4)
    slopes = ((d.x-eps)/(d.y+eps), (d.x+eps)/(d.y-eps), (d.z-eps)/(d.y+eps))
    sources = [EYE, Vector((EYE.x, EYE.y, -EYE.z))]
    sources += [Vector(sight.locker.world(p)) for p,_,_ in sight.locker.layout()]
    upper = 0.
    nearest = min(v.co.y for obj,_ in bank for v in obj.data.vertices)
    assert nearest > 100.
    left = min([slopes[0]]+[(p.x+slopes[0]*(nearest-p.y))/nearest for p in sources])
    right = max([slopes[1]]+[(p.x+slopes[1]*(nearest-p.y))/nearest for p in sources])
    lower = min([slopes[2]]+[(p.z+slopes[2]*(nearest-p.y))/nearest for p in sources])
    for obj,_ in bank:
        assert obj.matrix_world.is_identity
        horizontal = [v.co.x/v.co.y for v in obj.data.vertices]
        vertical = [v.co.z/v.co.y for v in obj.data.vertices]
        for face in obj.data.polygons:
            ids = face.vertices[:]
            if max(horizontal[i] for i in ids) < left or min(horizontal[i] for i in ids) > right:
                continue
            upper = max(upper, *(vertical[i] for i in ids))
    assert upper < lower, (upper, lower)
    return dict(sources=len(sources), minY=round(nearest,3), slopeX=[round(left,5),round(right,5)],
                minSolarSlope=round(lower,5), maxTerrainSlope=round(upper,5))


def receivers(old, new):
    # Compare directional access on exposed work, including the banner plane.
    groups = {}
    for label, (centre,*_) in port.TOWERS.items():
        x,y,z = centre
        groups[label] = [Vector((x+1.348*sin(.134*i), y-1.339*cos(.134*i), 1.82+k*.372))
                         for k in range(28) for i in range(-10,11)]
    groups['flags'] = [Vector((x+i*.217,62.76,3.8+j*.278))
                       for x in (12.2,30.8) for i in range(-5,6) for j in range(28)]
    groups['platform'] = [Vector((x, y, .122)) for x in (2.,3.,4.,5.,6.,7.,8.)
                          for y in (3.,4.,5.,6.,7.,8.,9.)]
    groups['floats'] = [Vector((x,y,z)) for x,y,_ in PROOF['parts']['port']['buoyPupils']
                        for z in (.1,.5,1.18,1.81)]
    results = {}
    for k,points in groups.items():
        vals = []
        for az,el in KEYS:
            d = paths.axis(az,el)
            changes = Counter()
            lost = []
            for p in points:
                a = shot(old,p,d)
                b = shot(new,p,d)
                if (a is None) != (b is None):
                    if b:
                        changes['shade'] += 1
                        lost.append([list(p),list(b[1]),b[0].name])
                    else:
                        changes['open'] += 1
            if lost:
                print(k,az,el,'new shadows',len(lost), lost[len(lost)//2])
            vals.append(changes)
        results[k]=dict(positions=len(points),status=vals)
    return results


KEYS = ((21.,8.2),(22.5,8.2),(21.,6.8),(38.,37.))


def terrain(chart,bank,extra):
    """Object identity and sun access per first-hit pixel in three windows."""
    table = {}
    markers = {'West':'w','East':'e','Pass':'a','Foreland':'b',
               'Pilot station and high pines':'P','Lighthouse reefs':'r',
               'Snowmelt':'a','Divide':'b','Shoulder':'W','Channel spurs':'c',
               'Promontory':'d','Meridian House':'M','Tower on the rocks':'T'}
    sources = [paths.axis(21.,8.2),paths.axis(38.,37.),paths.axis(119.,29.)]
    materials = {}
    for obj,_ in bank:
        for i,m in enumerate(obj.data.materials):
            p = m.node_tree.nodes.get('Principled BSDF')
            materials[obj.name,i] = (m.name,list(p.inputs['Base Color'].default_value[:3]))
    for name,(u,v,x,y) in {'west':(554,119,646,200),'channel':(716,222,893,304),
                          'east':(955,92,1024,211)}.items():
        layers, overlap, sun, area = Counter(), Counter(), Counter(), {}
        rows, sketch = [], []
        for j in range(v,y):
            parts = []
            for i in range(u,x):
                d = vector(i,j)
                land = shot(bank,EYE,d)
                if land is None:
                    parts.append(' ')
                    continue
                obj,p,n,k = land
                if p.z<0:
                    parts.append(' ')
                    continue
                label = obj.name.split(' · ')[-1]
                kind = markers[label]
                if extra:
                    who = extra(EYE,d,(p-EYE).length-.001)
                    if who:
                        parts.append('T' if who.endswith(('Tower on the rocks','Lantern')) else '.')
                        continue
                if kind in ('T','r'):
                    parts.append(kind)
                    continue
                material,colour = materials[obj.name, obj.data.polygons[k].material_index]
                if material.endswith(('shoots','canopy','pine','needles','tips')):
                    kind = '^'
                exposed = [max(0.,n.dot(q)) if n.dot(q)>0 and not shot(bank,p+q*.004,q)
                           else 0. for q in sources]
                ybase=.2126*colour[0]+.7152*colour[1]+.0722*colour[2]
                # Simple upper bound on vertical density for the stock outer
                # aerosol. The real density decreases above 13m.
                trans = exp(-.0022*max(0.,min(p.y,263.5)-104.5)/d.y)
                area.setdefault(kind,[]).append((p.y,ybase,trans,*colour,*exposed))
                layers[kind] += 1
                parts.append(kind)
            rows.append(''.join(parts))
        # Count large depth steps within the actual terrain silhouette, not
        # through a gap, tower or piece of foreground geometry.
        for i in range(x-u):
            series = [r[i] for r in rows]
            sel = set(series).intersection('abcd')
            overlap[len(sel)] += 1
        table[name] = dict(columns=len(rows[0]),visible=layers,layers=overlap)
        for key,vals in [['all',sum(area.values(),[])],*list(area.items())]:
            a = np.array(vals)
            if not len(a):
                continue
            table[name][key] = dict(n=len(a),depth=[round(z,1) for z in np.percentile(a[:,0],[10,50,90])],
                medianY=round(float(np.median(a[:,1])),4),
                medianRGB=[round(z,3) for z in np.median(a[:,3:6],axis=0)],
                transmission=round(float(np.median(a[:,2])),4),
                graze=[int(v) for v in (a[:,6:]>0.).sum(axis=0)],
                strong=[int(v) for v in (a[:,6:]>.23).sum(axis=0)],
                reflect=[round(v,5) for v in (a[:,1:2]*a[:,6:]*a[:,2:3]).mean(axis=0)])
        print(chart,name,'counts',layers,'depths',overlap,'all',table[name].get('all'))
        (OUT/(chart+'-'+name+'.txt')).write_text('\n'.join(
            f'{j+v:3} {line}' for j,line in enumerate(rows))+'\n',encoding='utf-8')
    return table


def control_rays(s):
    """Use the archive's finite-disc and locker sampling code verbatim."""
    deps = bpy.context.evaluated_depsgraph_get()
    prefix = sight.locker.PREFIX
    core = [(obj.name,obj.matrix_world.inverted_safe(),BVHTree.FromObject(obj,deps))
            for obj in s.objects if obj.type=='MESH' and obj.name.startswith(prefix)
            and not obj.hide_render and obj.name!=prefix+sight.locker.MOTES
            and any(paths.opaque(m) for m in obj.data.materials)]
    assert core
    return {'%g/%g'%(az,el):sight.beams(s,core,list(solar.disc(paths.axis(az,el),.65,497)))
            for az,el in KEYS[:3]}


def continuous_beams(bank):
    """Three separating half planes enclose the complete throw in plan."""
    from math import asin
    report={}
    for key, spec in PROOF['parts']['port']['lights'].items():
        p,d=Vector(spec['exit']),Vector(spec['axis'])
        r=sin(radians(spec['degrees']*.5))/sqrt(1.-d.z*d.z)
        along=Vector((d.x,d.y,0.)).normalized()
        across=Vector((-along.y,along.x,0.))*sqrt(1.-r*r)
        axes=(along,r*along+across,r*along-across)
        minimum=1000.
        misses=0
        for obj,_ in bank:
            assert obj.matrix_world.is_identity
            verts=np.empty((len(obj.data.vertices),3),'f')
            obj.data.vertices.foreach_get('co',verts.ravel())
            straight=(verts-np.array(p))@np.array(axes).T
            triangles=np.empty((len(obj.data.loop_triangles),3),dtype='i')
            obj.data.loop_triangles.foreach_get('vertices',triangles.ravel())
            dist=-np.min(np.max(straight[triangles],axis=1),axis=1)
            minimum=min(minimum,float(np.min(dist)))
            misses+=int((dist<=0.).sum())
        report[key]=dict(unproven=misses,margin=round(minimum,4),
                         halfRadians=round(asin(r),6))
    return report


def water_sweep(bank, az, el):
    """Bound all directions on the finite disc for a broad glint corridor.

    Every origin in one strip has x = slope*(y+3.4), −.25 ≤ z ≤ .25.
    Lower, upper and vertical edges at any farther y are affine inequalities.
    A triangle strictly outside any one plane cannot intercept a ray.
    """
    d=paths.axis(az,el)
    e=2.*sin(radians(.65)*.25)
    a,b,c=(d.x-e)/(d.y+e),(d.x+e)/(d.y-e),(d.z-e)/(d.y+e)
    depth=54.
    view=(.188,.455)
    margin=1000.
    possible=0
    for obj,_ in bank:
        vs=np.empty((len(obj.data.vertices),3),'f')
        obj.data.vertices.foreach_get('co',vs.ravel())
        faces=np.empty((len(obj.data.loop_triangles),3),dtype='i')
        obj.data.loop_triangles.foreach_get('vertices',faces.ravel())
        x,y,z=vs.astype(float).T
        assert min(y)>depth
        for start in range(0,int(depth),6):
            ends=(start,start+6.)
            lower=min(view[0]*(k+3.4)-k*a for k in ends)
            upper=max(view[1]*(k+3.4)-k*b for k in ends)
            # If no vertex enters the X envelope on at least one side,
            # all three edges lie on that same exterior side.
            valid=np.max((x-a*y-lower)[faces],axis=1)>=0.
            valid&=np.max((upper+b*y-x)[faces],axis=1)>=0.
            if valid.any():
                clear=np.min((c*(y-max(ends))-.25-z)[faces[valid]],axis=1)
                margin=min(margin,float(clear.min()))
                possible+=int((clear<=0).sum())
    return dict(az=az,el=el,view=view,yMax=depth,margin=round(margin,4),unproven=possible)


def installed_sites(s,old,new):
    """Check all dry vertices on the installed hardware at the current key."""
    deps=bpy.context.evaluated_depsgraph_get()
    sites={}
    d=Vector(PROOF['natural']['direction'])
    for obj in s.objects:
        key=obj.name
        if key in ['T0 · '+k+' · Tower on the rocks' for k in port.TOWERS]:
            threshold=1.75
        elif key in ('T0 · Mooring lights','T0 · Tide staff','T0 · Water towers',
                     PROOF['parts']['causeway']['objects'][0]):
            threshold=0.
        else:
            continue
        ev=obj.evaluated_get(deps)
        progress=Counter()
        for v in ev.data.vertices:
            p=ev.matrix_world@v.co
            if p.z<threshold:
                continue
            progress['total']+=1
            prev=shot(old,p,d) is not None
            next_hit=shot(new,p,d) is not None
            if prev!=next_hit:
                progress['lost' if next_hit else 'gained']+=1
        sites[key]=progress
    assert len(sites)==6
    print('Installed vertices at 21/8.2',sites,flush=True)
    return sites


def attachments(s,land):
    """Check the feet of each rock mass against the actual sea bed."""
    stone=next(o for o in s.objects if o.name.endswith('Sounding 11.6 m'))
    assert stone.matrix_world.is_identity
    bottom=BVHTree.FromObject(stone,bpy.context.evaluated_depsgraph_get())
    record={}
    for o,_ in land:
        depth=[]
        for v in o.data.vertices:
            if v.co.z> -11.8:
                continue
            soil=bottom.ray_cast(v.co,Z,13.)[0]
            if soil:
                depth.append(soil.z-v.co.z)
            else:
                depth.append(-1.)
        if depth:
            record[o.name]=dict(vertices=len(depth),outside=depth.count(-1.),
                                  minimum=round(min(z for z in depth if z>0),4))
    print('Bed',record,flush=True)
    return record


def full(s,old,new,shared,pack):
    """Reuse unchanged scene intersections for both shorelines."""
    from scenes.tide_gate.bench import occult
    sea=BVHTree.FromObject(s.objects[PROOF['parts']['water']['surface']],
                           bpy.context.evaluated_depsgraph_get())
    hidden=[obj.name for obj,tree in new]
    for name in hidden:
        s.objects[name].hide_set(True)
    cast,other=occult.visibility(s,PROOF)
    result={}
    result['stock']=terrain('stock-full',old+shared,lambda p,d,t:cast(p,d,t)[0])
    result['fit']=terrain('fit-full',new+shared,lambda p,d,t:cast(p,d,t)[0])
    # Other Ridge meshes are shared between the two states. They stay in
    # the static intersection below. Hide only the locker's internal baffles
    # already resolved by sight.beams before tracing out of the building.
    for obj in s.objects:
        if obj.name.startswith(sight.locker.PREFIX) and not obj.hide_get():
            obj.hide_set(True)
            hidden.append(obj.name)
    bpy.context.view_layer.update()
    result['sun']={}
    for spec,families in pack.items():
        out={}
        for name,rays in families.items():
            direct=after=changed=land_hits=0
            for p,d in rays:
                if cast(p,d,750.)[0]:
                    continue
                pre=shot(old,p,d) is None
                post=shot(new,p,d) is None
                direct+=int(pre)
                after+=int(post)
                changed+=int(pre!=post)
                land_hits+=int(not post)
            out[name]=dict(total=len(rays),before=direct,after=after,
                           changed=changed,newLandHits=land_hits)
            assert not changed and not land_hits, (spec,name,out[name])
        print('Sun',spec,out,flush=True)
        result['sun'][spec]=out
    result['centres']={}
    for key, spec in PROOF['parts']['port']['lights'].items():
        p,d = Vector(spec['exit']), Vector(spec['axis'])
        p0,_,_,t = sea.ray_cast(p,d,245.)
        assert p0 and not cast(p,d,t)[0] and not shot(new,p,d,t) and not shot(old,p,d,t)
        result['centres'][key]=round(t,4)
    for name in hidden+other:
        obj=s.objects[name]
        if not obj.hide_viewport:
            obj.hide_set(False)
    bpy.context.view_layer.update()
    return result


def same(s,fitting_old):
    """No moved camera, lights, volume meshes, original assignments or helpers."""
    bank={}
    for o in s.objects:
        if o.name.startswith('T0 · Hinterland · '):
            continue
        bank[o.name]=(o.type,tuple(v for row in o.matrix_world for v in row),
                     getattr(o.data,'energy',None),o.lightgroup,o.get('tideCircuit'),
                     o.data.name if o.data else None,
                     tuple(m.name for m in o.data.materials if m) if o.type=='MESH' else (),
                     None if o.name in fitting_old else (o.hide_render,o.hide_viewport))
    return expose.signatures(s),bank


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--quick', action='store_true')
    args = parser.parse_args()
    choice = fitting()
    s = launch(args.quick)
    OUT.mkdir(parents=True,exist_ok=True)
    old = bank_for(s, choice._OLD)
    shared = bank_for(s,[k for k in PROOF['parts']['ridge']['objects']
                         if k not in choice._OLD and 'reefs' not in k])
    if not args.quick:
        lock = same(s,choice._OLD)
        rays = control_rays(s)
    assert not choice.build(s, 'control')['objects']
    started=perf_counter()
    report=choice.build(s)
    bpy.context.view_layer.update()
    report['buildSeconds']=round(perf_counter()-started,3)
    print('Fitting', json.dumps(report), flush=True)
    new = bank_for(s,report['objects'])
    for obj,_ in new:
        check_mesh(obj)
    results = dict(host=str(ARCHIVE), build=report,
                   hash=sha256((HOME/'hinterland.py').read_bytes()).hexdigest(),
                   crest=quick_silhouette(shared+old,shared+new),
                   beams=throws(new),direct=receivers(old,new))
    print('Beams', results['beams'],flush=True)
    print('Receivers',results['direct'],flush=True)
    results['bounds'] = [continuous_sun(new,az,el) for az,el in KEYS]
    print('Bounds',results['bounds'],flush=True)
    if args.quick:
        tower = bank_for(s,['T0 · '+k+' · Tower on the rocks' for k in port.TOWERS]+
                           ['T0 · Ridge · Lighthouse reefs'])
        def blocked(p,d,t):
            hit=shot(tower,p,d,t)
            return hit[0].name if hit else None
        results['bare']=terrain('bare',shared+old,blocked)
        results['fit']=terrain('fit',shared+new,blocked)
    else:
        results['vertices']=installed_sites(s,old,new)
        results['bed']=attachments(s,new)
        results['full']=full(s,old,new,shared,rays)
        assert lock==same(s,choice._OLD)
    results['cones']=continuous_beams(new)
    results['glintSweep']=[water_sweep(new,az,el) for az,el in KEYS[:3]]
    print('Glint bounds',results['glintSweep'],flush=True)
    print('Cone bounds',results['cones'],flush=True)
    for state in ('control','field'):
        repeat=choice.build(s,state)
        bpy.context.view_layer.update()
        assert repeat['objects']==report['objects']
        assert all(obj.hide_render==obj.hide_viewport==(state=='field') for obj,_ in old)
        assert all(obj.hide_render==obj.hide_viewport==(state=='control') for obj,_ in new)
    assert min(results['crest']['fit'][k+'Gap'] for k in port.TOWERS)>12.
    assert not any(results['beams']['blockers'].values())
    assert all(v['unproven']==0 for v in results['cones'].values())
    assert all(v['unproven']==0 for v in results['glintSweep'])
    assert all(v==158 for v in results['beams']['pupils'].values())
    assert all(not case.get('shade') for item in results['direct'].values() for case in item['status'])
    name = 'preview' if args.quick else 'verified'
    (OUT/(name+'.json')).write_text(json.dumps(results,indent=2), encoding='utf-8')


if __name__ == '__main__':
    main()
