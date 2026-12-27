"""Verify the assembled instrument and the continuous sweep against the original press."""
import argparse
import bpy
import numpy as np
from scenes.studies.star_glass import study as transit,check
from scenes.trial import workshop as w
from . import study


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--reading',type=float)
    parser.add_argument('--scale',choices=['ink','brass'])
    parser.add_argument('--cut',choices=['table','prism'])
    args=parser.parse_args()
    settings={k:v for k,v in (('readingDeg',args.reading),('scale',args.scale),('cut',args.cut))
              if v is not None}
    values=transit.resolve(settings)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m=w.materials()
    check.controls(m)
    press=check.baseline(m)
    before=check.material_state(m)
    with w.section('02 · Star glass'):
        root=study.build(m,settings) if settings else study.build(m)
    group=bpy.data.collections['02 · Star glass']
    assert set(group.objects)=={root,*root.children_recursive}
    assert before==check.material_state(m)
    assert {k:root[k] for k in study.DEFAULTS}==values
    bpy.context.view_layer.update()
    pieces=check.snapshot(group)
    layered=values['scale']=='ink'
    assert len(pieces)==573+int(layered)
    assert ('equator.silver' in pieces)==layered
    if layered:
        assert root['enamelTrial']==study.SELECTED
        assert pieces['equator.face'].hits(pieces['equator.silver'])
        assert pieces['equator.silver'].hits(pieces['equator.rim'])
    print('Evaluated',len(pieces),'pieces. Controls',values,flush=True)
    check.ticks(pieces,values['readingDeg'])
    check.check_fit(pieces,press)
    check.sweep(pieces,press,values['readingDeg'])
    # Read the closest pair of marks on the actual two rules.
    def marks(k):
        p=pieces[k+'.ticks'].xyz.reshape(-1,8,3).mean(axis=1)
        return (check.angle((p-check.C)@check.frame())+26)%360.
    fixed,moving=marks('equator'),marks('vernier')
    error=abs((fixed[None,:]-moving[:,None]+180)%360-180)
    tick=round(values['readingDeg']*10)%10
    j=round(values['readingDeg']+.9*tick)
    assert error[tick,j]<.001
    print('Coincidence at vernier',tick,'fixed',j,'error',float(error[tick,j]),'degrees')


if __name__=='__main__':
    main()

