"""Integrate the redistributed component alone, without objects or the sun."""
from argparse import ArgumentParser
import math
import json
from pathlib import Path
import numpy as np
from .. import cloudlight as sky


def proof(amount,n):
    total=np.zeros((4,3))
    maximum=np.zeros(3)
    # Spherical Fibonacci integration of the actual angular functions.
    bands=list(sky.spectrum((1,1,1),amount))
    for j in range(0,n,65536):
        samples=np.arange(j,min(n,j+65536),dtype=np.float64)
        theta=samples*(math.pi*(3-math.sqrt(5)))
        z=2*((samples+.5)/n)-1.
        radius=np.sqrt(1-z*z)
        x,y=np.sin(theta)*radius,np.cos(theta)*radius
        values=np.zeros((len(z),3))
        for (u,v,w),width,tint in bands:
            dist2=(x-u)**2+(y-v)**2+(z-w)**2
            values+=np.exp((-1.583/(width*width))*dist2)[:,None]*np.asarray(tint)
        maximum=np.maximum(maximum,values.max(axis=0))
        total[0]+=values.sum(axis=0)
        for k,r in enumerate((z,-y,x),1):
            total[k]+=(np.maximum(0,r)[:,None]*values).sum(axis=0)
    total*=4*math.pi/n
    aim=sky.area(sky.WEST[2])
    error=float(abs(total[0]-aim).max())
    assert error<1.e-6
    return dict(amount=amount,n=n,unitRadiance=aim,peak=maximum.tolist(),error=error,
                radiant=total[0].tolist(),deck=total[1].tolist(),front=total[2].tolist(),
                east=total[3].tolist())


def highlight(x,y):
    # First reflection from the smooth radius. The physical cut, rails and
    # terrain can block these paths. Use it only to aim the sky experiment.
    centre=np.array([-.98,3.15,.385])
    def unit(v):
        return v/np.linalg.norm(v)
    t=.012
    u=(x-512)*1.125/1024
    v=(288-y)*1.125/1024
    eye=unit(np.array([u,(1-v*t)/math.hypot(1,t),(v+t)/math.hypot(1,t)]))
    b=centre@eye
    n=unit(eye*(b-math.sqrt(b*b-centre@centre+.398**2))-centre)
    r=eye-2*(eye@n)*n
    return [x,y,math.degrees(math.atan2(r[0],r[1])),math.degrees(math.asin(r[2]))]


def run(dest):
    if dest.exists():
        raise FileExistsError(dest)
    book=[]
    for n in (262144,1048576):
        group=[]
        for amount in (0.,.45,1.):
            study=proof(amount,n)
            group.append(study)
        for s in group:
            data={k:[a/b for a,b in zip(s[k],group[0][k])] for k in ('deck','front','east')}
            s['ratios']=data
            if n==1048576:
                print(s['amount'],'maximum error',s['error'],{k:np.round(v,3).tolist() for k,v in data.items()})
        book.append(group)
    peak=max(abs(v-u) for k in ('deck','front','east') for i in range(3)
             for u,v in zip(book[0][i][k],book[1][i][k]))
    assert peak<1.e-5
    p=[highlight(x,y) for x,y in ((312,138),(315,151),(128,130),(298,133))]
    dest.parent.mkdir(parents=True,exist_ok=True)
    dest.write_text(json.dumps(dict(bands=sky.BANDS,records=book,repeated=peak,aim=p),indent=2)+'\n',encoding='utf8')
    print('Repeat',peak)


if __name__=='__main__':
    args=ArgumentParser(description=__doc__)
    args.add_argument('dest',type=Path)
    run(args.parse_args().dest)
