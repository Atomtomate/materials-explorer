"""First-surface reflection of the frozen sky cutoff at the right daylight eye."""
import argparse
import json
from pathlib import Path
import numpy as np
from PIL import Image
if __package__:
    from . import pocket as pk
else:
    import pocket as pk

SKY=-.006   # hatch-3/code/scenes/tide_gate/vault.py, sky()
# Local axis, external radius, upper seat and number of columns either side.
TESTS={'Oil':(247.,-290.,32.,1491.,5),'Aqua':(161.,-287.,21.,1459.,3)}
LOW,UP=.5*np.arctan(.13/1.70),.5*np.arctan(.24/2.)


def predict(info,label):
    cast,_=pk.camera(info)
    u,v,r,hi,count=TESTS[label]
    axis=np.array([u,v,0.])
    # Choose image pixel centres. Neither spacing nor span uses the observed edge.
    col=int(info['roi'][label]['centre'][0])+6*np.arange(-count,count+1)
    def reflected(row,straight=False):
        eye,d=cast(col+.5,row)
        at,n,_=pk.cross(eye,d,r,-1,axis)
        if straight:
            return d[:,2]
        t=(at[:,2]-1285.8)/(hi-4-1285.8)
        # Half-angle normals at either end of the smoothed strip. Interpolate
        # and renormalise. The ideal cylinder neglects the 80-sided faceting.
        n*=((1-t)*np.cos(LOW)+t*np.cos(UP))[:,None]
        n[:,2]=(1-t)*np.sin(LOW)+t*np.sin(UP)
        n=pk.unit(n)
        return d[:,2]-2*pk.dot(d,n)[:,0]*n[:,2]
    low,high=col*0.+210,col*0.+440
    assert (reflected(low)>SKY).all() and (reflected(high)<SKY).all()
    for _ in range(32):
        row=(low+high)*.5
        upper=reflected(row)>SKY
        low[upper]=row[upper]
        high[~upper]=row[~upper]
    assert np.abs(reflected(row)-SKY).max()<1.e-8
    return col,row,reflected(row,True)


def sample(src,col,row):
    rgb=np.asarray(Image.open(src).convert('RGB')).astype(float)
    jumps=np.linalg.norm(np.diff(rgb,axis=0),axis=-1)
    # A row transition between y-.5 and y+.5 is at y. Preserve the strongest
    # edge in a fixed +/-5 pixel neighbourhood, even near a pointer or a void.
    trial=np.rint(row).astype(int)[:,None]+np.arange(-5,6)
    patch=jumps[trial-1,col[:,None]]
    edge=trial[np.arange(len(col)),np.argmax(patch,axis=1)]
    peak=patch.max(axis=1)
    i=np.rint(row).astype(int)
    # Blue-side drop across the predicted location, before and after the
    # isolated support-ring change. No second search in the corrected view.
    drop=rgb[i-3,col,2]-rgb[i+2,col,2]
    return dict(observedRows=edge.tolist(),medianAbsError_px=np.median(abs(edge-row)),
                medianPeakRGB=np.median(peak),blueDrop=drop.tolist(),medianBlueDrop=np.median(drop))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('scratch',type=Path)
    parser.add_argument('--save',type=Path)
    args=parser.parse_args()
    base=args.scratch/'campaign1'/'day-right-polished'
    control=args.scratch/'barrel1'/'day-right-barrel'
    info=json.loads(base.with_suffix('.json').read_text(encoding="utf-8"))
    assert info['host']=='hatch-3/code' and info['view']=='right' and info['mood']=='day'
    result=dict(threshold=SKY,tilt_deg=np.degrees([LOW,UP]).tolist())
    for label in TESTS:
        col,row,z=predict(info,label)
        item=result[label]=dict(columns=(col+.5).tolist(),prediction=row.tolist(),
            repairedDirectionZ=z.tolist(),initial=sample(base.with_suffix('.png'),col,row))
        if control.with_suffix('.json').exists():
            other=json.loads(control.with_suffix('.json').read_text(encoding="utf-8"))
            assert all(other[k]==info[k] for k in ('hostSources','view','mood','seed','gate','origin','eye','sky'))
            corrected=sample(control.with_suffix('.png'),col,row)
            item['repaired']=dict(blueDrop=corrected['blueDrop'],medianBlueDrop=corrected['medianBlueDrop'])
    text=json.dumps(result,indent=2,allow_nan=False,default=float)
    print(text)
    if args.save:
        assert all('repaired' in result[k] for k in TESTS)
        (args.save/'horizon.json').write_text(text+'\n',encoding="utf-8")


if __name__=='__main__':
    main()
