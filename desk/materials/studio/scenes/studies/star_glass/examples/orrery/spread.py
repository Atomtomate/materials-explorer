"""Sample across the reflected edge of the large panel in the 18× diagnostic.

With no options this prints the fixed sampling coordinates. With
--raw it measures a fixed native pair. --saved repeats it on the portable
WebPs. All modes only read existing files and require no Blender process.
"""
from argparse import ArgumentParser

import numpy as np

from . import archive, diagnostics, measure

# Vertical profiles through one clear stretch of the lower-right reflected
# lobe. These integer columns and first ideal panel hits were recorded before
# reading either image. No hot ray interrupts the 51 samples per column.
COLUMNS=np.arange(615,636)
FIRST=np.array([499,499,499,500,500,500,501,501,501,502,502,502,502,503,503,503,504,504,504,505,505])
OFFSET=np.arange(-25,26)


def check():
    with np.load(measure.SCRATCH/'vault-fan.npz') as v:
        assert v['mesh']==archive.read_saved()['frames']['almanac-0615-off-pair']['mesh']
        grid=np.zeros((936,1080),np.uint8)
        grid[v['y'],v['x']]=np.where(v['hot'],3,np.where(v['vault'],2,1))
        ys=np.array([np.flatnonzero(grid[:,x]==2)[0] for x in COLUMNS])
        assert np.array_equal(ys,FIRST),ys.tolist()
        area=grid[ys[None,:]+OFFSET[:,None],COLUMNS]
        assert (area[OFFSET<0]==1).all() and (area[OFFSET>=0]==2).all()
        print('Geometry verified against',area.size,'uninterrupted samples')
        # A single ray can aim through two differently sized area lights.
        # Test that overlap before interpreting a change in display brightness.
        for region in ('vault','sky','body'):
            print('All clear panel paths also in',region,int(np.sum(v['vault']&v[region])))
        assert not np.any(v['vault']&~v['sky'])
        from . import witness
        for name,(u,w,_) in witness.locations().items():
            z=(abs(v['x']-u)<=2)&(abs(v['y']-w)<=2)
            assert z.sum()==25
            print(name,{k:int(v[k][z].sum()) for k in ('vault','sky','body','hot')})
        # Entire first uninterrupted interval. A lower branch can reach the
        # same source through a different part of a fold. Count it separately.
        runs=np.array([np.flatnonzero(grid[y:,x]!=2)[0] for x,y in zip(COLUMNS,FIRST)])
        print('Ideal panel region without the core in these columns',
              int(np.min(runs)),float(np.median(runs)),int(np.max(runs)),'pixels')


def regions():
    """Assess other optical paths in the same gate, without using the image.

    The profiles and witnesses were fixed before opening the 18x frames.
    This additional check came later, after seeing the broad daylight slope.
    Panels describe possible directions through the smooth patch. No ranking
    by power and no exclusion of another intersecting area light is implied.
    """
    from . import facets, lightpath as lp, reflection, returns, speculum as op
    y=FIRST[None,:]+OFFSET[:,None]
    x=np.broadcast_to(COLUMNS,y.shape)
    a,v,_=returns.beam(0,facets.VIEW,x.ravel(),y.ravel())
    p,d=returns.toward(a,v,op.BALL,1./op.INDEX)
    p,d=p@lp.AXES.T,d@lp.AXES.T
    f,k=lp.foil(p,d)
    hit,k2,tir=lp.through(f,k,op.BALL,op.INDEX)
    assert not tir.any()
    paths={}
    clear=lp.outer(hit,k2,reflection.get_panels('06:15'),paths)
    for name,q,r in [('towards metal',p,d),('leaving metal',f,k)]:
        mantle=lp.near_source(q,r,0.)
        source=lp.near_source(q,r,op.CORE)
        assert np.min(source)>lp.HOT
        print(name,'minimum distance to centre of mantle and hot core in mm',
              *np.round([mantle.min(),source.min()],3))
        paths[name]=mantle<lp.OUTER
    assert not paths['towards metal'].any()
    assert np.array_equal(paths['Vault'].reshape(y.shape),np.broadcast_to(OFFSET[:,None]>=0,y.shape))
    print('Total paths',clear.size,'eligible at clear shoulder',clear.sum())
    print('Strips, count and possible directions including overlaps')
    for a,b in [(-25,-16),(-15,-11),(-10,-6),(-5,-1),(0,4),(5,9),(10,15),(16,25)]:
        band=(OFFSET>=a)&(OFFSET<=b)
        count=lambda r:int(np.sum(r.reshape(y.shape)[band]))
        print(a,b,'total',int(band.sum())*len(COLUMNS),{name:count(mask) for name,mask in paths.items()})
    print('Total', {name:int(mask.sum()) for name,mask in paths.items()})


def lobe(lit):
    """Describe the visible transition alone. A threshold can move with the chosen bands."""
    profile=np.median(lit,axis=1)
    print('Slope in image coordinates',round(float(np.polyfit(COLUMNS,FIRST,1)[0]),4))
    # First two bands use the same reference levels as the paired test.
    # A shorter interval is useful for detecting a misleading plateau.
    for i,j,k,l in ((0,10,41,51),(14,20,30,36)):
        a,b=np.median(profile[i:j]),np.median(profile[k:l])
        pos=[crossing(a+t*(b-a),profile) for t in (.2,.5,.8)]
        print('Rows relative to predicted boundary',OFFSET[i],OFFSET[j-1],OFFSET[k],OFFSET[l-1])
        print('Luma levels',round(float(a),2),round(float(b),2),'20/50/80 positions',pos)
        if all(v is not None for v in pos):
            print('Visible width, px',round(pos[2]-pos[0],2))


def series(raw):
    def load(name):
        if raw:
            im,q=measure.registered(archive.path_for(name,'0615-off','fan'))
        else:
            q=diagnostics.read()[name+'-0615-off-fan']
            im=measure.image_data(archive.HERE/q['file'])
        assert im.size==(1080,936)
        px=np.asarray(im,dtype=float)[FIRST[None,:]+OFFSET[:,None],COLUMNS]
        return px@measure.LUMA,q
    lit,full=load('almanac')
    dark,test=load('no-vault')
    diagnostics.same(test,full,('angle','frame','factor','rect','view','samples','matrix','defaults','interior'))
    assert test['referenceSHA256']==full['rgbSHA256']
    assert test['control']==dict(panel='Vault',energy=0.,prior=40532000.)
    return lit,dark


def crossing(level,signal):
    ind=np.flatnonzero((signal[:-1]<=level)&(signal[1:]>level))
    if not len(ind):
        return None
    k=ind[np.argmin(np.abs(OFFSET[ind]+1))]
    # Put distance zero at the boundary between the last outside pixel
    # and the first inside one. The two pixel centres are at ±0.5.
    return round(float(OFFSET[k]+.5+(level-signal[k])/(signal[k+1]-signal[k])),2)


def analyse(lit,dark):
    # Display values. Subtraction is only a comparison at this tone curve.
    contrast=np.median(lit-dark,axis=1)
    for k in range(0,len(OFFSET),5):
        zone=slice(k,min(k+5,len(OFFSET)))
        print(OFFSET[k],'to',OFFSET[zone][-1],'median lit, dim, paired difference',
              [round(float(np.median(profile[zone])),2) for profile in (lit,dark,lit-dark)])
    a=np.median(contrast[:10])
    b=np.median(contrast[-10:])
    for name,p in [('outside',OFFSET<-15),('inside',OFFSET>15)]:
        print(name,'paired difference at 5, 50 and 95 percent',
              np.round(np.percentile((lit-dark)[p],[5,50,95]),2).tolist())
    print('Outer and inner levels',round(float(a),2),round(float(b),2))
    crosses=[crossing(a+t*(b-a),contrast) for t in (.2,.5,.8)]
    print('20, 50 and 80% of change relative to ideal boundary',crosses)
    if all(v is not None for v in crosses):
        print('20 to 80% width in pixels',round(crosses[2]-crosses[0],2))


if __name__=='__main__':
    args=ArgumentParser(description=__doc__)
    args.add_argument('--regions',action='store_true',help='Test other possible source and mantle paths on these strips')
    args.add_argument('--check',action='store_true',help='Use local scratch panel masks from panel --trace')
    source=args.add_mutually_exclusive_group()
    source.add_argument('--saved',action='store_true')
    source.add_argument('--raw',action='store_true')
    cfg=args.parse_args()
    print('Columns',int(COLUMNS[0]),'to',int(COLUMNS[-1]),'first predicted panel ray',FIRST.tolist())
    if cfg.check:
        check()
    if cfg.regions:
        regions()
    if cfg.saved or cfg.raw:
        active,other=series(cfg.raw)
        lobe(active)
        analyse(active,other)
