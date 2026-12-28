"""Read the uncompressed 32-bit scene-linear EXRs written by the frozen compositor."""
from hashlib import sha256
from pathlib import Path
import struct
import numpy as np
from PIL import Image
from paths import SCRATCH,read,dump,strip_mask,vec,dot,unit


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def exr(file):
    """Single scanline data window, FLOAT channels, either single- or multi-part."""
    b=file.read_bytes()
    magic,flags=struct.unpack_from('<II',b)
    assert magic==20000630 and flags&255==2
    multi=flags&4096
    pos=8
    def word():
        nonlocal pos
        end=b.index(b'\0',pos)
        value=b[pos:end].decode('utf8')
        pos=end+1
        return value
    layers=[]
    while True:
        channels=[]
        zero=False
        while True:
            name=word()
            if not name:break
            dtype=word()
            size=struct.unpack_from('<I',b,pos)[0]
            pos+=4
            end=pos+size
            if name=='channels':
                while pos<end:
                    key=word()
                    if not key:break
                    kind,_,xs,ys=struct.unpack_from('<4i',b,pos)
                    assert (kind,xs,ys)==(2,1,1)
                    pos+=16
                    channels.append(key)
            elif name=='dataWindow':
                x0,y0,x1,y1=struct.unpack_from('<4i',b,pos)
                assert x0==0 and y0==0
                height,width=y1+1,x1+1
            elif name=='compression':
                zero=(b[pos]==0)
            pos=end
        assert zero and channels
        layers.append(channels)
        if not multi or b[pos]==0:break
    if multi:pos+=1
    planes={k:np.empty((height,width),np.float32) for layer in layers for k in layer}
    indices=np.frombuffer(b,dtype='<u8',offset=pos,count=height*len(layers))
    seen=set()
    for ptr in indices:
        ptr=int(ptr)
        part=0
        if multi:
            part=struct.unpack_from('<I',b,ptr)[0]
            ptr+=4
        y,n=struct.unpack_from('<2I',b,ptr)
        assert y<height and n==width*4*len(layers[part]) and (part,y) not in seen
        seen.add((part,y))
        for i,k in enumerate(layers[part]):
            planes[k][y]=np.frombuffer(b,dtype='<f4',count=width,offset=ptr+8+width*4*i)
    rgb=vec(*(planes['Linear.'+k] for k in 'RGB'))
    assert np.isfinite(rgb).all()
    return rgb


def luminance(rgb):
    return rgb@np.array([.2126,.7152,.0722])


def contrast(a,b):
    return (a-b)/np.maximum(a+b,1.e-10)


def masked(data,border,dy=0):
    u,v=strip_mask()
    x,y=u-border[0],v+dy-border[1]
    assert x.min()>=0 and x.max()<data.shape[1] and y.min()>=0 and y.max()<data.shape[0]
    return data[y,x]


def separation(data,border,dy=0):
    """Ten groups of 18 columns with all three paired tread separators."""
    a=masked(data,border,dy).reshape(4,3,10,18,3).mean((-1,-2))
    t,m,f=a[:,0],a[:,1],a[:,2]
    sep=np.minimum(contrast(t[1:],f[1:]),contrast(t[1:],f[:-1]))
    weakest=sep.min(0)
    longest=run=0
    for v in weakest:
        run=run+1 if v>.05 else 0
        longest=max(longest,run)
    return dict(face=contrast(t.mean(1),f.mean(1)),mosaic=contrast(t.mean(1),m.mean(1)),
                pairs=(sep>.05).sum(1),positive=(weakest>0).sum(),above05=(weakest>.05).sum(),
                median=np.median(weakest),longest=longest,worst=weakest)


def sliding(data,border,dy=0):
    """All 163 starts of a width-18 strip. Overlap is intentional."""
    from numpy.lib.stride_tricks import sliding_window_view
    a=masked(data,border,dy).mean(-1)
    a=sliding_window_view(a,18,axis=-1).mean(-1)
    tread=a[1:,0]
    tests=np.stack([contrast(tread,a[:-1,2]),contrast(tread,a[1:,2])],axis=1).reshape(6,-1)
    worst=tests.min(0)
    def longest(mask):
        run=peak=0
        for value in mask:
            run=run+1 if value else 0
            peak=max(run,peak)
        return peak
    passed=worst>.05
    return dict(count=worst.size,above04=np.sum(worst>.04),above05=passed.sum(),
        above06=np.sum(worst>.06),median=np.median(worst),longestPass=longest(passed),
        longestFail=longest(~passed),failureCounts=np.bincount(tests.argmin(0)[~passed],minlength=6),
        weakestAnchored=tests.argmin(0)[::18]+1)


def plate(src,tag):
    r=read(src/(tag+'.json'))
    for f,sha in r['files'].items():
        assert digest(src/f)==sha,f
    rgb=exr(src/(tag+'.exr'))
    disp=np.array(Image.open(src/(tag+'.png')).convert('RGB')).astype(float)
    assert rgb.shape==disp.shape and list(rgb.shape[1::-1])==r['size']
    def fetch(k):
        return exr(src/(tag+'-'+k+'.exr'))
    data=dict(raw=rgb,display=disp,normal=fetch('Normal'),position=fetch('Position'))
    for k,out in (('Glossy','gloss'),('Transmission','trans')):
        c,d,i=fetch(k+'Color'),fetch(k+'Direct'),fetch(k+'Indirect')
        data[out]=c*(d+i)
        if out=='gloss':
            data['direct']=c*d
            data['indirect']=c*i
    return r,data


def summary(src,tag='open'):
    r,data=plate(src,tag)
    Y={k:luminance(v) for k,v in data.items() if k not in ('normal','position')}
    border=r['clip']
    values={k:masked(v,border).mean((-1,-2)) for k,v in Y.items()}
    for key in ('raw','display'):
        q=separation(Y[key],border)
        print(key,'above .05',q['above05'],q['pairs'],'median',round(q['median'],4),
              'face',q['face'].round(4),'mosaic',q['mosaic'].round(4))
    print('Gloss fraction', (values['gloss']/values['raw']).round(4))
    print('Other', (values['raw']-values['gloss']-values['trans']).round(6))
    for k in ('normal','position'):
        a=masked(data[k],border)
        print(k,'mean',a.mean((0,1,2,3)),'range',a.min((0,1,2,3)),a.max((0,1,2,3)))
    if tag=='open':
        x,y,X,V=border
        ref=exr(src/'model-9'/'day.exr')[y:V,x:X]
        diff=np.abs(data['raw']-ref)
        print('Absolute linear RGB difference',diff.mean(),diff.max(),'strips',masked(diff,border).mean())


if __name__=="__main__":
    import sys
    for tag in sys.argv[1:] or ['open']:
        summary(SCRATCH,tag)
