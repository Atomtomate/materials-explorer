"""Small native-gate test with the same eye, seed, power and frozen work lamp."""
from pathlib import Path
import runpy
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import vessel_host as runner

old=runner.host.look
small='--small' in sys.argv
if small:
    sys.argv.remove('--small')


def native(scene,view):
    sample=old(scene,view)
    W,H,w,h=(1024,576,144,160) if small else (1600,900,192,224)
    x0,y0=sample['origin']
    pw,ph=sample['size']
    s=W/sample['gate'][0]
    l=round((x0+pw/2)*s)-w//2
    b=round((y0+ph/2)*s)-h//2
    def point(p):
        return [(p[0]+x0)*s-l,b+h-(y0+ph-p[1])*s]
    r=scene.render
    r.resolution_x,r.resolution_y=W,H
    r.border_min_x,r.border_max_x=(l+.01)/W,(l+w+.01)/W
    r.border_min_y,r.border_max_y=(b+.01)/H,(b+h+.01)/H
    roi={}
    for key,v in sample['roi'].items():
        if key in ('Oil','Aqua'):
            row={prop:point(v[prop]) for prop in ('centre','near','axis')}
            row['halfWidth']=v['halfWidth']*s
            roi[key]=row
        elif key=='exterior':
            roi[key]=point(v)
        else:
            roi[key]=[point(p) for p in v]
    sample.update(gate=[W,H],origin=[l,b],size=[w,h],roi=roi)
    return sample


if __name__=='__main__':
    assert '--close' not in sys.argv
    if small:
        # Match the 1024-pixel harbour inspection count within the same
        # frozen T6 host. The 1600 test uses the study's original 24.
        original=runner.host.make
        def capture(args,shot,kind,device):
            args.samples=36
            return original(args,shot,kind,device)
        runner.host.make=capture
    runner.host.SOURCE['native_host.py']=runner.host.digest(__file__)
    runner.host.look=native
    runpy.run_path(str(HERE/'formed_host.py'),run_name='__main__')
