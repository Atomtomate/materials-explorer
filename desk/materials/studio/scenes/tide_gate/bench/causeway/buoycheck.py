"""Validate the rigid mooring move on the frozen model-12 harbour, CPU geometry only."""
from argparse import Namespace
from hashlib import sha256
from math import hypot,sqrt
from time import perf_counter
from gaps import (PROOF,ARCHIVE,HOME,OUT,EYE,F,X,Y,bpy,Vector,BVHTree,Counter,np,json,
                  expose,port,custom,direction,screen,stairs,station,trial,draft)
from scenes.tide_gate.bench import solar,paths,occult


def launch():
    args=Namespace(view='inlet',width=1024,seed=PROOF['seed'],samples=1,
                   bounces=PROOF['volumeBounces'],lamps=['all'],groups=True,
                   without=[],control=[],fit=list(PROOF['fit'].values()),
                   fittings=PROOF['fittings'],craft=PROOF['craft'],
                   focus='chord',sub=4,flux_seed=609,spectrum='quiet')
    s,record=expose.assemble(args,'night')
    for key in ('fit','fittings','craft','objects','faces','seed'):
        assert record[key]==PROOF[key],key
    assert record['device']['backend']=='CPU'
    return s,record


def system(s):
    """Lights, VDB helpers, volume materials and circuit assignments."""
    helpers={}
    volume=[]
    related=[]
    local=[]
    for o in s.objects:
        group=(o.get('tideCircuit'),o.lightgroup)
        if 'Buoys' in group or (o.parent and o.parent.name=='T0 · Mooring lights'):
            related.append(o.name)
        has_volume=(o.type=='MESH' and any(m and m.node_tree and any(
            n.inputs['Volume'].is_linked for n in m.node_tree.nodes if n.type=='OUTPUT_MATERIAL')
            for m in o.data.materials))
        if has_volume:
            volume.append(o.name)
        if o.type not in ('VOLUME','LIGHT') and not has_volume:
            continue
        helpers[o.name]=dict(kind=o.type,circuit=group,transform=list(map(list,o.matrix_world)),
                             visible=not o.hide_render,energy=getattr(o.data,'energy',None))
        if o.type=='LIGHT':
            corners=[o.matrix_world.translation]
        else:
            corners=[o.matrix_world@Vector(p) for p in o.bound_box]
        for x,y in ((X,Y),(9.74,17.1)):
            if (min(p.x for p in corners)-1.<x<max(p.x for p in corners)+1. and
                    min(p.y for p in corners)-1.<y<max(p.y for p in corners)+1.):
                local.append(o.name)
                break
    return dict(helpers=helpers,volumeBoundaries=volume,buoyCircuit=related,
                closeToBerth=local,types=dict(Counter(o.type for o in s.objects)))


def geometry(obj):
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    d=ev.data
    xyz=np.empty((len(d.vertices),3),'f')
    d.vertices.foreach_get('co',xyz.ravel())
    attributes={}
    for name in ('Tide turning coordinates',):
        a=d.attributes[name]
        buf=np.empty((len(a.data),3),'f')
        a.data.foreach_get('vector',buf.ravel())
        attributes[name]=sha256(buf.tobytes()).hexdigest()
    faces=[(tuple(f.vertices),f.material_index,f.use_smooth) for f in d.polygons]
    attrs=dict(materials=[m.name for m in d.materials],
               faces=sha256(repr(faces).encode()).hexdigest(),attributes=attributes,
               vertexCount=len(xyz),faceCount=len(faces))
    where=np.where(xyz[:,1]<23.,0,np.where(xyz[:,1]<45.,1,2))
    names=[d.materials[i].name for f,i,k in faces]
    optical=Counter()
    for (f,i,k),name in zip(faces,names):
        assert len({where[j] for j in f})==1
        if name.endswith(('Buoy mantle','Flint lantern')):
            optical[str(where[f[0]])+' '+name]+=1
    attrs['optical']=dict(optical)
    mat=d.materials['T0 · Buoy mantle']
    node=next(p for p in mat.node_tree.nodes if p.type=='BSDF_PRINCIPLED')
    attrs.update(strength=node.inputs['Emission Strength'].default_value,
                 colour=list(node.inputs['Emission Color'].default_value),
                 stations=[int((where==j).sum()) for j in range(3)])
    lens=d.materials['T0 · Flint lantern']
    glass=next(p for p in lens.node_tree.nodes if p.type=='BSDF_PRINCIPLED')
    ior=glass.inputs['IOR'].default_value
    return xyz,where,attrs,(BVHTree.FromObject(obj,bpy.context.evaluated_depsgraph_get()),names,ior)


def medium(origin,u,optics):
    """Follow both sides of the physical chimney, then its actual luminous mesh."""
    bank,faces,index=optics
    through=1.
    front=None
    for j in range(4):
        p,n,key,distance=bank.ray_cast(origin,u,90.)
        if p is None:
            return 0.,front
        if front is None:
            front=distance
        if faces[key].endswith('Buoy mantle'):
            return through,front
        if not faces[key].endswith('Flint lantern'):
            return 0.,front
        ci=-n.dot(u)
        if ci<0:
            n,ci=-n,-ci
        ci=min(1.,ci)
        eta=1./index if j%2==0 else index
        ct=1.-eta*eta*(1.-ci*ci)
        if ct<=0.:
            return 0.,front
        ct=sqrt(ct)
        Rs=((eta*ci-ct)/(eta*ci+ct))**2
        Rp=((ci-eta*ct)/(ci+eta*ct))**2
        through*=1.-.5*(Rs+Rp)
        u=(eta*u+(eta*ci-ct)*n).normalized()
        origin=p+.00006*u
    return 0.,front


def lens_test(cast,target,optics):
    ray=Vector(target)-EYE
    axis=ray.normalized()
    t=ray.y+.012*ray.z
    u=512.+F*(1.000144**.5)*ray.x/t
    v=288.-F*(ray.z-.012*ray.y)/t
    assert cast(EYE,axis,ray.length-.37)[0] is None
    cover=[]
    clipped=0
    side=4
    rx,ry=(int(F*.239/t)+2,int(F*.243/t)+2)
    for i in range(-side*rx,side*rx):
        for j in range(-side*ry,side*ry):
            d=direction(u+(i+.5)/side,v+(j+.5)/side)
            weight,r=medium(EYE,d,optics)
            if not weight:
                continue
            if cast(EYE,d,r-.001)[0] is not None:
                clipped+=1
                continue
            cover.append(weight)
    assert cover
    return dict(axis=list(axis),distance=ray.length,centrePx=[u,v],
                samples=len(cover),blocked=clipped,division=side,
                apparentPx=len(cover)/side**2,
                effectivePx=sum(cover)/side**2,meanTransmission=sum(cover)/len(cover))


def mirrors(cast):
    eye=Vector((EYE.x,EYE.y,-EYE.z))
    counts={}
    for a in (21.,22.5):
        n=0
        for d in solar.disc(paths.axis(a,8.2),.65,497):
            p=eye-d*(eye.z/d.z)
            if cast(EYE,(p-EYE).normalized(),(p-EYE).length)[0] or cast(p,d,700.)[0]:
                continue
            n+=1
        counts[a]=n
    for k,data in {**port.TOWERS,'Beam':port.GATE}.items():
        v=Vector(data[0])-EYE
        assert cast(EYE,v.normalized(),v.length-.739)[0] is None,k
    return counts


def full_gap(rows,cast,edge):
    """Air down to first tide intersection, across every column of the float."""
    water={}
    low,high={},{}
    for x,y,d,p,r,L,ahead in rows:
        if p is None:
            continue
        name=cast(EYE,d,L)[0]
        water[x,y]=name
        if name=='T0 · Mooring lights':
            low[x]=max(low.get(x,-1),y)
        if name==edge:
            high[x]=min(high.get(x,999),y)
    assert low and set(low)<=set(high)
    widths=[]
    counts=Counter()
    for x in low:
        widths.append(high[x]-low[x]-1)
        counts.update(water[x,y] or 'tide' for y in range(low[x]+1,high[x]))
    return dict(columns=len(low),minimum=min(widths),median=float(np.median(widths)),
                surfaces=counts)


def reflected(rows,cast,sea,optics):
    """First return on the gap between the full float and the unchanged Arc."""
    sites=[]
    strength=[]
    for x,y,d,p,r,L,ahead in rows:
        if not (p is not None and r.z>0 and 900<=x<=975 and 366<=y<404):
            continue
        if ahead['arc'][0] or cast(EYE,d,L)[0] is not None:
            continue
        v,limit=medium(p,r,optics)
        if not v or limit>15.:
            continue
        if cast(p,r,limit-.001)[0] or sea.ray_cast(p+.002*r,r,limit-.002)[0] is not None:
            continue
        sites.append((x,y))
        strength.append(v)
    return dict(count=len(sites),byRow=dict(Counter(y for x,y in sites)),sites=sites,
                transmissionSum=sum(strength))


def main():
    start=perf_counter()
    m=custom('mooring')
    s,record=launch()
    part=record['parts']['port']
    obj=s.objects['T0 · Mooring lights']
    wet=s.objects['Water · Open tide']
    prior=system(s)
    stamp=expose.signatures(s)
    print('Volume and light helpers',prior['types'],prior['buoyCircuit'],prior['closeToBerth'])
    sea=BVHTree.FromObject(wet,bpy.context.evaluated_depsgraph_get())
    fixtures=stairs()
    rows=screen(sea,wet,fixtures)
    probe=station(0)
    sources=(obj.data,obj.get('tideStudyMesh'),obj.get('tideOriginalMesh'))
    old,which,meta,initial=geometry(obj)
    assert meta['strength']==17.
    print('Source',meta,flush=True)
    stats=dict(host=str(ARCHIVE),source=sha256((HOME/'mooring.py').read_bytes()).hexdigest(),
               before=prior,carrier=meta)
    for state in ('control','field','control','field'):
        stamp2=m.build(s,part,state)
        bpy.context.view_layer.update()
        assert prior==system(s) and stamp==expose.signatures(s)
        assert sources==(obj.data,obj.get('tideStudyMesh'),obj.get('tideOriginalMesh'))
        now,ids,same,optics=geometry(obj)
        assert np.array_equal(which,ids) and same==meta
        change=np.array(stamp2['translation'])
        err=float(np.abs(now-old-(which[:,None]==0)*change).max())
        assert err<.000003 and np.array_equal(now[ids>0],old[ids>0]),err
        if state in stats:
            continue
        assert not optics[0].overlap(fixtures['arc'])
        assert not optics[0].overlap(fixtures['shell'])
        assert optics[0].overlap(sea)
        idx=trial(rows,sea,probe,change[1],change[0]-X*change[1]/(Y-EYE.y),change[2])
        cast,hidden=occult.visibility(s,record)
        channels=[lens_test(cast,t,optics) for t in m.pupils(s)]
        actual=full_gap(rows,cast,record['parts']['causeway']['objects'][0])
        print('Harbour gap',actual,flush=True)
        out=dict(visibility=idx,lamps=channels,part=stamp2,maxErrorM=err,
                 reflected=reflected(rows,cast,sea,optics),key=mirrors(cast),
                 gap=actual)
        stats[state]=out
        print(state,idx['arc'],idx['shell'],idx['water'],out['key'],out['reflected']['byRow'])
        print('Pupils',channels,flush=True)
        for name in hidden:
            s.objects[name].hide_set(False)
        bpy.context.view_layer.update()
    assert len(obj.modifiers)==1
    assert stats['control']['key']==stats['field']['key']
    assert stats['control']['lamps'][1:]==stats['field']['lamps'][1:]
    assert stats['field']['gap']['minimum']>=12
    assert set(stats['field']['gap']['surfaces'])=={'tide'}
    assert abs(stats['control']['visibility']['water']['average']-
               stats['field']['visibility']['water']['average'])<.000003
    stats['seconds']=round(perf_counter()-start,2)
    OUT.mkdir(exist_ok=True)
    (OUT/'mooring.json').write_text(json.dumps(stats,indent=2),encoding='utf-8')
    print('Verified',stats['seconds'],flush=True)


if __name__=='__main__':
    main()

