"""Meridian sections through the measured star and the fifteenth division.

A section contains polylines, never a camera image. Read-only by default.
With --preview only a scratch copy is written. --drawings replaces this
example's section-data.js. With --linked it targets link-data.js instead.
Neither option writes to the photographic archive.
"""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import numpy as np
from . import rays

HERE=Path(__file__).resolve().parent
RAW=HERE.parents[4]/'.work/study-star_glass/orrery'
OUT=HERE/'section-data.js'
PREFIX='window.orrerySections = '
LINKED='window.orreryLink = '
TOL=.00012
OFFSET=.00017


def reduce_path(v):
    """Keep vertices within 0.12 micrometres of each retained chord."""
    intervals=[(0,len(v)-1)]
    keep={0,len(v)-1}
    while intervals:
        lo,hi=intervals.pop()
        if hi-lo<2:
            continue
        a,b=v[lo],v[hi]
        u=b-a
        q=v[lo+1:hi]-a
        f=np.clip((q@u)/max(u@u,1.e-20),0,1)
        gap=np.linalg.norm(q-f[:,None]*u,axis=1)
        i=int(gap.argmax())
        if gap[i]>TOL:
            keep.add(lo+1+i)
            intervals.extend(((lo,lo+1+i),(lo+1+i,hi)))
    return v[sorted(keep)][:-1].round(5).tolist()


def contours(p,origin,frame):
    """Follow crossing edges by vertex IDs in the evaluated triangle list."""
    local=(p.xyz-origin)@frame
    local[:,2]-=OFFSET
    lane=local[:,2]
    faces=p.faces
    side=lane[faces]>0
    cut=faces[side.any(1)&(~side).any(1)]
    edges={}
    points={}
    for tri in cut:
        cross=[]
        for i,j in zip(tri,(tri[1],tri[2],tri[0])):
            if (lane[i]>0)==(lane[j]>0):
                continue
            key=min(i,j),max(i,j)
            cross.append(key)
            if key not in points:
                q=lane[i]/(lane[i]-lane[j])
                points[key]=(local[i,:2]+q*(local[j,:2]-local[i,:2]))
        a,b=cross
        edges.setdefault(a,[]).append(b)
        edges.setdefault(b,[]).append(a)
    assert edges and all(len(chain)==2 for chain in edges.values()),p.key
    result=[]
    left=set(edges)
    while left:
        start=min(left)
        k=start
        path=[]
        last=None
        while k in left:
            path.append(points[k])
            left.remove(k)
            a,b=edges[k]
            last,k=k,b if a==last else a
        assert k==start,p.key
        path.append(points[k])
        contour=reduce_path(np.asarray(path))
        assert len(contour)>=3,p.key
        result.append(contour)
    return result


def plane(parts,origin,u,v,groups):
    u=rays.unit(u)
    v=rays.unit(v-u*(v@u))
    frame=np.stack([u,v,np.cross(u,v)],axis=1)
    output=[]
    h=sha256()
    for role,ids in groups:
        for name in ids.split():
            piece=parts['stars.'+name]
            loops=contours(piece,origin,frame)
            output.append(dict(role=role,key=piece.key,loops=loops))
            h.update(piece.key.encode())
            h.update(piece.xyz.astype('<f8').tobytes())
            h.update(piece.faces.astype('<i4').tobytes())
    return dict(pieces=output,origin=origin.round(6).tolist(),basis=frame.round(8).tolist(),
                mesh=h.hexdigest())


def draw(linked=False):
    import bpy
    from scenes.trial import workshop
    from scenes.studies.star_glass import check
    from . import study
    from .check import externals,bead_clearance
    bpy.ops.wm.read_factory_settings(use_empty=True)
    version='almanac' if linked else 'eclipse'
    with workshop.section('02 · Star glass'):
        root=study.build(workshop.materials(),{'interior':version})
    bpy.context.view_layer.update()
    pieces=check.snapshot(bpy.data.collections['02 · Star glass'])
    def right(deg):
        a=np.radians(deg-180.)
        return rays.X*np.cos(a)+rays.Y*np.sin(a)
    roles=[('socket','mirror0 neck0 shoulder0 coupling0'),('stem','stem0'),
           ('seat','reticle0.1 reticle0.3'),('bead','binary0'),
           ('reflector','foil0'),('halo','mantle0'),('core','source0'),
           ('shade','eclipse')]
    main=plane(pieces,rays.A,right(166.),rays.Z,roles)
    pad=plane(pieces,rays.A,right(112.),rays.Z,
              [('socket','mirror0'),('bead','binary0'),('seat','reticle0.1'),
               ('foot','shadeFoot0'),('shade','eclipse')])
    t=.015+.97*15/26
    axis=np.asarray(study.sight(t+.002)-study.sight(t-.002))
    bead=plane(pieces,np.asarray(study.sight(t)),axis,rays.Z,
               [('guide','ephemeris'),('collar','division15.-1 division15.1'),
                ('sleeve','minute15')])
    inner={k[6:]:v for k,v in pieces.items() if v.part=='stars'}
    sections=dict(body=main,foot=pad,bead=bead)
    if linked:
        from . import almanac
        def centre(i):
            x,y,h,r=almanac.POSITIONS[i]
            return rays.lifted(x,y,h),rays.unit(rays.lifted(x,y,h)-rays.lifted(x,y,0.))
        a,na=centre(0)
        b,nb=centre(1)
        n=rays.unit(na+nb)
        d=b-a
        u=rays.unit(d-n*(d@n))
        links=[('fibre','fibre0 fibre1'),('cup','guide0 guide1'),
               ('tie','link0.1'),('tip','tip0 tip1'),
               ('tipglow','cloud0 cloud1'),('tipcore','node0 node1')]
        span=plane(pieces,(a+b)*.5,u,n,links)
        span['stations']=[np.round([(q-a*.5-b*.5)@u,(q-a*.5-b*.5)@n],5).tolist() for q in (a,b)]
        sections['span']=span
        for key in ('body','foot'):
            for part in sections[key]['pieces']:
                if part['role']=='seat':
                    part['role']='cold'
    return dict(offsetMm=OFFSET,chordMm=TOL,settings={k:root[k] for k in study.DEFAULTS},
                clearance=round(bead_clearance(inner,15),6),external=externals(pieces),
                version=bpy.app.version_string,sections=sections)


def verify(data,linked=False):
    label='almanac' if linked else 'eclipse'
    assert data['settings']==dict(scale='ink',cut='table',readingDeg=34.6,interior=label)
    assert abs(data['clearance']-.04793)<.00001
    assert data['offsetMm']==OFFSET and data['chordMm']==TOL
    assert set(data['sections'])==({'body','foot','bead','span'} if linked else {'body','foot','bead'})
    for key,entry in data['sections'].items():
        frame=np.asarray(entry['basis'])
        np.testing.assert_allclose(frame@frame.T,np.eye(3),atol=2.e-8)
        listed=set()
        loops=0
        points=0
        for p in entry['pieces']:
            assert p['key'].startswith('stars.') and p['key'] not in listed
            listed.add(p['key'])
            for path in p['loops']:
                loop=np.array(path)
                assert loop.shape[1]==2 and len(loop)>2 and np.isfinite(loop).all()
                x,y=loop.T
                assert abs(x@np.roll(y,1)-y@np.roll(x,1))>.00001
                loops+=1
                points+=len(loop)
                radial=np.linalg.norm(loop,axis=1)
                if p['role']=='bead':
                    assert abs(radial.max()-5.95)<.0005
                if p['role']=='shade':
                    assert radial.min()>6.2
                if p['role']=='sleeve':
                    assert abs(abs(x).max()-.88)<.0001 and abs(abs(y).min()-.365)<.0006
        if key=='span':
            assert len(listed)==11
            assert np.allclose(np.sum(entry['stations'],axis=0),0.)
            print('Centres',entry['stations'])
            for p in entry['pieces']:
                print(p['key'],len(p['loops']),np.round(np.vstack(p['loops']).min(0),4),
                      np.round(np.vstack(p['loops']).max(0),4))
        print(key,len(listed),'parts',loops,'closed sections',points,'points')


def read(file,prefix=PREFIX):
    s=file.read_text(encoding='utf-8').strip()
    assert s.startswith(prefix) and s.endswith(';')
    return json.loads(s[len(prefix):-1])


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument('--preview',action='store_true')
    mode.add_argument('--drawings',action='store_true')
    parser.add_argument('--linked',action='store_true',help='Use the linked almanac including its two-cup section')
    args=parser.parse_args()
    file=RAW/'sections-preview.js' if args.preview else OUT
    prefix=PREFIX
    if args.linked:
        prefix=LINKED
        file=RAW/'links-preview.js' if args.preview else HERE/'link-data.js'
    if args.preview or args.drawings:
        data=draw(args.linked)
        verify(data,args.linked)
        file.parent.mkdir(exist_ok=True,parents=True)
        file.write_text(prefix+json.dumps(data,separators=(',',':'),allow_nan=False)+';\n',encoding='utf-8')
        assert read(file,prefix)==data
    else:
        verify(read(file,prefix),args.linked)
