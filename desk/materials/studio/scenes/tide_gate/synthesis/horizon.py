"""Direct solar attenuation in the farther marine layer and the gate mist.

Run by file via cycles_device. See AGENT-GUIDE.md. Reuses the locked sunbed
control and checks the local gate result against the numerical shader audit.
No rendering or image export. A newly named JSON file is optional.
"""
from argparse import ArgumentParser
import json
from pathlib import Path
import sys
import numpy as np
import mist


HERE = Path(__file__).resolve().parent
GATE = 'T1 · Gate beam patch'
SEA = 'T0 · Air beyond the gate'
TINT = np.array([.78,.903,1.])


def gate_depth(rays):
    """Polynomial integration through the gate ellipsoid in air/wind.py."""
    centre = np.array([17.82,55.25,3.20])
    radii = np.array([1.75,3.50,3.05])
    q = (rays[:,:3]-centre)/radii
    d = rays[:,3:6]/radii
    speed2 = (d*d).sum(axis=1)
    t = -(d*q).sum(axis=1)/speed2
    assert (t>0).all()
    closest = q+d*t[:,None]
    beta = 1-(closest*closest).sum(axis=1)
    sel = beta>0
    out = np.zeros(len(rays))
    if not sel.any():
        return out,0,float(beta.max())
    a,b = beta[sel],speed2[sel]
    width = np.sqrt(a/b)
    assert (t[sel]>width).all()
    tilt = np.array([.3,-1.,3.])
    height,slope = closest[sel]@tilt-.85,d[sel]@tilt
    assert np.min(np.abs(slope))>1.e-6
    # The 15% skirt occupies the full chord. The remaining 85% is
    # nonzero only between the two clipped height roots. The integrand
    # there is degree six, exactly integrated by four Gaussian nodes.
    scale = (16/15)*width*a*a
    ends = np.stack([(-1.45-height)/slope,(1.45-height)/slope])
    lo = np.maximum(ends.min(axis=0),-width)
    hi = np.minimum(ends.max(axis=0),width)
    half = .5*np.maximum(0.,hi-lo)
    extra = np.zeros_like(half)
    for x,w in zip(*np.polynomial.legendre.leggauss(4)):
        s = .5*(lo+hi)+x*half
        extra += w*half*(a-b*s*s)**2*(1-((height+s*slope)/1.45)**2)
    assert (extra>=-1.e-12).all() and (extra<=scale+1.e-12).all()
    out[sel] = .015*(.15*scale+.85*extra)
    return out,int(sel.sum()),float(beta.max())


def primitive(z):
    # The smoothstep in port.py falls from one at 13 m to zero at 42 m.
    u = np.clip((z-13)/29,0,1)
    return np.minimum(z,13.)+29.*(u-u**3+.5*u**4)


def outer_depth(rays, scene):
    p,d = rays[:,:3],rays[:,3:6]
    assert (d>0).all()
    a,b = mist.clip(scene.objects[SEA],rays)
    assert np.min(b-a)>0.
    z0,z1 = p[:,2]+d[:,2]*a,p[:,2]+d[:,2]*b
    # The box is uniform across x and y. Confirm all entering rays
    # actually cross the near y face, not the top or a lateral wall.
    assert np.max(np.abs(p[:,1]+d[:,1]*a-104.5))<1e-4
    depth = .0022*(primitive(z1)-primitive(z0))/d[:,2]
    assert np.min(depth)>0. and np.max(depth)<.5
    # Independent quadrature over a sparse set of full chords.
    idx = np.arange(0,len(rays),500)
    t = (np.arange(512)+.5)/512
    h = z0[idx,None]+(z1-z0)[idx,None]*t
    u = np.clip((42-h)/29,0,1)
    approx = .0022*(b-a)[idx]*np.mean(u*u*(3-2*u),axis=1)
    err = float(np.max(np.abs(depth[idx]-approx)))
    assert err<1e-6
    return depth,err


def project(p, trans, rec, lab, j):
    w,h = lab.P.grid()
    maps = np.zeros((3,h,w))
    for k,ext in enumerate(rec['coefficients']):
        value = p[:,8]*np.exp(-p[:,9]*ext)*trans[:,k]
        lab.P.splat(maps[k],p[:,6],p[:,7],value,lab.P.PITCH)
        maps[k] = lab.P.smooth(maps[k]/rec['sub']**2)
    return mist.summarize(maps,rec,lab,j)


def inspect(rec, row, original, source, lab):
    scene,solid,banks,device = mist.scene_for(rec,lab,source)
    from scenes.tide_gate.air import wind
    gate, = [b for b in wind.WIND if b.name=='Gate beam patch']
    assert [gate.centre,gate.radii,gate.scale,gate.grain]==[(17.82,55.25,3.20),(1.75,3.5,3.05),.015,0.]
    paths = mist.arrivals(rec,lab,solid)
    baseline = mist.control(paths,rec,lab,original)
    measured = next((v for v in mist.read(HERE/'mist.json') if v['tag']==row['file']),None)
    group = dict(local=[],outer=[],both=[])
    audit = []
    for j,p in enumerate(paths):
        for obj in banks:
            a,b = mist.clip(obj,p)
            if obj.name!=GATE:
                assert not np.any(a<b), 'Additional T1 candidate '+obj.name
        tau,n,beta = gate_depth(p)
        fog,err = outer_depth(p,scene)
        local = np.exp(-tau)[:,None]*np.ones((1,3))
        outer = np.exp(-fog[:,None]*TINT)
        for k,trans in [('local',local),('outer',outer),('both',local*outer)]:
            group[k].append(project(p,trans,rec,lab,j))
        check = None
        if measured:
            ref = measured['variants'][-1]
            assert ref['arrivals'][j]['n']==len(p)
            check = float(np.max(np.abs(np.array(ref['levels'][j])-group['local'][j])))
            assert check<1.e-7,check
        audit.append(dict(n=len(p),hits=n,beta=beta,maxGate=float(tau.max()),
                          marineRange=[float(fog.min()),float(fog.max())],
                          quadrature=err,gateDifference=check))
    for name in ('local','outer','both'):
        assert np.all(np.array(group[name])<=np.array(baseline)+1e-10)
    ratios = {name:[b/a for a,b in zip(values[2],values[3])] for name,values in group.items()}
    codes = {k:rec['source'][k] for k in ('air/wind.py','air/wall.py','port.py','paint.py')}
    return dict(tag=row['file'],meta=row['meta'],raw=row['raw'],checked=12,device=device,
                code=codes,source=mist.digest(Path(__file__)),trace=mist.digest(Path(mist.__file__)),
                reference=rec['verticalIrradianceY'],margins=mist.BORDERS,baseline=baseline,
                normalized=group,ratios=ratios,checks=audit)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('joint', type=Path)
    parser.add_argument('tag')
    parser.add_argument('--host',type=Path)
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    joint = args.joint.resolve()
    source = (args.host or joint/'sundial-3'/'code').resolve()
    rec,row,original = mist.metadata(joint, source, args.tag)
    sys.path.insert(0,str(source))
    from scenes.tide_gate.bench import sunbed as lab
    result = inspect(rec,row,original,source,lab)
    payload = json.dumps(result,indent=2,allow_nan=False)
    if args.output:
        with args.output.open('x',encoding='utf-8',newline='\n') as out:
            out.write(payload+'\n')
        print(args.tag, 'with both', result['ratios']['both'])
    else:
        print(payload)


if __name__ == '__main__':
    main()
