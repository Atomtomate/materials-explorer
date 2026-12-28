"""Check the staff's five lower labels and enamel sleeves on each real picture."""
import argparse
import ast
from pathlib import Path
import numpy as np
from survey import HERE,SCRATCH,read,dump,digest,luminance
from meter import load,same,BORDER
from paths import EYE,pixel_ray,filter_nodes,dot,unit

FOOT=np.array([4.2,4.614,0.])
FRONT=unit((EYE-FOOT)*np.array([1.,1.,0.]))
RIGHT=np.cross([0.,0.,1.],FRONT)


def digits(src):
    # The frozen 6 by 10 centre lines, read as data without importing Blender.
    location=src/'model-10'/'code/scenes/tide_gate/inventory/staff.py'
    h=read(src/'model-10'/'night.json')['source']['inventory/staff.py']
    assert digest(location)==h
    tree=ast.parse(location.read_text(encoding='utf-8'))
    return next(ast.literal_eval(n.value) for n in tree.body if isinstance(n,ast.Assign)
                and isinstance(n.targets[0],ast.Name) and n.targets[0].id=='DIGITS')


def distance(pattern,j,x,z):
    text=str(j*15)
    step=.00395
    value=np.full_like(x,1.)
    for i,c in enumerate(text):
        mid=-.009+(i-(len(text)-1)*.5)*9.4*step
        p=[(mid+(dx-3)*step,(dy-5)*step+.072) for dx,dy in pattern[c]]
        links=list(zip(p,p[1:]))
        if c=='1':
            links.append(((mid-.009,.072-5*step),(mid+.009,.072-5*step)))
        for (u,v),(s,t) in links:
            du=s-u
            dv=t-v
            k=np.clip(((x-u)*du+(z-v)*dv)/(du*du+dv*dv),-.06,1.06)
            value=np.minimum(value,np.hypot(x-u-k*du,z-v-k*dv))
    return value


def coverage(src,sub=8):
    pattern=digits(src)
    # Centre-line radius of a path on the enamel. Angular X is authored
    # at .048 m. Apply the 1.5 px Blackman-Harris quadrature used elsewhere.
    radius=.04855
    v,u=np.mgrid[400:492,978:1002]
    frame=(v-BORDER[1],u-BORDER[0])
    count=np.zeros((5,*u.shape))
    letters=np.zeros_like(count)
    e=EYE-FOOT
    for dx in filter_nodes(sub):
        for dy in filter_nodes(sub):
            d=pixel_ray(u+.5+dx,v+.5+dy)
            a=dot(d[...,:2],d[...,:2])
            b=dot(d[...,:2],e[:2])
            c=dot(e[:2],e[:2])-radius**2
            q=b*b-a*c
            t=(-b-np.sqrt(np.maximum(q,0.)))/a
            p=e+d*t[...,None]
            x=.048*np.arctan2(dot(p,RIGHT),dot(p,FRONT))
            for j in range(5):
                z=p[...,2]-.15*j
                # Ignore gold rails, white side ticks and collar highlights.
                valid=(q>=0.)&(x>-.042)&(x<.025)&(z>.021)&(z<.126)
                count[j]+=valid
                letters[j]+=valid&(distance(pattern,j,x,z)<.00245)
    return frame,count/sub**2,letters/sub**2


def check(src,mood,dark=None,lit=None,sub=8,variant=None):
    A,a=load(src,dark or mood+'-dark')
    B,b=load(variant or src,lit or mood+'-lit')
    same(A,B,variant is not None)
    frame,inside,ink=coverage(src,sub)
    p=a['Position'][frame]
    radial=np.linalg.norm(p[...,:2]-FOOT[:2],axis=2)
    result=[]
    for j in range(5):
        h=p[...,2]-.15*j
        valid=(inside[j]>.80)&(radial>.042)&(radial<.055)&(h>.013)&(h<.137)
        text=valid&(ink[j]>.20)
        plain=valid&(ink[j]<.01)
        assert np.min([plain.sum(),text.sum()])>=3,(j,text.sum(),plain.sum())
        row=dict(labelCM=15*j,sleevePixels=int(plain.sum()),inkPixels=int(text.sum()),
              whiteSleeve=bool(j%2),coverage=ink[j][text].mean())
        for key,data in (('dark',a),('lit',b)):
            Y=luminance(data['display'][frame])
            substrate=Y[plain].mean()
            number=Y[text].mean()
            contrast=(substrate-number)*(1 if j%2 else -1)
            row[key]=dict(enamel=substrate,mark=number,contrast=contrast)
        result.append(row)
    data=dict(sub=sub,rows=result)
    for k in ('dark','lit'):
        sleeve=np.array([r[k]['enamel'] for r in result])
        label=np.array([r[k]['contrast'] for r in result])
        signed=np.diff(sleeve)*[1,-1,1,-1]
        data[k]=dict(enamelSteps=signed,meanEnamelStep=signed.mean(),minimumEnamelStep=signed.min(),
                     meanMarkContrast=label.mean(),minimumMarkContrast=label.min())
    return data


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=SCRATCH,type=Path)
    parser.add_argument('--mood',choices=['night','dawn'],default='night')
    a=parser.parse_args()
    evidence=check(a.root,a.mood)
    for row in evidence['rows']:
        print(row['labelCM'],row['sleevePixels'],row['inkPixels'],round(row['coverage'],3),
              [(round(row[k]['enamel'],2),round(row[k]['contrast'],2)) for k in ('dark','lit')])
    print(evidence['dark'],evidence['lit'])
    dump(a.root/(a.mood+'-marks.json'),evidence)
