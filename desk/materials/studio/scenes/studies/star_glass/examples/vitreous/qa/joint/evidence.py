"""Check archived contact proofs without Blender. Use --record only when reauthoring."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from PIL import Image
from ..measure import FIELDS,GATE,read,digest,pick,luma

HERE=Path(__file__).resolve().parent
LIVE=HERE.parents[6]/'.work/study-star_glass/vitreous/live'
PLATES=HERE/'plates'
LOG=HERE/'evidence.json'
FILES=('joint-data.js','joint-rays.js')
SERIES={'reading':('empty','seated','lifted','aligned','fired'),'cut':('fired',),'arch':('fired',)}
GATES={'reading':(1188,64),'cut':(1188,64),'arch':(1188,64)}
REFERENCE=json.loads((HERE.parent/'evidence.json').read_bytes())


def extract(path):
    return json.loads(path.read_text(encoding='utf-8').split('=',1)[1].strip().rstrip(';'))


def record():
    info={'common':{},'gates':{},'files':{},'frames':{}}
    PLATES.mkdir(exist_ok=True)
    for name in FILES:
        path=HERE/name
        path.write_bytes((LIVE/name).read_bytes())
        info['files'][name]=digest(path)
    for view,stages in SERIES.items():
        w,count=GATES[view]
        for stage in stages:
            key=f'{view}-{stage}'
            source=LIVE/f'joint-{key}-{w}-{count}'
            data=json.loads(source.with_suffix('.json').read_bytes())
            assert data['stage']==stage and data['view']==view
            assert data['visible']==(stage!='empty')
            assert data['outwardMm']==(.18 if stage=='lifted' else 0.)
            common=pick(data,FIELDS)
            assert common==REFERENCE['common']
            info['common']=common
            gate=pick(data,GATE+('fieldMm','sliceZ'))
            assert info['gates'].setdefault(view,gate)==gate
            assert data['samples']==count
            frame=read(source.with_suffix('.png'))
            assert frame.width==w
            assert list(frame.size)==[dim-data['guard']*2 for dim in data['resolution']]
            assert sha256(frame.tobytes()).hexdigest()==data['rgb']
            target=PLATES/(key+'.webp')
            frame.save(target,format='WEBP',method=6,lossless=True)
            assert read(target).tobytes()==frame.tobytes()
            info['frames'][key]=dict(stage=stage,view=view,size=list(frame.size),rgb=data['rgb'],
                                     sha256=digest(target),outwardMm=data['outwardMm'],visible=data['visible'])
    LOG.write_text(json.dumps(info,indent=2)+'\n',encoding='utf-8')


def project_lip(profile,gate):
    # Right wall of the left stroke of the 0 at the transverse station.
    # This is the projected distance between the rim and the end of the
    # exposed wall, without refraction, blur or an added outline.
    vertices=np.array(profile['fit']['glass'])
    end=profile['fit']['widths'][2][1]
    wall=vertices[abs(vertices[:,0]-end)<1.]
    rim=wall[np.argmin(wall[:,1])]
    mouth=wall[np.argmin(abs(wall[:,0]-end))]
    assert 34.8<mouth[1]-rim[1]<35.2
    up=np.array([-.26,.903,.365])
    up/=np.linalg.norm(up)
    zero=np.array([0.,0.,1.])-up*up[2]
    zero/=np.linalg.norm(zero)
    angle=np.radians(40.-26.)
    normal=zero*np.cos(angle)+np.cross(up,zero)*np.sin(angle)
    tangent=np.cross(up,normal)
    org=np.array([-299.,339.,-12.])+up*profile['height']+normal*profile['datum']
    points=org+np.array([rim,mouth])@np.array([tangent,-normal])*.001
    camera=np.asarray(gate['matrix'])
    q=(points-camera[:3,3])@camera[:3,:3]
    xy=q[:,:2]/(-q[:,2:])*gate['resolution'][0]*gate['focal']/gate['sensor']
    return np.linalg.norm(xy[1]-xy[0])

def metrics(image):
    bright=image[358:421,560:771]>105
    assert np.all(bright.any(axis=1))
    first=560+np.argmax(bright,axis=1)
    last=770-np.argmax(bright[:,::-1],axis=1)
    return np.median((first+last)/2),np.median(last-first+1)


def report():
    evidence=json.loads(LOG.read_bytes())
    assert evidence['common']==REFERENCE['common']
    assert set(evidence['frames'])=={f'{v}-{s}' for v in SERIES for s in SERIES[v]}
    assert set(evidence['frames'])=={p.stem for p in PLATES.glob('*.webp')}
    for name in FILES:
        assert evidence['files'][name]==digest(HERE/name)
    profile=extract(HERE/FILES[0])
    assert profile['height']==2.683
    dial=project_lip(profile,REFERENCE['cameras']['dial'])
    phone=dial*390/1584
    projections=[dial,phone,project_lip(profile,evidence['gates']['reading']),project_lip(profile,evidence['gates']['cut'])]
    assert np.allclose(projections,[.318,.078,3.365,16.035],atol=.005)
    print('Exposed lip. Projected pixels at 18x, 390 px, across 40, section',np.round(projections,3))
    positions=profile['joint']['widths']
    assert len(positions)==4 and profile['fit']['widths']==positions
    assert profile['joint']['pairedTriangles']==113800
    assert np.allclose(np.array(positions)[:,4:7],[35.,80.,115.],atol=.11)
    assert profile['fit']['samples']==profile['joint']['samples']==1721
    assert np.isclose(positions[2][-1],472.48,atol=.1)
    measured=np.asarray(profile['fit']['contacts'])
    assert measured.shape==(36,5)
    assert measured[:,1].sum()==65232 and measured[:,2].sum()==24284
    assert np.allclose(measured[4],[40,1378,504,8.68975,3.51355],atol=.00001)
    assert .03<profile['fit']['diagonals']['maxUm']<.032
    print('Joint. Matched triangles and samples',profile['joint']['pairedTriangles'],
          profile['joint']['samples'],'Areas of 40',measured[4,3:].round(4))
    data=extract(HERE/FILES[1])
    order=data['labels']
    mask=np.array([list(row) for row in data['pixels']],int)
    assert mask.shape==(147,196)
    assert list(np.bincount(mask.ravel()))==[0,5208,467,197,4961,17979]
    assert data['paths']['703']['kind']=='return'
    rows=data['y0']+data['step']*np.arange(len(mask))
    cols=data['x0']+data['step']*np.arange(mask.shape[1])
    images={}
    for key,proof in evidence['frames'].items():
        target=PLATES/(key+'.webp')
        assert digest(target)==proof['sha256']
        image=read(target)
        assert list(image.size)==proof['size']
        assert sha256(image.tobytes()).hexdigest()==proof['rgb']
        gate=evidence['gates'][proof['view']]
        assert gate['sliceZ']==profile['height']
        assert gate['samples']==GATES[proof['view']][1]
        assert proof['visible']==(proof['stage']!='empty')
        assert proof['outwardMm']==(.18 if proof['stage']=='lifted' else 0.)
        if proof['view']=='reading':
            images[proof['stage']]=luma(image)
            if proof['stage'] in ('seated','empty','lifted'):
                for x,entry in data['paths'].items():
                    level=images[proof['stage']][entry['row'],int(x)]
                    assert abs(entry[proof['stage']]-level)<.0006
                assert len(data['markers'][proof['stage']])==4
    assert np.allclose(metrics(images['seated']),[647,43])
    assert np.allclose(metrics(images['lifted']),[635.5,54])
    for key,Y in images.items():
        if key=='empty':
            continue
        print(key,'stroke centre and width',metrics(Y),'row 395',Y[395,[647,703,751,927]].round(2))
        if key=='lifted':
            continue
        d=(images['empty']-Y)[np.ix_(rows,cols)]
        for label in ('return','blue'):
            delta=d[mask==order.index(label)]
            part=100*np.mean(delta>5)
            if key=='seated':
                assert abs(part-(82.75 if label=='return' else 3.87))<.01
            print(' ',label,'samples, mean loss, fraction over five in percent',
                  len(delta),round(delta.mean(),2),round(part,3))
    for a,b in [('seated','aligned'),('aligned','fired')]:
        if a in images and b in images:
            delta=np.abs(images[a]-images[b])
            print(a,b,'absolute change, mean, P99 and percent over ten',
                  np.round([delta.mean(),np.percentile(delta,99),100*np.mean(delta>10)],4))
            assert metrics(images[b])==metrics(images['seated'])
            core=delta[334:470,635:652]
            edge=delta[332:481,884:911]
            print(' At the white centre, at the edge and in the band',
                  np.round([core.mean(),edge.mean(),delta[338:454,692:719].mean()],4))
    print(len(evidence['frames']),'native contact plates verified')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--record',action='store_true',help='Replace archived proofs from a full working series.')
    if parser.parse_args().record:
        record()
    report()
