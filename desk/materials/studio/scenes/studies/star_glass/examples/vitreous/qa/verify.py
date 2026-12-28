"""Verify the independently built close-up trial in the original mounting."""
from argparse import ArgumentParser
import bpy
import numpy as np
from scenes.studies.star_glass import study as base,check
from scenes.trial import workshop as w
from .. import study,check as layers
from . import precision,seats
from .compare import CASES


def test(settings):
    values=base.resolve(settings)
    assert precision.DEFAULTS==base.DEFAULTS==study.DEFAULTS
    bpy.ops.wm.read_factory_settings(use_empty=True)
    m=w.materials()
    press=check.baseline(m)
    original=check.material_state(m)
    for invalid in ({'dial':'blue'},{'readingDeg':.125},{'scale':'gold'}):
        try:
            precision.build(m,invalid)
        except (ValueError,TypeError):
            continue
        raise AssertionError(invalid)
    with w.section('02 · Star glass'):
        root=precision.build(m,settings) if settings else precision.build(m)
    group=bpy.data.collections['02 · Star glass']
    assert set(group.objects)=={root,*root.children_recursive}
    assert original==check.material_state(m)
    assert {k:root[k] for k in study.DEFAULTS}==values
    bpy.context.view_layer.update()
    pieces=check.snapshot(group)
    layered=values['scale']=='ink'
    assert len(pieces)==573+int(layered)
    assert ('equator.silver' in pieces)==layered
    if layered:
        assert root['enamelTrial']==study.SELECTED and root['inspectionTrial']=='precision'
        obj={o['pieceId']:o for o in group.objects if 'pieceId' in o}
        graph=bpy.context.evaluated_depsgraph_get()
        spec=dict(study.TRIALS[study.SELECTED],**CASES['precision'])
        glass=layers.Piece(obj['equator.face'],graph,spec)
        layers.profile(glass,glass.closed(),spec)
        silver=layers.Piece(obj['equator.silver'],graph,spec)
        silver.closed()
        layers.verify_bond(glass,silver,obj,spec)
        edge,beds=seats.inspect(obj,graph,spec)
        beds.update(layers.Piece(obj['equator.ticks'],graph,spec).beds)
        assert beds==glass.beds and len(beds)==65592 and edge<.0002
        assert len(glass.tri)==1029260
        out=obj['equator.face'].data.materials[0].node_tree.nodes['Material Output']
        surface=out.inputs['Surface'].links[0].from_node
        assert surface.type=='BSDF_GLASS'
        assert out.inputs['Volume'].links[0].from_node.type=='VOLUME_ABSORPTION'
        bump=surface.inputs['Normal'].links[0].from_node
        assert abs(bump.inputs['Distance'].default_value-.0075)<.00001
    print('Evaluated',len(pieces),'pieces. Controls',values,flush=True)
    angle=values['readingDeg']
    check.ticks(pieces,angle)
    check.check_fit(pieces,press)
    check.sweep(pieces,press,angle)
    def marks(k):
        p=pieces[k+'.ticks'].xyz.reshape(-1,8,3).mean(axis=1)
        return (check.angle((p-check.C)@check.frame())+26)%360.
    a,b=marks('equator'),marks('vernier')
    tick=round(angle*10)%10
    target=round(angle+.9*tick)
    error=abs((a[target]-b[tick]+180)%360-180)
    assert error<.001
    print('Coincidence at vernier',tick,'fixed',target,'error',float(error),'degrees')


if __name__=='__main__':
    arg=ArgumentParser(description=__doc__)
    arg.add_argument('--brass',action='store_true')
    arg.add_argument('--prism',action='store_true')
    opts=arg.parse_args()
    settings={}
    if opts.brass:
        settings.update(scale='brass',readingDeg=50.)
    if opts.prism:
        settings.update(cut='prism',readingDeg=0.)
    test(settings)
