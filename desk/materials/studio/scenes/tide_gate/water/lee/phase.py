"""Short-wave phase sensitivity at fixed mesh, seed, camera and sunlight."""
from math import hypot,sqrt
import argparse
from pathlib import Path
from importlib import import_module
import bpy
import numpy as np
import run as host
import directional as lee

CLIP = [600,420,1024,576]


def choose(bank):
    short=np.array(bank[5:])
    assert short.shape==(21,4)
    k=2.*np.pi/short[:,1]
    weight=(k*short[:,0])**2
    times=np.arange(12)*.137
    corr=np.cos(times[:,None]*np.sqrt(9.81*k))@(weight/weight.sum())
    selected=int(np.argmin(np.abs(corr)))
    assert selected==11
    return dict(times=times.tolist(),correlation=corr.tolist(),step=selected,seconds=float(times[selected]))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=host.ROOT,type=Path)
    parser.add_argument('--cases',nargs='+',choices=['quiet','directional','pocket'],
                        default=['quiet','pocket'])
    args=parser.parse_args()
    dest=args.root/'second'
    dest.mkdir(exist_ok=True,parents=True)
    s,r,expose=host.assemble('day',True,crop=CLIP)
    main=host.read(args.root/'day-quiet.json')
    assert main['source']==r['source']
    original=host.graph_key(s)
    assert original==main['originalGraph']
    held=host.held(s,expose)
    assert held['boundary']==main['held']['boundary']
    graph,bump,_=host.bound.inspect(s)
    params=choose(r['parts']['focusing']['harmonics'])
    saved=[]
    changes=[]
    for height,kx,ky in lee.bank(bump):
        mul=height.node
        sine=mul.inputs[0].links[0].from_node
        add=sine.inputs[0].links[0].from_node
        phase=add.inputs[1]
        assert not phase.is_linked
        base=phase.default_value
        saved.append((phase,base))
        phase.default_value=base+params['seconds']*sqrt(9.81*hypot(kx,ky))
        changes.append((base,phase.default_value))
    bpy.context.view_layer.update()
    shifted=host.graph_key(s)
    assert original['sha']!=shifted['sha'] and host.held(s,expose)==held
    print('Short waves only',params['seconds'],'seconds. Correlation',params['correlation'][-1],flush=True)
    for case in args.cases:
        tag='day-'+case
        operation=None if case=='quiet' else import_module(case)
        info=dict(state='unchanged',lights=0,nodes=0,objects=0)
        if operation:
            info=operation.build(s)
        bpy.context.view_layer.update()
        assert host.held(s,expose)==held
        state=host.graph_key(s)
        ref=host.read(args.root/(tag+'.json'))
        assert ref['graph']['count']==state['count'] and ref['graph']['links']==state['links']
        inputs=set(ref['inputs'])|{'directional.py','phase.py'}
        record=dict(r,case=case,graph=state,held=held,originalGraph=original,shifted=shifted,
           change=info,shortClock=params,phases=changes,inputs={k:host.digest(host.HERE/k) for k in sorted(inputs)})
        host.render(s,record,expose,dest,tag)
        if operation:
            operation.restore(s)
            bpy.context.view_layer.update()
        assert host.graph_key(s)==shifted and host.held(s,expose)==held
    for port,value in saved:
        port.default_value=value
    bpy.context.view_layer.update()
    assert host.graph_key(s)==original and host.held(s,expose)==held
    host.dump(dest/'restore.json',dict(restored=host.graph_key(s),held=held,shortClock=params,cases=args.cases))
    print('Original graph and mesh verified',flush=True)


if __name__=='__main__':
    main()
