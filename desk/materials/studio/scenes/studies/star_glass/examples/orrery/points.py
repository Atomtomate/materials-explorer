"""Read the profiles of the little stars at 6x, before and after the tips rose.

The front projected centre and radius come from the physical layout and the
two spherical surfaces. We compare an inner disc with a ring ending a fifth
of a radius short of the outline. Values are measured on the display image.
This is a fixed-view shading check, not a reconstruction of radiance.
"""
import argparse
from pathlib import Path
import numpy as np
from . import measure, rays

# x, y, original radius, elevation and outside radius of tip, all in mm.
# The fiducial at (-32,33) is unchanged and left out of the statistic.
STATIONS=(
    (-64,23,.70,15,.86),(-52,46,1.14,29,1.19),(-21,62,.98,34,1.14),
    (-1,46,.69,24,.81),(17,58,.85,17,.98),
    (-16,-19,.70,11,.81),(6,-9,1.14,18,1.18),(20,-20,.58,21,.78),
    (42,-11,.98,25,1.01),(49,4,.69,28,.84),(62,-1,.85,22,.95),(56,-15,.58,14,.77)
)


def profile(data,q,station):
    x,y,r,h,tip=station
    elevated=q['interior'] in ('flute','spark','eclipse','chart','almanac')
    if q['interior'] in ('eclipse','chart'):
        from .folds import RADII
        tip=RADII[STATIONS.index(station)]
    origin=rays.lifted(x,y,h) if elevated else rays.port(x,y)
    radius=tip if elevated else r-.036
    def where(p):
        loc,check=rays.sight(p)
        return rays.project(loc,0,q['rect'],q['factor']),check['polarDeg']
    centre,angle=where(origin)
    # Approximate the image of the small source by the derivative on two
    # axes perpendicular to the viewing direction. The dish and fibre tips
    # are not identical shapes. We stay away from their outside edge.
    basis=[]
    for axis in (rays.X,rays.Y):
        a,b=where(origin+axis*radius)[0],where(origin-axis*radius)[0]
        basis.append(.5*(a-b))
    basis=np.array(basis)
    cx,cy=centre.astype(int)
    # The 1.6-radius control band must fit around even the larger tips.
    span=max(14,int(np.ceil(1.6*np.linalg.norm(basis,ord=2)))+1)
    assert span<=cx<data.shape[1]-span and span<=cy<data.shape[0]-span
    j,i=np.mgrid[cy-span:cy+span+1,cx-span:cx+span+1]
    delta=np.stack((i+.5-centre[0],j+.5-centre[1]),axis=-1)
    d=np.linalg.norm(delta@np.linalg.inv(basis),axis=-1)
    values=data[j,i]@measure.LUMA
    core=values[d<=.31]
    lip=values[(d>.58)&(d<.79)]
    field=values[(d>1.3)&(d<1.6)]
    assert min(len(core),len(lip),len(field))>=3
    return dict(xy=centre.round(2).tolist(),angle=round(angle,2),
                radius=round(float(np.linalg.norm(basis,axis=1).mean()),2),
                centre=round(float(np.median(core)),2),edge=round(float(np.median(lip)),2),
                field=round(float(np.median(field)),2),
                difference=round(float(np.median(core)-np.median(lip)),2))


def sample(im,q):
    assert q['angle']==0 and q['view']=='pair' and q['interior']!='held'
    values=np.asarray(im)
    from . import almanac
    layout=almanac.stations() if q['interior']=='almanac' else STATIONS
    rows=[profile(values,q,entry) for entry in layout]
    keep=[row for row in rows if row['angle']<40 and row['centre']-row['field']>35]
    assert keep
    stats={key:np.percentile([row[key] for row in keep],(10,50,90)).round(2).tolist()
           for key in ('centre','edge','field','difference')}
    return dict(ports=len(keep),excluded=[r['xy'] for r in rows if r not in keep],**stats,details=rows)


def divisions(im,q):
    """Compare the centre to two side sectors on each large transit marker."""
    assert q['angle']==0 and q['view']=='pair' and q['interior']!='held'
    y=np.asarray(im,dtype=float)@measure.LUMA
    def project(p):
        return rays.project(rays.sight(p)[0],0,q['rect'],q['factor'])
    sample=[]
    for j in (5,10,15,20,25):
        t=.015+.97*j/26.
        target=rays.route(t)
        x0,y0=project(target)
        axis=project(rays.route(t+.002))-project(rays.route(t-.002))
        axis=axis/np.linalg.norm(axis)
        radius=1.085*q['factor']*1664./1672.*1750./np.linalg.norm(target-rays.EYE)
        h,k=np.mgrid[int(y0)-12:int(y0)+13,int(x0)-12:int(x0)+13]
        a,b=k+.5-x0,h+.5-y0
        along=np.abs(a*axis[0]+b*axis[1])
        d=np.hypot(a,b)/radius
        core=y[h,k][d<.26]
        edges=y[h,k][(d>.62)&(d<.82)&(along<radius*.39)]
        assert min(len(core),len(edges))>12
        sample.append([np.median(core),np.median(edges),np.median(core)-np.median(edges)])
    return np.round(sample,2).tolist()


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths',nargs='+',type=Path)
    parser.add_argument('--detail',action='store_true')
    args=parser.parse_args()
    control=None
    for path in args.paths:
        data,info=measure.registered(path)
        if control:
            measure.compare(control,info)
        control=info
        report=sample(data,info)
        rows=report.pop('details')
        print(path.name,report)
        print('Five large divisions, centre / edge / difference',divisions(data,info))
        if args.detail:
            for row in rows:
                print(row)
