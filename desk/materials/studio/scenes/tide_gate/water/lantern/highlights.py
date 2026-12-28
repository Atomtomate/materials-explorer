"""Audit 16-bit RGB clipping and broad changes, separately from display-code means."""
import argparse
from pathlib import Path
import struct
import zlib
import numpy as np
from survey import HERE,SCRATCH,luminance,dump
from meter import load,views,same,BORDER


def rgb16(file):
    """Decode the host's noninterlaced RGB16 PNG, checking every chunk."""
    b=file.read_bytes()
    assert b[:8]==b'\x89PNG\r\n\x1a\n'
    pos=8
    stream=[]
    while pos<len(b):
        n=struct.unpack_from('>I',b,pos)[0]
        tag=b[pos+4:pos+8]
        block=b[pos+8:pos+8+n]
        crc=struct.unpack_from('>I',b,pos+8+n)[0]
        assert zlib.crc32(tag+block)==crc
        if tag==b'IHDR':
            w,h,depth,kind,compression,filt,interlace=struct.unpack('>IIBBBBB',block)
            assert (depth,kind,compression,filt,interlace)==(16,2,0,0,0)
        elif tag==b'IDAT':
            stream.append(block)
        pos+=12+n
        if tag==b'IEND':
            break
    body=zlib.decompress(b''.join(stream))
    stride=6*w
    assert len(body)==(stride+1)*h
    rows=[]
    prev=bytearray(stride)
    for y in range(h):
        line=body[(stride+1)*y:(stride+1)*(y+1)]
        code=line[0]
        row=bytearray(line[1:])
        assert code<=4
        if code==1:
            for i in range(6,stride):
                row[i]=(row[i]+row[i-6])&255
        elif code==2:
            for i in range(stride):
                row[i]=(row[i]+prev[i])&255
        elif code==3:
            for i in range(stride):
                a=row[i-6] if i>=6 else 0
                row[i]=(row[i]+((a+prev[i])>>1))&255
        elif code==4:
            for i in range(stride):
                a=row[i-6] if i>=6 else 0
                b=prev[i]
                c=prev[i-6] if i>=6 else 0
                da,db,dc=abs(b-c),abs(a-c),abs(a+b-2*c)
                p=a if da<=db and da<=dc else (b if db<=dc else c)
                row[i]=(row[i]+p)&255
        rows.append(row)
        prev=row
    return np.frombuffer(b''.join(rows),dtype='>u2').reshape(h,w,3)


def window(values,w,h):
    area=np.pad(values,((1,0),(1,0))).cumsum(0).cumsum(1)
    return (area[h:,w:]+area[:-h,:-w]-area[:-h,w:]-area[h:,:-w])/(w*h)


def peak(A,B,mask,w,h):
    eligible=window(mask.astype(float),w,h)>.95
    if not eligible.any():
        return None
    da,db=window(A,w,h),window(B,w,h)
    y,x=np.unravel_index(np.argmax(np.where(eligible,db-da,-1.e8)),eligible.shape)
    return dict(x=x+BORDER[0],y=y+BORDER[1],width=w,height=h,A=da[y,x],B=db[y,x],
                delta=db[y,x]-da[y,x],brightestBefore=da[eligible].max(),brightestAfter=db[eligible].max())


def compare(src,mood,dark=None,lit=None,variant=None):
    old=dark or mood+'-dark'
    new=lit or mood+'-lit'
    rec,a=load(src,old)
    r,b=load(variant or src,new)
    same(rec,r,variant is not None)
    masks=views(rec,a)
    high=rgb16((variant or src)/(new+'.png'))
    low=rgb16(src/(old+'.png'))
    assert np.array_equal(high>>8,b['display']) and np.array_equal(low>>8,a['display'])
    A,B=luminance(low/257.),luminance(high/257.)
    y,x=np.mgrid[400:576,504:1024]
    # The source neighbourhood, solar strip and near-buoy track are fixed
    # beforehand. Report off-track water independently of these columns.
    # The unpowered dawn control has full-scale hits at X=853..909,
    # including the first five rows omitted by the old sky-track mask.
    # Keep that older mask and count all rows in a separate safety margin.
    envelope=(x>=840)&(x<920)
    masks.update(bareOpalBox=(x>=562)&(x<570)&(y>=477)&(y<485),
                 sunEnvelope=envelope,beyondEnvelope=~envelope,
                 flightBeyondEnvelope=masks['flight']&~envelope,
                 clearWater=(masks['water']|masks['flight'])&~masks['skyTrack']&~masks['buoyTrack'],
                 outsideSun=~masks['skyTrack'])
    detail={}
    for name in ('all','staff','skyTrack','outsideSun','sunEnvelope','beyondEnvelope',
                  'flightBeyondEnvelope','buoyTrack','flight','offGlint',
                  'apertureVicinity','bareOpalBox','clearWater','water','litEnd','deck'):
        m=masks[name]
        def counts(t,u):
            return dict(before=t[m].sum(),after=u[m].sum(),new=(u[m]&~t[m]).sum(),
                        lost=(t[m]&~u[m]).sum())
        def band(z):
            return [z[m].mean(),*np.percentile(z[m],[95,99,99.9,100])]
        def limits(frame):
            use=m&(frame==65535).any(-1)
            if not np.any(use):
                return None
            return [x[use].min(),y[use].min(),x[use].max(),y[use].max()]
        row=dict(n=m.sum(),maxChannel=[low[m].max(),high[m].max()],bounds=[limits(low),limits(high)],
           ceiling=counts((low==65535).any(-1),(high==65535).any(-1)),
           allChannels=counts((low==65535).all(-1),(high==65535).all(-1)),
           over240=counts(A>240,B>240),over200=counts(A>200,B>200),before=band(A),after=band(B),
           delta=band(B-A),peaks=[peak(A,B,m,w,h) for w,h in ((4,4),(12,8),(32,12))])
        detail[name]=row
    print(mood,'exact channel ceiling',detail['all']['ceiling'],'outside',detail['outsideSun']['ceiling'])
    for k in ('bareOpalBox','apertureVicinity','offGlint','water','staff','buoyTrack','skyTrack'):
        print(k,'mean',round(detail[k]['before'][0],2),round(detail[k]['after'][0],2),
            'peak',round(detail[k]['after'][-1],1),'max 4x4 delta',round(detail[k]['peaks'][0]['delta'],2))
    return dict(tags=[old,new],source='Native 16-bit channel codes, luma scaled to 255.',
             stats=['mean','p95','p99','p999','maximum'],regions=detail)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=SCRATCH)
    parser.add_argument('--mood',choices=['night','dawn'],default='night')
    parser.add_argument('--dark')
    parser.add_argument('--lit')
    a=parser.parse_args()
    name=a.lit or a.mood+'-lit'
    dump(a.root/(name+'-highlights.json'),compare(a.root,a.mood,a.dark,name))
