"""What fraction of the finite sun can be seen through the eastern arch?"""
from argparse import ArgumentParser,Namespace
from pathlib import Path
from collections import Counter
import json
from itertools import product
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from .. import expose,port,transit
from ..joinery import Hull
from ..dust import module as locker
from .paths import visible_shells, trace, channel, axis
from .solar import disc,envelopes


def gate(shape):
    h=Hull(None,{},'Limb')
    if shape:
        transit.rings(h,*shape)
    else:
        port.rings(h)
    return BVHTree.FromPolygons(h.pts,h.faces)


def beams(s,bank,directions):
    core=[entry for entry in bank if entry[0].startswith(locker.PREFIX)]
    points=[Vector(locker.world(p)) for p,_,_ in locker.layout()]
    lint=[(p,d) for p in points for d in directions if trace(core,p,d,4.)[0] is None]
    eye=s.camera.location.copy()
    below=Vector((eye.x,eye.y,-eye.z))
    direct=[(eye,d) for d in directions]
    glint=[(below-d*(below.z/d.z),d) for d in directions]
    return dict(eye=direct,glint=glint,lint=lint)


def test(states,shape):
    bvh=gate(shape)
    result=dict(shape=shape)
    for k,rayset in states.items():
        clear=sum(bvh.ray_cast(p,d,100)[0] is None for p,d in rayset)
        result[k]=clear
    return result


def whole(s,bank,states):
    clouds=[tuple(o.location)+tuple(o.scale) for o in s.objects if o.type=='MESH'
            and not o.hide_render and o.data.name.startswith('sky • Boundary')]
    outer=[row for row in bank if not row[0].startswith(locker.PREFIX)]
    field=[row for row in outer if row[0]!='Water · Open tide']
    result={}
    for k,rayset in states.items():
        hits=Counter()
        clear=[]
        for p,d in rayset:
            # Exclude only the water surface for the ideal reflection at Z=0.
            what,_=trace(field if k=='glint' else outer,p,d)
            if what:
                hits[what]+=1
            else:
                clear.append((tuple(p),tuple(d)))
        info=dict(total=len(rayset),clear=len(clear),blocked=hits,clouds=envelopes(clear,clouds))
        result[k]=info
        print(k,info['clear'],'/',info['total'],'direct, blockers',dict(hits),flush=True)
    # Inspect the spots from the offset exit plane until the first surface.
    spots={}
    for key in ('Near','Far','Beam'):
        source=s.objects['T0 · '+key+' · Directional throw']
        launch=source.matrix_world.translation
        direction=(source.matrix_world.to_3x3()@Vector((0.,0.,-1.))).normalized()
        hit,distance=trace(bank,launch,direction,245.)
        spots[key]=dict(hit=hit,metres=round(distance,4))
    return dict(sun=result,spots=spots)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--samples',type=int,default=197)
    parser.add_argument('--sweep',action='store_true')
    expose.fitting.arguments(parser)
    ns=parser.parse_args()
    args=Namespace(view='inlet',width=1600,seed=1827,samples=1,bounces=4,lamps=['all'],groups=True,
                   without=[],control=[],fit=ns.fit,fittings=ns.fittings,craft=ns.craft)
    s,record=expose.assemble(args,'dawn')
    bank=list(visible_shells(s,bpy.context.evaluated_depsgraph_get()))
    obj=record['natural']
    centre=axis(obj['azimuth'],obj['elevation'])
    directions=list(disc(centre,obj['angle'],ns.samples))
    states=beams(s,bank,directions)
    baseline=test(states,None)
    shape=(transit.EAST_RISE,transit.EAST_END,transit.EAST_RADIUS)
    latest=test(states,shape)
    print('Limb only',baseline,latest,flush=True)
    report=whole(s,bank,states)
    report.update(source=record['source'],natural=obj,craft=args.craft,fit=args.fit,
                  targets=channel(s,bank),baselineArm=baseline,trialArm=latest)
    print(report['spots'],flush=True)
    if ns.sweep:
        combos=product((9.3,9.69,10.1,10.5,10.9,11.38),(54,62,70),(7.98,8.19,8.39))
        # A coarser spiral suffices to find promising openings.
        screen=beams(s,bank,list(disc(centre,obj['angle'],37)))
        rows=[test(screen,shape) for shape in combos]
        rows.sort(key=lambda t:(t['eye']+t['glint'],t['lint']),reverse=True)
        report.update(sweep=rows,opportunities={k:len(v) for k,v in screen.items()})
        print('Screen',report['opportunities'],rows[:5],flush=True)
    ns.dest.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf8')


if __name__=='__main__':
    main()
