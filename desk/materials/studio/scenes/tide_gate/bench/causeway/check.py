"""Geometry tests only. No render, GPU worker or write to the eyepiece-1 archive."""
from argparse import ArgumentParser, Namespace
from collections import Counter
from hashlib import sha256
import importlib.util
import json
from math import ceil, cos, floor, hypot, radians, sin, sqrt
import os
from pathlib import Path
import sys
from time import perf_counter

os.environ['NOCTURNE_DEVICE']='CPU'
ARCHIVE=Path('D:/Constellate-render-cache/TideGate/joint/eyepiece-1')
OUT=ARCHIVE.parents[1]/'causeway'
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
    spec=importlib.util.spec_from_file_location('scenes.tide_gate.causeway',HOME/'causeway.py')
    m=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def launch():
    args=Namespace(view='inlet',width=1024,seed=PROOF['seed'],samples=1,
                   bounces=PROOF['volumeBounces'],lamps=['all'],groups=True,
                   without=[],control=[],fit=list(PROOF['fit'].values()),
                   fittings=PROOF['fittings'],craft=PROOF['craft'],
                   dawn_key=[21.,8.2],focus='chord',sub=4,flux_seed=609,spectrum='quiet')
    s,record=expose.assemble(args,'dawn')
    assert record['device']['backend']=='CPU'
    assert record['fit']==PROOF['fit'] and record['craft']==PROOF['craft']
    assert record['faces']==PROOF['faces']
    assert record['parts']['water']['mode']=='turned'
    assert record['parts']['focusing']['measure']==PROOF['parts']['focusing']['measure']
    assert record['natural']['azimuth']==21. and record['natural']['elevation']==8.2
    assert record['objects']==PROOF['objects']
    return s,record



# Joint at q 9.304. Splay in x per unit q. Both heights measured from MSL.
SIZES={
    'span': (3.41,.263,2.25,4.14,.122,.322,.09,9.304),
    'broad':(3.82,.295,2.04,4.15,.109,.317,.15,9.304),
    'bend': (3.976,.304,1.79,4.14,.118,.322,.238,9.304),
    'rise': (4.11,.291,1.845,4.21,.119,.322,.226,9.304),
    'shoal':(4.14,.291,2.45,4.31,.068,.277,.133,9.304),
    'bay':  (4.23,.287,2.29,4.41,.091,.293,.255,9.304),
    'bay2': (4.13,.304,2.19,3.8,.114,.286,.232,9.87),
    'gallery': (4.273,.301,2.15,3.96,.122,.296,.183,9.87),
    'reach':(4.428,.299,2.06,3.86,.125,.301,.046,9.87),
    'ledge':(4.18,.356,2.11,4.21,.112,.287,.113,9.88),
    'arch': (4.292,.298,2.056,3.55,.113,.282,.134,10.18),
    'float':(4.558,.283,1.72,3.35,.115,.269,.182,10.78),
    'shelf':(4.724,.288,1.75,3.17,.109,.266,.143,11.12),
}


def masses(h,size):
    west,splay,split,end,low,high,step,front=size
    def p(t,r,z):
        x=west+t+splay*r
        return (x,front+r-1.02*(x-.9),z)
    for name,start,stop,offset,z in (('lower',0.,split,0.,low),('upper',split,end,step,high)):
        h.stack(name,[[p(a,r,height) for a,r in ((offset,start),(2.42,start),
                 (2.42,stop),(offset,stop))] for height in (-11.9,z)],soft=False)


class Candidate:
    def __init__(self,size,builder=masses):
        h=Hull(None,{},'Survey')
        builder(h,size)
        self.tree=BVHTree.FromPolygons(h.pts,h.faces)
        self.points=list(map(Vector,h.pts))
        self.material=[list(h.lookup)[j] for j in h.ids]
        self.faces=h.faces
        self.size=size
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
                centre=visible and 758<=view.xy(w)[0]<938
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
                            if centre:
                                bases[label+'Centre']+=1
                            for opt,c in opts.items():
                                if c.chord(p,q) or c.cut(q,d):
                                    lost[opt][label]+=1
                                    if visible:
                                        lost[opt][label+'Visible']+=1
                                    if centre:
                                        lost[opt][label+'Centre']+=1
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



def surface(obj,record):
    # Reuse T3's calibrated smooth-normal and short-wave differential.
    spec=importlib.util.spec_from_file_location('quiet',HOME/'water/shelter/paths.py')
    quiet=importlib.util.module_from_spec(spec)
    spec.loader.exec_module(quiet)
    surf=quiet.Surface.__new__(quiet.Surface)
    data=obj.data
    xyz=np.empty((len(data.vertices),3),'f')
    normals=np.empty_like(xyz)
    data.vertices.foreach_get('co',xyz.ravel())
    data.vertices.foreach_get('normal',normals.ravel())
    top=xyz[:,2]>-.1
    surf.xs,surf.ys=(np.unique(xyz[top,j]).astype(float) for j in (0,1))
    w,h=len(surf.xs),len(surf.ys)
    assert np.all(top[:w*h])
    surf.z=xyz[top,2].astype(float).reshape(h,w)
    surf.n=normals[top].astype(float).reshape(h,w,3)
    triangles=np.empty((len(data.loop_triangles),3),np.int32)
    data.loop_triangles.foreach_get('vertices',triangles.ravel())
    tris=triangles[:2*(h-1)*(w-1)]
    assert (np.diff(tris[::2],axis=1)==(1,w)).all()
    assert (np.diff(tris[1::2],axis=1)==(w+1,-1)).all()
    nodes=data.materials[0].node_tree.nodes
    bump=next(n for n in nodes if n.type=='BUMP' and n.label=='Local capillary ridges')
    surf.filter_width=bump.inputs['Filter Width'].default_value
    bank=record['parts']['focusing']['harmonics']
    assert len(bank)==26 and record['parts']['water']['seconds']==0.
    surf.short=list(photons.waves(bank[5:],0.))
    return quiet,surf


def current(s,record):
    deps=bpy.context.evaluated_depsgraph_get()
    obj=s.objects[T.P+'Open tide']
    sea=BVHTree.FromObject(obj,deps)
    quiet,surf=surface(obj,record)
    buoy=s.objects['T0 · Mooring lights']
    assert buoy.matrix_world.is_identity
    hull=BVHTree.FromObject(buoy,deps)
    def buoy_hit(p,r):
        hit,_,index,_=hull.ray_cast(p,r,140.)
        assert hit
        mat=buoy.data.materials[buoy.data.polygons[index].material_index].name
        if not mat.endswith('Flint lantern'):
            return 'float'
        x,y=min(port.BUOYS,key=lambda q:abs(q[0]-hit.x))
        h=p-Vector((x,y,1.177))
        u=r.copy()
        h.z/=1.855
        u.z/=1.855
        t=-h.dot(u)/u.dot(u)
        return 'mantle' if t>0 and (h+t*u).length<.113 else 'chimney'
    strand=s.objects[record['parts']['strand']['objects'][0]]
    old=BVHTree.FromObject(strand,deps)
    # Underlying harbour is the common baseline. Both Strand and its
    # replacement are evaluated as an additional set of solid segments.
    strand.hide_set(True)
    cast,hidden=occult.visibility(s,record)
    return cast,sea,quiet,surf,buoy_hit,old,hidden


def wave_rows(view,region,stride,quiet,surf,sea):
    x0,y0,x1,y1=region
    for top in range(y0,y1,24*stride):
        y,x=np.mgrid[top:min(top+24*stride,y1):stride,x0:x1:stride]
        x,y=x.ravel(),y.ravel()
        if view.w==1024:
            d=quiet.pixel_ray(x+.5,y+.5)
            # At the shallowest angles there can be more than one crossing.
            # Use the first genuine triangle, then its interpolated normal.
            p=np.asarray([tuple(sea.ray_cast(view.eye,Vector(a),60.)[0]) for a in d])
            level,ns,ng=surf.mesh(p[:,0],p[:,1],True)
            assert np.max(np.abs(level-p[:,2]))<.00005
            n=surf.perturb(p,ns,ng,'quiet')
            r=d-2.*quiet.dot(d,n)[...,None]*n
            for i,j,b,k,a,f in zip(x,y,p,n,d,r):
                yield int(i),int(j),Vector(b),Vector(k),Vector(a),Vector(f)
        else:
            for i,j in zip(x,y):
                a=view.aim(float(i)+.5,float(j)+.5)
                p,n,_,_=sea.ray_cast(view.eye,a,40.)
                if p is not None:
                    yield int(i),int(j),p,n,a,a-2.*a.dot(n)*n


def frame(view,bank,opts,stride):
    cast,sea,quiet,surf,buoy_hit,old,_=bank
    region=(605,350,1024,576) if view.w==1024 else (0,0,576,324)
    before=Counter()
    changed={k:Counter() for k in opts}
    tiles={k:Counter() for k in opts}
    extents={k:[] for k in opts}
    solar={k:(paths.axis(a,e),cos(radians(d)/2)) for k,(a,e,d) in KEYS.items()}
    for x,y,w,n,d,r in wave_rows(view,region,stride,quiet,surf,sea):
        limit=(w-view.eye).length
        who,where,_=cast(view.eye,d,limit)
        if who:
            if who in ('T0 · Tide staff','T0 · Mooring lights','T0 · Water towers'):
                before[who]+=1
                for name,c in opts.items():
                    if c.chord(view.eye,where):
                        changed[name][who]+=1
            continue
        ci=-n.dot(d)
        if ci<=0:
            continue
        eta=1./water.IOR
        u=(eta*d+(eta*ci-sqrt(1.-eta*eta*(1.-ci*ci)))*n).normalized()
        kind,point,_=cast(w,u,14.)
        on=kind is not None and kind.endswith(occult.WITNESSES)
        if on:
            before['tread']+=1
        if old.ray_cast(view.eye,d,limit)[0] is not None:
            before['strand']+=1
        # Compare the first sky and marker returns on the actual inlet.
        under=source=None
        length=700.
        if r.z>0 and view.w==1024 and x>=796:
            direct=[k for k,(axis,a) in solar.items() if r.dot(axis)>a]
            if direct or (x>=808 and y<555):
                h,b,_=cast(w,r,700.)
                if h=='T0 · Mooring lights':
                    length=(b-w).length
                    under=buoy_hit(w,r)
                elif not h and direct:
                    under=direct[0]
                if under and sea.ray_cast(w+.002*r,r,length-.002)[0] is None:
                    source=under
                    before[source]+=1
        for key,c in opts.items():
            hit,_,f,_=c.tree.ray_cast(view.eye,d,limit)
            if hit is not None:
                tiles[key][c.material[f]]+=1
                extents[key].append((x,y))
            if on and (hit is not None or c.chord(w,point)):
                changed[key]['tread']+=1
            if hit is not None:
                if source:
                    changed[key][source]+=1
                continue
            if r.z<=0:
                continue
            found,_,_,gap=c.tree.ray_cast(w,r,min(length,30.))
            if found is None:
                continue
            if gap>.002 and sea.ray_cast(w+.002*r,r,gap-.002)[0] is not None:
                continue
            if not source and cast(w,r,gap)[0]:
                continue
            changed[key]['return']+=1
            if on:
                changed[key]['returnOverTread']+=1
            if source:
                changed[key][source]+=1
    for key,c in opts.items():
        area=sum(tiles[key].values())*stride**2
        report=dict(candidateSamples=dict(tiles[key]),areaPx=area,
                    fractionPct=round(100.*area/view.w/view.h,4),
                    limits=[v for col in zip(*extents[key]) for v in (min(col),max(col))],
                    blocked=dict(changed[key]))
        c.report.setdefault('view',{})[view.w]=report
        print(key,view.w,report['limits'],report['fractionPct'],dict(changed[key]),flush=True)
    print('Frame',view.w,stride,dict(before),flush=True)
    return dict(view=view.w,sampling=stride,region=region,reference=dict(before))


def joints(c,obj):
    """Check closed pieces, outward winding and a common physical support."""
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

    return dict(pieces=len(volumes),signedMinM3=min(volumes.values()),edges=len(edges)//2)


def install(s,m,c,water,profile='arc'):
    before=set(s.objects)
    prior=expose.signatures(s)
    stamp=m.build(s,water,profile=profile)
    print('Installed',stamp,flush=True)
    obj=s.objects[stamp['objects'][0]]
    assert stamp['state']=='field' and stamp['lights']==0 and stamp['profile']==profile
    assert set(s.objects)-before=={obj}
    assert len(obj.data.vertices)==len(c.points)
    assert max((v.co-q).length for v,q in zip(obj.data.vertices,c.points))<.00001
    assert list(c.faces)==[tuple(p.vertices) for p in obj.data.polygons]
    assert m.build(s,water)['state']=='installed'
    assert prior==expose.signatures(s)
    print('Checking components',flush=True)
    stamp.update(joints(c,obj))
    return stamp


def contacts(s,c,sea):
    deps=bpy.context.evaluated_depsgraph_get()
    touched=[]
    for host in s.objects:
        if host.type!='MESH' or host.hide_render:
            continue
        if not (host.name.startswith(T.P) or host.name in (
                'T0 · Mooring lights','T0 · Tally marks under the tide',
                'T0 · Eelgrass and river stones','T0 · Tide staff')):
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
            touched.append(host.name)
    print('Physical ties',touched,flush=True)
    assert set(touched)=={T.P+'Sounding 11.6 m',T.P+'Open tide'}
    q=[p.y-T.SKEW*(p.x-.9) for p in c.points]
    assert min(q)>T.BACK[0]
    gap=(min(q)-(T.STAFF[1]-T.SKEW*(T.STAFF[0]-.9)))/hypot(1.,T.SKEW)-.17
    assert gap>.6
    # T3's west opal and all four receivers are wholly before q=9.28.
    origin=Vector((.49,4.86,-.100))
    lampq=origin.y-T.SKEW*(origin.x-.9)+.024*hypot(1.,T.SKEW)
    assert lampq<T.BACK[0]<min(q)
    lamp=0
    for j,(edge,d) in enumerate(T.STAIRS):
        a,b=T.ENDS[j]
        for x in np.linspace(a+.02,b-.02,50):
            for r in (.003,.123,.27,.46,.52,.63,T.BACK[j]-edge-.005):
                point=Vector(T.point(j,x,r))
                for dx in (-.0235,0.,.0235):
                    for dz in (-.006,.006):
                        source=origin+Vector((.190809*dx,-.981627*dx,dz))
                        assert not c.chord(source,point)
                        lamp+=1
    xs=[p.x for p in c.points]
    ys=[p.y for p in c.points]
    probes=dry=0
    shoulder=0
    depths=[]
    clearance=[]
    for x in np.linspace(min(xs),max(xs),161):
        for y in np.linspace(min(ys),max(ys),151):
            p=Vector((x,y,1.))
            top=c.tree.ray_cast(p,-Z)[0]
            if top is None:
                continue
            g=bed.ray_cast(p,-Z)[0].z
            w=sea.ray_cast(p,-Z)[0].z
            p.z=-12.3
            root=c.tree.ray_cast(p,Z)[0].z
            if root>=g:
                # The small projecting nosings and the bevel extend beyond
                # the plinth. Test for real bearing within 6 cm horizontally.
                shoulder+=1
                foot=Vector((x,y,-11.899))
                closest=c.tree.find_nearest(foot,.06)[0]
                assert closest is not None, (root,g,top)
                root=closest.z
            assert root<g<top.z, (root,g,top)
            dry+=int(top.z>w)
            probes+=1
            depths.append(g-root)
            clearance.append(hypot(x-port.BUOYS[0][0],y-port.BUOYS[0][1])-.523)
    return dict(ties=touched,front=min(q),lampQMax=lampq,opalPaths=lamp,
                staffMarginM=gap,bedMarginM=min(depths),probes=probes,dry=dry,shoulder=shoulder,
                buoyGapEstimateM=min(clearance))


def entrance(c,bank,filename):
    """Material occupancy, not a render. Also check direct key exposure."""
    view=View('inlet',1024)
    cast,sea,*_=bank
    symbols=dict(ink='X',blue='B',gold='o',brass='g',glass='*',
                 ivory='.',cream='+',sand=':',core='-')
    labels={k:Counter() for k in ('lower','upper')}
    hot={k:Counter() for k in ('gate','dawn','day')}
    sources={k:paths.axis(*KEYS[k][:2]) for k in hot}
    rows=[]
    for y in range(368,480):
        line=''
        for x in range(842,1024):
            d=view.aim(x+.5,y+.5)
            p,n,f,L=c.tree.ray_cast(view.eye,d,22.)
            if p is None or sea.ray_cast(view.eye,d,L)[0] is not None:
                line+=' '
                continue
            who=cast(view.eye,d,L)[0]
            if who:
                line+='|' if who=='T0 · Tide staff' else '#'
                continue
            material=c.material[f]
            side='upper' if p.y-T.SKEW*(p.x-.9)>c.size[7]+c.size[2]-.03 else 'lower'
            labels[side][material]+=1
            if material in ('ivory','cream','sand') and n.z>.5:
                labels[side]['paleTop']+=1
                for name,sun in sources.items():
                    a=p+.0002*sun
                    if n.dot(sun)>0 and not c.cut(a,sun) and not cast(a,sun,700.)[0]:
                        hot[name][side]+=1
            line+=symbols[material]
        if line.strip():
            rows.append(str(y)+' '+line)
    OUT.mkdir(exist_ok=True)
    (OUT/(filename+'.txt')).write_text('\n'.join(rows)+'\n',encoding='utf-8')
    return dict(counts=labels,sun=hot,legend=symbols)


def other_views(c):
    # Clip each polygon against all four frustum planes in every named camera.
    counts={}
    for name in expose.VIEWS:
        cam=View(name,1024)
        planes=[cam.f]
        for axis,half in ((cam.x,cam.w/2),(cam.y,cam.h/2)):
            for sign in (-1,1):
                planes.append(cam.f*half+axis*(sign*cam.k))
        vertices=[p-cam.eye for p in c.points]
        keep=0
        for face in c.faces:
            poly=[vertices[i] for i in face]
            for d in planes:
                if not poly:
                    break
                out=[]
                for a,b in zip(poly,poly[1:]+poly[:1]):
                    pa,pb=a.dot(d),b.dot(d)
                    if pa>=0:
                        out.append(a)
                    if (pa>=0)!=(pb>=0):
                        out.append(a.lerp(b,pa/(pa-pb)))
                poly=out
            keep+=int(bool(poly))
        counts[name]=keep
    print('Camera frusta',counts,flush=True)
    # Actual buoys, lighthouse pupils and exit through the entrance in air.
    for x,y in port.BUOYS:
        for i in range(-4,5):
            for j in range(-4,5):
                assert not c.chord(EYE,Vector((x+i*.13,y,max(.01,.905+j*.215))))
    for which in ('Near','Far'):
        target=Vector(port.TOWERS[which][0])
        assert not c.chord(EYE,target)
    return counts

def rise(c):
    # For q>9.28 and z>=-.14 use a lower slope bound over each
    # finite source disc. An affine inequality holds on a triangle
    # as soon as every vertex obeys it.
    slopes={}
    maxrise=max((p.z+.14)/(p.y-T.SKEW*(p.x-.9)-T.BACK[0]) for p in c.points)
    for k,(a,e,diam) in KEYS.items():
        eps=2*sin(radians(diam)*.25)
        d=paths.axis(a,e)
        slopes[k]=(d.z-eps)/(d.y+eps-T.SKEW*(d.x+eps))
    print('Rise',maxrise,slopes,flush=True)
    return dict(bound=maxrise,disc=slopes)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--screen',action='store_true')
    parser.add_argument('--trial',action='store_true')
    parser.add_argument('--open',action='store_true',help='Test a longer apron and the original Strand')
    ns=parser.parse_args()
    if sum((ns.open,ns.trial,ns.screen))>1:
        parser.error('Choose one survey')
    start=perf_counter()
    m=module()
    if ns.screen:
        opts={k:Candidate(v) for k,v in SIZES.items()}
    else:
        detailed={
            'wharf':(4.21,.313,2.056,3.765,.117,.281,.162,10.145),
            'east':(4.444,.286,1.87,3.52,.118,.275,.186,10.476),
            'jetty':(4.61,.276,1.85,3.43,.123,.284,.127,10.67),
            'arc':m._SIZE}
        if ns.open:
            detailed={'original':m._SIZE,'open':(4.658,.306,1.598,2.951,.097,.249,.129,11.644),
                      'shell':m._SHELL}
        opts={k:Candidate(v,m._structure) for k,v in detailed.items()}
        if ns.open:
            from scenes.tide_gate import strand
            def archived(h,size):
                return strand._structure(h,strand._frame(T.BACK[0],T.SKEW,size),size)
            opts['strand']=Candidate(strand._SIZE,archived)
    fitted='shell' if ns.open else 'arc'
    stride=3 if ns.screen else (2 if ns.trial else 1)
    s,record=launch()
    bank=current(s,record)
    cast=bank[0]
    result=dict(host=str(ARCHIVE),screen=ns.screen,trial=ns.trial,
                source=sha256((HOME/'causeway.py').read_bytes()).hexdigest())
    result['risers']={}
    result['frames']={}
    if not ns.screen:
        result['support']=contacts(s,opts[fitted],bank[1])
        result['views']=other_views(opts[fitted])
        if ns.open:
            result['clearance']=rise(opts[fitted])
        result['material']=entrance(opts[fitted],bank,'shell' if ns.open else 'occupancy')
        print('Entrance materials',result['material'],flush=True)
        print('Support',result['support'],flush=True)
    result['mirror']=mirrors(cast,opts,497)
    for name,w in (('inlet',1024),('shelf',576)):
        view=View(name,w)
        result['risers'][name]=flat_visibility(view,cast,opts)
        result['frames'][name]=frame(view,bank,opts,stride)
    result['incident']=incident(View('inlet',1024),cast,opts,18 if stride>1 else 36,
                                4 if stride>1 else 9)
    result['power']={k:power(cast,opts,record['parts']['water'],k,.057 if stride>1 else .027)
                     for k in KEYS}
    result['variants']={k:c.report for k,c in opts.items()}
    for key,c in opts.items():
        print(key,c.report['incidentLost'][:2],flush=True)
    if not ns.screen:
        for name in bank[-1]:
            s.objects[name].hide_set(False)
        col=s.collection.children[record['parts']['strand']['collection']]
        assert m.build(s,record['parts']['water'])['state']=='strand'
        s.collection.children.unlink(col)
        result['install']=install(s,m,opts[fitted],record['parts']['water'],fitted)
        print('Fit',result['install'],flush=True)
    result.update(seconds=round(perf_counter()-start,2))
    dest='screen' if ns.screen else ('trial' if ns.trial else 'verified')
    if ns.open:
        dest='open'
    OUT.mkdir(exist_ok=True)
    (OUT/(dest+'.json')).write_text(json.dumps(result,indent=2),encoding='utf-8')
    print('Total',result['seconds'],flush=True)


if __name__=='__main__':
    main()

