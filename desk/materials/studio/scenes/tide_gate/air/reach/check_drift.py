"""Dry comparison of wall D with one local vertical redistribution.

Use -m cycles_device. No scene render or new light. Reads the archived
hatch-3 mask, camera and the receipt for D's dawn inlet.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import math
import bpy
import numpy as np
from check_wall import build
from pathcheck import values,transmission
from scenes.tide_gate.air import drift,wall,wind

HERE=Path(__file__).resolve().parent


def digest(p):
    return sha256(Path(p).read_bytes()).hexdigest()


def read(p):
    return json.loads(Path(p).read_text(encoding='utf-8'))


def guards(p):
    x,y,z=p
    u=x-drift.BASE[0]
    v=y-drift.BASE[1]
    return (u-drift.SHEAR*v,u+drift.CROSS*v)


def witnesses(paths,source):
    """Both the sightline and the throw to real water. Flat mesh at Z=0."""
    eye=np.array(paths['camera'][0])
    light=source['parts']['port']['lights']['Beam']
    lamp=np.array(light['exit'])
    def ray(x,y):
        f=1536*32/36
        return np.array([(x-768)*math.hypot(1,.012),f-.012*(432-y),
                         432-y+.012*f])
    rays={}
    for y,x0,x1 in paths['receiverMasks']['waterCore']['scanlines']:
        for x in range(x0,x1):
            d=ray(x+.5,y+.5)
            pt=eye-eye[2]*d/d[2]
            for label,p in [('eye',eye),('light',lamp)]:
                rays[f'core-{label}-{x}-{y}']=(p,pt)
    # The far bands are beyond the right bank. Stop on its far box face
    # rather than extending a camera ray behind a close painted surface.
    for width,samples in paths['coverage'].items():
        scale=int(width)/1536
        for name,band in samples.items():
            left,top,right,bottom=band['box']
            end=min(54.23,paths['contacts'][name]['target'][1])
            for j in range(top,bottom):
                for i in range(left,right):
                    d=ray((i+.5)/scale,(j+.5)/scale)
                    rays[f'band-{name}-{width}-{i}-{j}']=(eye,eye+(end-eye[1])*d/d[1])
    for key in ['gatePupil','nearTower','farTower','hullEnamel','hull','cabin','receiver']:
        rays[key]=(eye,np.array(paths['contacts'][key]['target']))
    water=np.array(paths['contacts']['receiver']['target'])
    shaft=np.array(paths['solar']['shaft']['start'])
    rays.update(throw=(lamp,water),shaftLight=(lamp,shaft),shaftView=(eye,shaft),
                gate=(eye,np.array([21.5,65.,7.4])))
    # Both guards are affine. Each interval's maximum occurs at an endpoint.
    # A line that misses the box in Y needs no guard.
    margin=[]
    for name,(a,b) in rays.items():
        low,high=sorted(((44.57-a[1])/(b[1]-a[1]),(54.23-a[1])/(b[1]-a[1])))
        u,v=max(0.,low),min(1.,high)
        if v<u:
            continue
        coords=np.array([guards(a+t*(b-a)) for t in (u,v)])
        clearance=np.array([pair[0] for pair in drift.GUARDS])-np.max(coords,axis=0)
        margin.append((float(max(clearance)),name))
    assert min(margin)[0]>0,min(margin)
    return rays,dict(total=len(rays),crossingDepth=len(margin),minGuard_m=min(margin)[0],
                     controllingPath=min(margin)[1])


def grid(s,material,bank,count,nx=112,ny=96):
    size=np.array(bank['radii'])*2
    low=np.array(bank['centre'])-.5*size
    x,y,z=[lo+step*(np.arange(n)+.5)/n for lo,step,n in zip(low,size,(nx,ny,count))]
    X,Y=np.meshgrid(x,y)
    g=guards((X,Y,0))
    zone=(g[0]>=drift.GUARDS[0][1]) & (g[1]>=drift.GUARDS[1][1])
    dry=(g[0]<=drift.GUARDS[0][0]) | (g[1]<=drift.GUARDS[1][0])
    sigma=np.empty((ny,nx,count),dtype=np.float32)
    for k in range(0,ny,12):
        points=np.stack(np.meshgrid(x,y[k:k+12],z,indexing='xy'),axis=-1).reshape(-1,3)
        sigma[k:k+12]=values(s,material,points).reshape(-1,nx,count)
    tau=sigma.sum(axis=2,dtype=np.float64)*size[2]/count
    def report(where):
        profile=sigma[where].sum(axis=0,dtype=np.float64)
        total=profile.sum()
        mean=(profile*z).sum()/total
        return dict(crossSection_m2=float(total*np.prod(size)/(nx*ny*count)),
                    centroid_m=float(mean),sd_m=float(np.sqrt((profile*(z-mean)**2).sum()/total)),
                    under075=float(profile[z<.75].sum()/total),
                    above150=float(profile[z>=1.50].sum()/total),
                    meanProfilePerM=(profile/int(where.sum())).tolist())
    out=dict(whole=report(X>0),outer=report(zone),nz=count,nx=nx,ny=ny)
    return out,tau,zone,dry


def carrier(s,material,bank):
    # All six actual box faces; include the lower waterline boundary.
    rng=np.random.default_rng(8149)
    probes=[]
    for k in range(3):
        for sign in (-1,1):
            p=rng.uniform(-1,1,(1024,3))
            p[:,k]=sign
            probes.append(bank['centre']+p*np.array(bank['radii']))
    edge=values(s,material,np.concatenate(probes))
    assert edge.max()<1.e-7
    return dict(count=len(edge),maxPerM=float(edge.max()))


def audit(args):
    record=read(args.dawn)
    paths=read(args.paths)
    assert record['driver']==digest(HERE/'harbour.py')
    assert record['variantHash']==paths['integrals']['wall']['source']==digest(wall.__file__)
    assert record['source']==read(HERE/'lock.json')['host']
    assert record['mood']=='dawn' and record['lights']['Beam']
    assert paths['camera']==record['camera']
    rays,segments=witnesses(paths,record)
    modules=[wind.__file__,wall.__file__,drift.__file__,__file__,
             HERE/'check_wall.py',HERE/'pathcheck.py']
    data={'inputs':{Path(p).name:digest(p) for p in modules},'dawn':digest(args.dawn),
          'version':bpy.app.version_string,'paths':segments,'maps':{},'transport':{},'tests':{}}
    maps=data['maps']
    prior={}
    for label,mod in [('wall',wall),('drift',drift)]:
        s,banks,device=build(mod,'day',enabled=True)
        assert device==record['device']
        data['device']=device
        if label=='wall':
            base=banks
        else:
            assert {k for k in base if base[k]!=banks[k]}=={drift.BANK}
            assert {k:v for k,v in banks[drift.BANK].items() if k!='redistribution'}==base[drift.BANK]
        data['transport'][label]=banks[drift.BANK]
        obj=s.objects['T1 · '+drift.BANK]
        m=obj.active_material
        g=maps[label]={}
        g['edge']=carrier(s,m,banks[drift.BANK])
        g['nodes']=len(m.node_tree.nodes)
        g['support']=[banks[drift.BANK]['centre'],banks[drift.BANK]['radii']]
        for nz in (128,256):
            result,tau,zone,dry=grid(s,m,banks[drift.BANK],nz)
            g[str(nz)]=result
            if label=='wall':
                prior[nz]=tau
            else:
                d=tau-prior[nz]
                err=dict(maxColumnTau=float(abs(d).max()),
                         relativeL1=float(abs(d).sum()/prior[nz].sum()),
                         maxProtectedTau=float(abs(d[dry]).max()),
                         outerRelativeL1=float(abs(d[zone]).sum()/prior[nz][zone].sum()))
                data['tests'][str(nz)]=err
                print('Tau difference',nz,err,flush=True)
            print(label,nz,'m²',result['whole']['crossSection_m2'],
                  'outer z',result['outer']['centroid_m'],'low',result['outer']['under075'],
                  'high',result['outer']['above150'],flush=True)
        t=transmission(s,[obj],rays,.01)
        g['rightOnlyT']={k:x['T'] for k,x in t.items()}
    for label in ('whole','outer'):
        a,b=(maps[k]['256'][label]['crossSection_m2'] for k in ('wall','drift'))
        assert abs(b/a-1)<.001
    assert data['tests']['256']['relativeL1']<.002
    assert data['tests']['256']['maxProtectedTau']<1.e-5
    error=max(abs(maps['wall']['rightOnlyT'][k]-maps['drift']['rightOnlyT'][k]) for k in rays)
    assert error<1.e-5
    data['paths']['maxTransmissionDifference']=error
    assert build(drift,'night',enabled=True)[1]==banks
    assert build(drift,'dawn',enabled=False)[1]==banks
    assert build(drift,'day','control',True)[1]==base
    print('Stable light and medium states, guard',segments,flush=True)
    args.output.write_text(json.dumps(data,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('dawn',type=Path)
    p.add_argument('output',type=Path)
    p.add_argument('--paths',type=Path,default=HERE/'rays.json')
    audit(p.parse_args())
