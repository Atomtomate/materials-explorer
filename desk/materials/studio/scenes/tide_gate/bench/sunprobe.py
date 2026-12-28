"""Identify paths at the directional source using light shader sockets.

These are deliberately non-physical diagnostic settings. They do not
alter the water or other surfaces. An ordinary pass and the complementary
setting are needed to judge a path selection.
"""
from ..paint import Nodes

TESTS=('one','none','glass','gloss','diffuse','direct','forward','reflection','after',
       'repeat','twice','indirect','deep','primary','transmitted','multiple','cross','rest')


def install(lamp,test):
    assert lamp.type=='SUN' and test in TESTS
    g=Nodes(lamp)
    path=g.add('LightPath','Paths at finite solar source',0).outputs
    n=g.add('Emission','Solar sample')
    out=g.add('OutputLight')
    if test in ('one','none'):
        factor=1. if test=='one' else 0.
    elif test in ('cross','rest'):
        cross=g.op('MULTIPLY',g.op('GREATER_THAN',path['Diffuse Depth'],.5),
                   g.op('GREATER_THAN',path['Transmission Depth'],.5))
        factor=cross if test=='cross' else g.op('SUBTRACT',1.,cross)
    elif test in ('glass','gloss','diffuse','direct','forward','reflection'):
        signal={'glass':'Transmission','gloss':'Glossy','diffuse':'Diffuse','direct':'Shadow',
                'forward':'Camera','reflection':'Reflection'}[test]
        factor=path['Is '+signal+' Ray']
    else:
        variable,depth={'after':('Ray',0),'repeat':('Ray',1),'twice':('Ray',2),
                        'indirect':('Diffuse',0),'deep':('Diffuse',1),'primary':('Glossy',0),
                        'transmitted':('Transmission',0),'multiple':('Transmission',1)}[test]
        factor=g.op('GREATER_THAN',path[variable+' Depth'],depth+.5)
    g.link(factor,n.inputs['Strength'])
    g.link(g.place(n).outputs[0],out.inputs[0])
    g.place(out)
