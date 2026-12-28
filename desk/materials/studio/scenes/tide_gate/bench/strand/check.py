"""Geometry tests only. No render, GPU worker or write to the model-10 archive."""
from argparse import ArgumentParser, Namespace
from collections import Counter
from hashlib import sha256
import importlib.util
import json
from math import ceil, floor, hypot, radians, sin, sqrt
import os
from pathlib import Path
import sys
from time import perf_counter

os.environ['NOCTURNE_DEVICE']='CPU'
ARCHIVE=Path('D:/Constellate-render-cache/TideGate/joint/model-10')
OUT=ARCHIVE.parents[1]/'strand'
HOME=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ARCHIVE/'code'))

import bpy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scenes.tide_gate import expose, port, vault
from scenes.tide_gate.joinery import Hull,Z
from scenes.tide_gate.bench import paths,solar,occult,crest,photons,sunbed
from scenes.tide_gate.water import turned as T
from scenes.tide_gate.water import module as water

assert Path(expose.__file__).resolve().is_relative_to(ARCHIVE.resolve())
PROOF=json.loads((ARCHIVE/'dawn.json').read_text('utf-8'))
KEYS={'low':(21.,6.8,.65),'gate':(21.,8.2,.65),'dawn':(22.5,8.2,.65),
      'day':(vault.KEY['day'][0],vault.KEY['day'][1],vault.KEY['day'][3])}
EYE=Vector(PROOF['camera'][0])


def module():
    spec=importlib.util.spec_from_file_location('scenes.tide_gate.strand',HOME/'strand.py')
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def launch():
    args=Namespace(view='inlet',width=1024,seed=PROOF['seed'],samples=1,
                   bounces=PROOF['volumeBounces'],lamps=['all'],groups=True,
                   without=[],control=[],fit=list(PROOF['fit'].values()),
                   fittings=PROOF['fittings'],craft=PROOF['craft'])
    s,record=expose.assemble(args,'dawn')
    assert record['device']['backend']=='CPU'
    assert record['fit']==PROOF['fit'] and record['craft']==PROOF['craft']
    assert record['faces']==PROOF['faces']
    assert record['parts']['water']['mode']=='turned'
    return s,record


class Candidate:
    def __init__(self,m,size):
        self.size=size
        h=Hull(None,{},'Survey')
        m._structure(h,m._frame(T.BACK[0],T.SKEW,size),size)
        self.tree=BVHTree.FromPolygons(h.pts,h.faces)
        self.points=list(map(Vector,h.pts))
        self.material=[list(h.lookup)[j] for j in h.ids]
        self.faces=h.faces
        self.report=dict(size=size)

    def cut(self,p,d,length=700.):
        return self.tree.ray_cast(p,d,length)[0] is not None

    def chord(self,a,b):
        d=b-a
        return self.cut(a,d.normalized(),d.length)


class View:
    def __init__(self,name,width):
        pos,aim,lens=expose.VIEWS[name]
        self.w,self.h=width,width*9//16
        self.eye=Vector(pos)
        self.f=(Vector(aim)-self.eye).normalized()
        self.x=self.f.cross(Z).normalized()
        self.y=self.x.cross(self.f)
        self.k=width*lens/36.

    def aim(self,x,y):
        return (self.k*self.f+(x-self.w*.5)*self.x+(self.h*.5-y)*self.y).normalized()

    def xy(self,p):
        d=p-self.eye
        t=self.k/d.dot(self.f)
        return self.w*.5+t*d.dot(self.x),self.h*.5-t*d.dot(self.y)

    def onscreen(self,p):
        x,y=self.xy(p)
        return 0<=x<self.w and 0<=y<self.h

    def exit(self,p):
        v=p-self.eye
        v.z=0.
        h,d=self.eye.z,-p.z
        r=v.length
        lo,hi=0.,r
        for _ in range(32):
            a=.5*(lo+hi)
            if a+d*a/sqrt(water.IOR**2*h*h+(water.IOR**2-1.)*a*a)>r:
                hi=a
            else:
                lo=a
        return self.eye+v.normalized()*lo-h*Z


def first(cast,p,b,back=0.):
    v=b-p
    return cast(p,v.normalized(),v.length-back)


def flat_visibility(view,cast,opts):
    """Match the 101 station mid-riser survey of T3 on the full host."""
    rows=[]
    for j,(edge,d) in enumerate(T.STAIRS):
        a,b=T.ENDS[j]
        depth=(d+T.DEPTH_BELOW[j])*.5
        row=Counter()
        for i in range(101):
            x=a+(b-a)*(i+.5)/101
            p=Vector(T.point(j,x,.003,d-depth))
            w=view.exit(p)
            if not view.onscreen(w) or first(cast,view.eye,w)[0]:
                continue
            who,where,n=first(cast,w,p,-.025)
            if who!=T.P+'Limestone' or (where-p).length>.007 or abs(n.z)>.15:
                continue
            row['before']+=1
            for key,trial in opts.items():
                if not (trial.chord(view.eye,w) or trial.chord(w,p)):
                    row[key]+=1
        rows.append(dict(row))
    print('Risers',rows,flush=True)
    return rows


def frame(view,cast,sea,opts,step):
    """Actual wave geometry. Follow one specular and Snell ray per sample."""
    region=[]
    for name,c in opts.items():
        pts=[view.xy(p) for p in c.points if p.z>-.06]
        region+=pts
        c.report.setdefault('view',{})[view.w]=dict(bounds=[round(k,2) for pair in zip(*pts)
                                                        for k in (min(pair),max(pair))])
    for j,(edge,d) in enumerate(T.STAIRS):
        for x in T.ENDS[j]:
            for q in (edge,T.BACK[j]):
                region.append(view.xy(view.exit(Vector((x,q+T.SKEW*(x-.9),-d)))))
    l=max(0,floor(min(p[0] for p in region))-10)
    r=min(view.w,ceil(max(p[0] for p in region))+16)
    t=max(0,floor(min(p[1] for p in region))-10)
    b=min(view.h,ceil(max(p[1] for p in region))+16)
    before=Counter()
    changed={key:Counter() for key in opts}
    old_return={key:Counter() for key in opts}
    old_any={key:Counter() for key in opts}
    reflections={key:[] for key in opts}
    tiles={key:Counter() for key in opts}
    extents={key:[] for key in opts}
    for y in range(t,b,step):
        for x in range(l,r,step):
            d=view.aim(x+.5,y+.5)
            w,n,_,limit=sea.ray_cast(view.eye,d,40.)
            if w is None:
                continue
            who,where,_=cast(view.eye,d,limit)
            if who:
                if who=='T0 · Tide staff':
                    before['staff']+=1
                    for key,c in opts.items():
                        changed[key]['staff']+=int(c.chord(view.eye,where))
                continue
            cos_i=-n.dot(d)
            if cos_i<=0:
                continue
            eta=1./water.IOR
            u=(eta*d+(eta*cos_i-sqrt(1.-eta*eta*(1.-cos_i*cos_i)))*n).normalized()
            kind,q,_=cast(w,u,14.)
            on=kind is not None and kind.endswith(occult.WITNESSES)
            if on:
                before['tread']+=1
            refl=d+2.*cos_i*n
            if refl.z<=0:
                refl=None
            elif on:
                before['reflectedOverTread']+=1
            for key,c in opts.items():
                hit,_,f,_=c.tree.ray_cast(view.eye,d,limit)
                if hit:
                    tiles[key][c.material[f]]+=1
                    extents[key].append((x,y))
                if on:
                    changed[key]['tread']+=int(hit is not None or c.chord(w,q))
                if refl is None or hit is not None:
                    continue
                hit,_,_,gap=c.tree.ray_cast(w,refl,16.)
                if hit is None:
                    continue
                old,point,_=cast(w,refl,700.)
                if old and (point-w).length<gap:
                    continue
                if gap>.002 and sea.ray_cast(w+.002*refl,refl,gap-.002)[0] is not None:
                    continue
                old_any[key][old or 'sky']+=1
                reflections[key].append((x,y))
                if on:
                    changed[key]['reflectedOverTread']+=1
                    old_return[key][old or 'sky']+=1
    for key,c in opts.items():
        area=sum(tiles[key].values())*step*step
        c.report['view'][view.w].update(candidateSamples=dict(tiles[key]),
                areaPx=area,fractionPct=round(100.*area/view.w/view.h,4),
                limits=[v for col in zip(*extents[key]) for v in (min(col),max(col))],
                blocked=dict(changed[key]),previousReturn=dict(old_return[key]),
                previousReturnArea=dict(old_any[key]),
                returnBounds=[v for col in zip(*reflections[key]) for v in (min(col),max(col))])
    print('Frame',view.w,step,dict(before),flush=True)
    return dict(view=view.w,sampling=step,region=[l,t,r,b],reference=dict(before))


def mirrors(cast,opts,angle):
    """Both sides of the ideal waterline bounce, including the return to eye."""
    mirror=Vector((EYE.x,EYE.y,-EYE.z))
    ref=Counter()
    blocked={k:Counter() for k in opts}
    def path(name,d,limit=700.):
        surface=mirror-d*(mirror.z/d.z)
        if first(cast,EYE,surface)[0] or cast(surface,d,limit)[0]:
            return
        ref[name]+=1
        for key,c in opts.items():
            blocked[key][name]+=int(c.chord(EYE,surface) or c.cut(surface,d,limit))
    for mode,(a,e,degrees) in KEYS.items():
        for d in solar.disc(paths.axis(a,e),degrees,angle):
            path(mode,d)
    for j,(x,y) in enumerate(port.BUOYS):
        p=Vector((x,y,1.177))
        axis=Z.cross(p-EYE).normalized()
        for i in range(-8,9):
            for k in range(-12,13):
                if (i/8.)**2+(k/12.)**2>1.:
                    continue
                q=p+axis*(i*.113/8)+Z*(k*.113*1.855/12)
                d=(q-mirror).normalized()
                surface=mirror-d*(mirror.z/d.z)
                path('buoy'+str(j+1),d,(q-surface).length-.643)
    for key,c in opts.items():
        c.report['mirrorLost']=dict(blocked[key])
    print('Mirror',ref,blocked,flush=True)
    return dict(ref)


def incident(view,cast,opts,grid,samples):
    """Compare native straight shadow segments and ideal planar refraction."""
    rows=[]
    rng=np.random.default_rng(815)
    beams={k:list(solar.disc(paths.axis(a,e),deg,samples)) for k,(a,e,deg) in KEYS.items()}
    for j,(front,depth) in enumerate(T.STAIRS):
        a,b=T.ENDS[j]
        dr=T.BACK[j]-front
        bases=Counter()
        lost={k:Counter() for k in opts}
        for i in range(grid):
            for h in range(grid//2):
                x=a+(b-a)*(i+rng.random())/grid
                v=dr*(h+rng.random())/(grid//2)
                who,p=occult.project(cast,T.point(j,x,v))
                if not who:
                    continue
                w=view.exit(p)
                visible=(view.onscreen(w) and not first(cast,view.eye,w)[0]
                         and not first(cast,w,p,.002)[0])
                for name,rays in beams.items():
                    for d in rays:
                        bases[name+'Total']+=1
                        if visible:
                            bases[name+'Visible']+=1
                        for kind,u in (('Straight',d),('Snell',occult.through(d,water.IOR))):
                            q=p-u*(p.z/u.z)
                            if first(cast,p+occult.EPS*u,q)[0] or cast(q,d,700.)[0]:
                                continue
                            label=name+kind
                            bases[label]+=1
                            if visible:
                                bases[label+'Visible']+=1
                            for opt,c in opts.items():
                                if c.chord(p,q) or c.cut(q,d):
                                    lost[opt][label]+=1
                                    if visible:
                                        lost[opt][label+'Visible']+=1
        rows.append(dict(bases))
        for k,c in opts.items():
            c.report.setdefault('incidentLost',[]).append(dict(lost[k]))
        print('Incident',j+1,dict(bases),flush=True)
    return rows


def power(cast,opts,part,source,step):
    """First refracted leg through the frozen inlet's quiet wave spectrum."""
    a,e,diam=KEYS[source]
    spec=dict(azimuth=a,elevation=e,angle=diam)
    harmonics=tuple(photons.waves(PROOF['parts']['focusing']['harmonics'],part['seconds']))
    box=sunbed.envelope(spec,harmonics,part['ior'])['box']
    rng=np.random.default_rng(35821)
    # Restrict the launch before testing crests or casting through solids.
    x0,x1,y0,y1=box
    nx,ny=ceil((x1-x0)/step),ceil((y1-y0)/step)
    raw=np.zeros(4)
    shadow={k:np.zeros(4) for k in opts}
    sites=np.zeros(4,dtype=int)
    constants=np.array(part['absorption_m_inv'])+np.array(part['scattering_m_inv'])
    colour=np.array(vault.KEY['day' if source=='day' else 'dawn'][4])
    luma=colour*np.array((.2126,.7152,.0722))
    for k in range(0,ny,96):
        shape=(min(ny-k,96),nx)
        x=x0+(np.arange(nx)[None,:]+rng.random(shape))*step
        y=y0+(np.arange(k,k+shape[0])[:,None]+rng.random(shape))*step
        z,hx,hy=crest.surface(x,y,harmonics)
        d0,d1,d2=sunbed.sunlight(spec,shape,rng)
        (dx,dy),weight=photons.refract((d0,d1,d2),(hx,hy),water.IOR)
        weight*=d2/sin(radians(e))
        dz=1./np.sqrt(1.+dx*dx+dy*dy)
        intercept=np.zeros_like(z,dtype=bool)
        for j,(_,depth) in enumerate(T.STAIRS):
            t=z+depth-.013
            intercept|=sunbed.toe(x-t*dx,y-t*dy,j,.052)
        keep=(weight>0.)&intercept
        if not keep.any():
            continue
        x,y,z,hx,hy,d0,d1,d2,dx,dy,dz,weight=[v[keep] for v in
                                  (x,y,z,hx,hy,d0,d1,d2,dx,dy,dz,weight)]
        sky,qa=crest.clear(x,y,(z,hx,hy),(d0,d1,d2),harmonics)
        wet,qb=crest.clear(x,y,(z,hx,hy),(-dx*dz,-dy*dz,dz),harmonics,True)
        assert not qa['ambiguous'] and not qb['ambiguous']
        for j,(_,depth) in enumerate(T.STAIRS):
            t=z+depth-.013
            valid=sky&wet&sunbed.toe(x-t*dx,y-t*dy,j,.052)
            for i in np.flatnonzero(valid):
                p=Vector((x[i],y[i],z[i]))
                u=Vector((d0[i],d1[i],d2[i]))
                down=Vector((-dx[i]*dz[i],-dy[i]*dz[i],-dz[i]))
                distance=float(t[i]/dz[i])
                if cast(p,u,700.)[0] or cast(p,down,distance)[0]:
                    continue
                energy=weight[i]*float(np.exp(-constants*distance)@luma)
                raw[j]+=energy
                sites[j]+=1
                for name,c in opts.items():
                    if c.cut(p,u) or c.cut(p,down,distance):
                        shadow[name][j]+=energy
    assert min(raw)>0
    for name,c in opts.items():
        loss=shadow[name]
        report=dict(levelPct=np.round(100.*loss/raw,3).tolist(),
                    totalPct=round(float(100.*loss.sum()/raw.sum()),3))
        c.report.setdefault('powerLost',{})[source]=report
    print('Moving',source,sites.tolist(),
          {k:round(float(100.*v.sum()/raw.sum()),3) for k,v in shadow.items()},flush=True)
    return dict(pitch=step,sites=sites.tolist(),sums=np.round(raw,4).tolist())


def installation(s,c,obj,sea):
    """Audit the final mesh, its ties to the bed and its maximum rise."""
    data=obj.data
    assert obj.matrix_world.is_identity and not data.validate()
    assert all(m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value==0
               for m in data.materials)
    roots=list(range(len(data.vertices)))
    def find(i):
        while roots[i]!=i:
            roots[i]=roots[roots[i]]
            i=roots[i]
        return i
    def join(a,b):
        roots[find(a)]=find(b)
    edges=set()
    for poly in data.polygons:
        ids=list(poly.vertices)
        assert poly.area>1e-10
        for a,b in zip(ids,ids[1:]+ids[:1]):
            assert (a,b) not in edges
            edges.add((a,b))
            join(a,b)
    assert all((b,a) in edges for a,b in edges)
    volumes=Counter()
    for face in data.loop_triangles:
        i,j,k=face.vertices
        ref=data.vertices[find(i)].co
        a,b,d=[data.vertices[v].co-ref for v in (i,j,k)]
        volumes[find(i)]+=a.dot(b.cross(d))/6.
    assert min(volumes.values())>0.
    for a,b in c.tree.overlap(c.tree):
        join(c.faces[a][0],c.faces[b][0])
    assert len({find(i) for i in roots})==1

    deps=bpy.context.evaluated_depsgraph_get()
    contacts=[]
    for host in s.objects:
        if host.type!='MESH' or host.hide_render:
            continue
        if not (host.name.startswith(T.P) or host.name in (
                'T0 · Tally marks under the tide','T0 · Eelgrass and river stones','T0 · Tide staff')):
            continue
        if host.matrix_world.is_identity:
            tree=BVHTree.FromObject(host,deps)
        else:
            ev=host.evaluated_get(deps)
            tree=BVHTree.FromPolygons([ev.matrix_world@v.co for v in ev.data.vertices],
                                       [p.vertices[:] for p in ev.data.polygons])
        if host.name==T.P+'Sounding 11.6 m':
            bed=tree
        if c.tree.overlap(tree):
            contacts.append(host.name)
    print('Contacts',contacts,flush=True)
    assert set(contacts)=={T.P+'Sounding 11.6 m',T.P+'Open tide'}
    q=[p.y-T.SKEW*(p.x-.9) for p in c.points]
    assert min(q)>T.BACK[0]
    max_slope=max((p.z+T.STAIRS[0][1])/(r-T.BACK[0]) for p,r in zip(c.points,q))
    slopes={}
    for key,(a,e,diam) in KEYS.items():
        # A component of a unit vector changes by at most this chord on
        # the disc. A triangle at positive q cannot exceed its vertex bounds.
        eps=2*sin(radians(diam)*.25)
        d=paths.axis(a,e)
        slopes[key]=(d.z-eps)/(d.y+eps-T.SKEW*(d.x+eps))
    assert min(slopes.values())>max_slope, (max_slope,slopes)
    gap=(min(q)-(T.STAFF[1]-T.SKEW*(T.STAFF[0]-.9)))/hypot(1.,T.SKEW)-.17
    assert gap>.6
    base=min(p.z for p in c.points)
    # Coordinates on the footprint are interpolated between bearing corners.
    start=c.points[0]
    end=c.points[c.faces[0][-1]]
    dry,depths,clear=[],[],[]
    unbroken=0
    _,run,lead,_,_=c.size
    length=end.x-start.x
    for i in range(49):
        for j in range(83):
            p=start+(end-start)*((i+.5)/49)+(c.points[1]-start)*((j+.5)/83)
            p.z=1.
            top,_,face,_=c.tree.ray_cast(p,-Z)
            t=length*(i+.5)/49
            r=run*(j+.5)/83
            if .004*lead<r<lead-.012 and abs(t-.313)>.0031:
                # The bearing is recessed beneath both apron slabs.
                assert c.material[face] in ('shell','pale'), (t,r,c.material[face])
                unbroken+=1
            z=top.z
            g=bed.ray_cast(p,-Z)[0].z
            w=sea.ray_cast(p,-Z)[0].z
            assert base<g<z
            dry.append(int(z>w))
            depths.append(g-base)
            clear.append(z-w)
    return dict(pieces=len(volumes),signedMinM3=min(volumes.values()),ties=contacts,
                riseBound=max_slope,discBounds=slopes,staffMarginM=gap,
                bedMarginM=min(depths),probes=len(dry),dryPct=round(sum(dry)*100/len(dry),3),
                waterOffsetsM=[min(clear),max(clear)],apron=unbroken)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--quick',action='store_true')
    ns=parser.parse_args()
    start=perf_counter()
    m=module()
    opts={'raked':Candidate(m,(4.284,1.528,.645,.094,.444)),
          'wash':Candidate(m,(4.315,1.977,1.192,.076,.368)),
          'incline':Candidate(m,(4.337,2.388,1.666,.078,.344)),
          'slip':Candidate(m,m._SIZE)}
    s,record=launch()
    deps=bpy.context.evaluated_depsgraph_get()
    sea=BVHTree.FromObject(s.objects[T.P+'Open tide'],deps)
    cast,hidden=occult.visibility(s,record)
    result=dict(host=str(ARCHIVE),quick=ns.quick,
                source=sha256((HOME/'strand.py').read_bytes()).hexdigest())
    result['risers']={}
    result['frames']={}
    for name,w in (('inlet',1024),('shelf',576)):
        view=View(name,w)
        result['risers'][name]=flat_visibility(view,cast,opts)
        result['frames'][name]=frame(view,cast,sea,opts,3 if ns.quick else 1)
    result['mirror']=mirrors(cast,opts,97 if ns.quick else 497)
    result['incident']=incident(View('inlet',1024),cast,opts,14 if ns.quick else 36,
                                3 if ns.quick else 9)
    result['power']={k:power(cast,opts,record['parts']['water'],k,.057 if ns.quick else .027)
                     for k in KEYS}
    result['variants']={k:c.report for k,c in opts.items()}
    for key,c in opts.items():
        print(key,c.report['view'][1024]['areaPx'],c.report['view'][1024]['limits'],
              c.report['mirrorLost'],c.report['incidentLost'][:2],flush=True)
    for name in hidden:
        s.objects[name].hide_set(False)
    report=m.build(s,record['parts']['water'])
    print('Installed',report,flush=True)
    obj=s.objects[report['objects'][0]]
    assert len(obj.data.vertices)==len(opts['slip'].points)
    assert max((p.co-q).length for p,q in zip(obj.data.vertices,opts['slip'].points))<.00001
    result['support']=installation(s,opts['slip'],obj,sea)
    print('Support',result['support'],flush=True)
    result.update(seconds=round(perf_counter()-start,2),build=report)
    dest='quick' if ns.quick else 'verified'
    OUT.mkdir(exist_ok=True)
    (OUT/(dest+'.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
    print('Total',result['seconds'],flush=True)


if __name__=='__main__':
    main()

