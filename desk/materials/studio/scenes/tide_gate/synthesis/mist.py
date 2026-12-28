"""Paired first-pass sunlight at the stair, with and without fitted sea smoke.

Run as a file via cycles_device from studio. See AGENT-GUIDE.md. This loads
the exact sunbed-2 source freeze and the owner's CPU density evaluator.
No Cycles image is rendered. The original arrays are opened read-only.
"""
from argparse import ArgumentParser, Namespace
from hashlib import sha256
import json
from math import cos, radians, sin
from pathlib import Path
import sys

import numpy as np


HERE = Path(__file__).resolve().parent
REACH = HERE.parent/'air'/'reach'
BORDERS = (0, .026, .052, .078, .104)


def digest(file):
    return sha256(file.read_bytes()).hexdigest()


def read(file):
    return json.loads(file.read_text(encoding='utf-8'))


def metadata(joint, source, tag):
    search = read(HERE/'bearings.json')['results'] + read(HERE/'bearing-repeat.json')['results']
    row, = [v for v in search if v['file'] == tag]
    base = joint/'sunbed-2'/tag
    assert digest(base.with_suffix('.json')) == row['meta']
    rec = read(base.with_suffix('.json'))
    assert digest(base.with_suffix('.npy')) == row['raw'] == rec['map']
    for group, files in [('', rec['source']), ('bench', rec['evidence'])]:
        for name, value in files.items():
            assert digest(source/'scenes'/'tide_gate'/group/name) == value, name
    assert rec['fit']['air'] == 'wall' and rec['fit']['sky'] == 'ledge'
    assert rec['bands'] == ['unobstructed','crests','sky','stone','red','green','blue']
    return rec, row, np.load(base.with_suffix('.npy'), allow_pickle=False, mmap_mode='r')


def scene_for(rec, lab, source):
    key = rec['natural']
    args = Namespace(view='inlet', width=1024, seed=1827, samples=1, bounces=5,
                     lamps=['all'], groups=True, without=[], control=[], fit=list(rec['fit'].values()),
                     fittings=rec['fittings'], craft=rec['craft'],
                     dawn_key=(key['azimuth'],key['elevation']))
    scene, host = lab.expose.assemble(args, 'dawn')
    # The source receipt lists the experiment module under evidence because
    # it was launched as __main__. This replay imports it under its own name.
    expected = {**rec['source'], **{'bench/'+k:v for k,v in rec['evidence'].items()}}
    assert host['source'] == expected, set(host['source'])^set(expected)
    assert host['version'] == rec['version']
    assert Path(lab.__file__).resolve().is_relative_to(source)
    assert host['fit'] == rec['fit'] and json.loads(json.dumps(host['natural'])) == key, (host['natural'],key)
    assert host['parts']['water']['ior'] == rec['medium']['ior']
    solid = lab.solids.Solid(scene, host, rec['envelope']['box'])
    assert sorted(solid.hidden) == sorted(rec['omitted'])
    assert solid.kept == rec['triangles']
    banks = [scene.objects[n] for n in solid.hidden if n.startswith('T1 · ')]
    assert len(banks) == 11
    return scene, solid, banks, host['device']


def arrivals(rec, lab, solid):
    """Retain the launch and solar direction of each direct arrival.

    Follow bench/sunbed.py::integrate's scan order and random draws, through
    both visibility tests. The three resulting channel maps must match the
    original float32 files before any result is reported.
    """
    P = lab.P
    key, medium, box = rec['natural'], rec['medium'], rec['envelope']['box']
    rng = np.random.default_rng(rec['seed'])
    step = rec['pitch']/rec['sub']
    x0,x1,y0,y1 = box
    nx,ny = round((x1-x0)/step), round((y1-y0)/step)
    assert nx*ny == rec['counts']['launched']
    x_axis = np.arange(nx)[None,:]
    scale = sin(radians(key['elevation']))*(1+cos(radians(.5*key['angle'])))*.5
    output = [[] for _ in lab.T.STAIRS]
    waves,offset = rec['harmonics'],rec['offset']
    total = 0
    for start in range(0,ny,96):
        y_axis = np.arange(start,min(start+96,ny))[:,None]
        shape = (y_axis.size,nx)
        x = x0+(x_axis+rng.random(shape))*step
        y = y0+(y_axis+rng.random(shape))*step
        z,hx,hy = lab.crest.surface(x,y,waves)
        a,b,c = lab.sunlight(key,shape,rng)
        (dx,dy),weight = P.refract((a,b,c),(hx,hy),medium['ior'])
        weight *= c/scale
        dz = 1/np.sqrt(1+dx*dx+dy*dy)
        take = np.zeros_like(x,dtype=bool)
        for j,(_,depth) in enumerate(lab.T.STAIRS):
            d = z+depth-offset
            take |= lab.toe(x-d*dx,y-d*dy,j)
        take &= weight>0
        total += int(take.sum())
        if not np.any(take):
            continue
        x,y,z,hx,hy,a,b,c,dx,dy,dz,weight = [
            p[take] for p in (x,y,z,hx,hy,a,b,c,dx,dy,dz,weight)]
        sky,_ = lab.crest.clear(x,y,(z,hx,hy),(a,b,c),waves)
        down = (-dx*dz,-dy*dz,-dz)
        wet,_ = lab.crest.clear(x,y,(z,hx,hy),(down[0],down[1],dz),waves,True)
        live = sky & wet
        if not np.any(live):
            continue
        live[live],_ = solid.trace((x[live],y[live],z[live]),(a[live],b[live],c[live]),
                                   np.full(int(live.sum()),700.))
        for j,(_,depth) in enumerate(lab.T.STAIRS):
            d = z+depth-offset
            fx,fy = x-d*dx, y-d*dy
            hit = lab.toe(fx,fy,j)&live
            if not np.any(hit):
                continue
            path = d/dz
            hit[hit],_ = solid.trace((x[hit],y[hit],z[hit]),[u[hit] for u in down],path[hit])
            if np.any(hit):
                output[j].append(np.column_stack([u[hit] for u in (x,y,z,a,b,c,fx,fy,weight,path)]))
    assert total == rec['counts']['onFlight']
    return [np.concatenate(parts) for parts in output]


def project(points, rec, lab, transmittance):
    """Keep the original seeds, Fresnel terms, splat, filter and water extinction."""
    P = lab.P
    w,h = P.grid()
    assert P.PITCH == rec['pitch']
    grids = np.zeros((3,h,w))
    for k,extinction in enumerate(rec['coefficients']):
        energy = points[:,8]*np.exp(-extinction*points[:,9])*transmittance
        P.splat(grids[k],points[:,6],points[:,7],energy,P.PITCH)
        grids[k] = P.smooth(grids[k]/(rec['sub']**2))
    return grids


def summarize(grids, rec, lab, j):
    P = lab.P
    w,h = P.grid()
    x = P.X0 + (np.arange(w)[None,:]+.5)*P.PITCH
    y = P.Y0 + (np.arange(h)[:,None]+.5)*P.PITCH
    response = np.array(rec['natural']['colour'])*(.2126,.7152,.0722)
    Y = sum(response[i]*grids[i] for i in range(3))/response.sum()
    return [float(Y[lab.toe(x,y,j,b)].mean()) for b in BORDERS]


def control(paths, rec, lab, original):
    rows = []
    for j,p in enumerate(paths):
        grid = project(p,rec,lab,1.)
        assert np.array_equal(grid.astype('f'),original[j,4:]), 'Unmatched deposited light on step '+str(j+1)
        row = summarize(grid,rec,lab,j)
        assert abs(row[2]-rec['levels'][j]['ratioY']) < 1e-10
        rows.append(row)
    return rows


def clip(obj, ray):
    # All tested directions point into the positive octant.
    assert (ray[:,3:6]>0.).all()
    matrix = np.asarray(obj.matrix_world)
    vertices = np.array([v.co[:] for v in obj.data.vertices])
    world = vertices@matrix[:3,:3].T + matrix[:3,3]
    lo,hi = world.min(axis=0),world.max(axis=0)
    assert len(world)==8 and np.all((world==lo)|(world==hi))
    near = np.maximum(0.,((lo-ray[:,:3])/ray[:,3:6]).max(axis=1))
    far = ((hi-ray[:,:3])/ray[:,3:6]).min(axis=1)
    return near,far


def integrate_medium(scene, obj, ray, spacing, sampler):
    near,far = clip(obj,ray)
    duration = far-near
    chosen = np.flatnonzero(duration>0.)
    tau = np.zeros(len(ray))
    n = np.ceil(duration[chosen]/spacing).astype(np.int64)
    offsets = np.cumsum(n)
    # Split only between chords. All accumulators are double precision.
    start = 0
    while start < len(chosen):
        stop = int(np.searchsorted(offsets,offsets[start]+600000,side='right'))
        rows = chosen[start:stop]
        counts = n[start:stop]
        idx = np.repeat(rows,counts)
        first = np.cumsum(counts)-counts
        step = duration[rows]/counts
        t = near[idx]+(np.arange(len(idx))-np.repeat(first,counts)+.5)*np.repeat(step,counts)
        points = ray[idx,:3]+ray[idx,3:6]*t[:,None]
        sigma = sampler(scene,obj.active_material,points)
        tau[rows] = np.add.reduceat(sigma,first,dtype=np.float64)*step
        start = stop
    return tau,len(chosen),int(n.sum())


def fit(scene, banks, paths, rec, lab, spacing):
    import pathcheck
    rays = np.concatenate(paths)
    parts = np.cumsum([len(p) for p in paths])[:-1]
    total = np.zeros(len(rays))
    active = {}
    for bank in banks:
        tau,n,k = integrate_medium(scene,bank,rays,spacing,pathcheck.values)
        total += tau
        if n:
            active[bank.name] = dict(box=n,positive=int((tau>1e-10).sum()),samples=k,
                                      maxTau=float(tau.max()))
            print(spacing,bank.name,active[bank.name],flush=True)
    trans,levels = [],[]
    for j,(p,depth) in enumerate(zip(paths,np.split(total,parts))):
        T = np.exp(-depth)
        trans.append(dict(n=len(p),min=float(T.min()),mean=float(T.mean()),
                          below99=int((T<.99).sum()),below90=int((T<.90).sum())))
        grids = project(p,rec,lab,T)
        levels.append(summarize(grids,rec,lab,j))
    return dict(spacing=spacing,banks=active,arrivals=trans,levels=levels,
                ratio=[b/a for a,b in zip(levels[2],levels[3])])


def summary(rec,row,device,baseline,variants):
    return dict(tag=row['file'],meta=row['meta'],raw=row['raw'],wall=rec['source']['air/wall.py'],
                densityReader=digest(REACH/'pathcheck.py'),device=device,verifiedRGB=12,
                referenceY=rec['verticalIrradianceY'],azimuth=row['azimuth'],elevation=row['elevation'],margins=BORDERS,baseline=baseline,
                ratio=[b/a for a,b in zip(baseline[2],baseline[3])],variants=variants)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('joint', type=Path)
    parser.add_argument('tag')
    parser.add_argument('--host',type=Path)
    parser.add_argument('--output', type=Path, help='Write a new result file, never replace one.')
    parser.add_argument('--fine', action='store_true', help='Add a 5 mm convergence check.')
    args = parser.parse_args()
    joint = args.joint.resolve()
    source = (args.host or joint/'sundial-3'/'code').resolve()
    rec,row,original = metadata(joint, source, args.tag)
    sys.path[:0] = [str(source), str(REACH)]
    from scenes.tide_gate.bench import sunbed as lab
    scene,solid,banks,device = scene_for(rec, lab, source)
    print('Set',args.tag,'geometry checked',device['backend'],flush=True)
    paths = arrivals(rec,lab,solid)
    print('Arrivals', [len(p) for p in paths],flush=True)
    baseline = control(paths,rec,lab,original)
    print('Unattenuated maps match', [r[2] for r in baseline],flush=True)
    spacings = [.02,.01] + ([.005] if args.fine else [])
    variants = [fit(scene,banks,paths,rec,lab,d) for d in spacings]
    data = summary(rec,row,device,baseline,variants)
    data['source'] = digest(Path(__file__))
    payload = json.dumps(data,indent=2,allow_nan=False)
    if args.output:
        with args.output.open('x',encoding='utf-8',newline='\n') as out:
            out.write(payload+'\n')
        print('Fourth / third',data['ratio'][2], 'with mist', [v['ratio'][2] for v in variants])
    else:
        print(payload)


if __name__ == '__main__':
    main()
