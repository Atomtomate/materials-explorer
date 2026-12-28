"""Cross the wet planks. A shallow hollow collects water along each run.

The exposed material is a two-interface approximation. Pore darkening and
the free surface have separate masks. The millimetre relief feeds bump
normals only. Neither mesh heights nor optical properties of the vapour,
sea, droplets or glass are changed.
"""
from .focusing import Extend,textures
from .quay import A,B,HEAD


def set_coat(m,dry=False):
    g=Extend(m)
    v,o=g.vec,g.op
    def choose(kind=None,label=None):
        a,=(n for n in g.graph.nodes if (not kind or n.type==kind) and (not label or n.label==label))
        return a
    oak=choose('BSDF_PRINCIPLED')
    q=choose('COMBXYZ').outputs[0]
    x,y,z=textures(g,q)
    dye=choose(label='Cut oak').outputs[0]
    coarse=choose(label='Patches of spray').outputs[0]
    shiver=choose(label='Slight shiver').outputs[0]
    pore=choose(label='Open pores').outputs[0]
    fibre=choose(label='Curved grain').outputs[0]
    # The boards are 181 mm wide on 188 mm centres. Longitudinal pools
    # wind slowly with the grain. A torn margin runs out around the dowels.
    centre=HEAD.dot(B)-.097
    u=o('SUBTRACT',o('FLOORED_MODULO',o('ADD',y,.094-centre),.188),.094)
    off=g.noise(v('MULTIPLY',q,(.161,1.08,.82)),8.34,4.,.559,.231,'Low places in the oak')
    u=o('MULTIPLY_ADD',u,11.05,o('MULTIPLY_ADD',off,.384,-.192))
    rim=o('MULTIPLY',u,u)
    # Head in mm with respect to the bottom of a 1.28 mm depression.
    head=o('MULTIPLY_ADD',off,3.8,o('MULTIPLY_ADD',coarse,1.73,-2.36))
    ripple=o('MULTIPLY_ADD',shiver,.145,o('MULTIPLY_ADD',pore,.18,-.1625))
    rim=o('MULTIPLY_ADD',rim,1.28,o('MULTIPLY_ADD',fibre,.77,-.385))
    wet=o('ADD',o('SUBTRACT',head,rim),ripple)
    damp=g.smooth(wet,-.52,.083,'Pores below the water line')
    edge=g.smooth(wet,-.132,.091,'Pooling at the centre')
    flat=g.smooth(wet,.041,.19)
    meniscus=o('MULTIPLY',g.smooth(wet,-.12,.071),g.smooth(wet,.338,.072))
    glints=o('MULTIPLY_ADD',meniscus,.234,o('MULTIPLY_ADD',ripple,.314,.11))
    # A level free surface through the centre. Raise a small bead near
    # the contact line. Very fine pores survive in the exposed margin.
    profile=o('ADD',glints,o('MULTIPLY',rim,o('SUBTRACT',1.,flat)))
    b=g.add('Bump','Reflecting skin · 1 mm')
    b.inputs['Strength'].default_value=1.
    b.inputs['Distance'].default_value=.001
    g.link(profile,b.inputs['Height'])
    coat=g.place(b).outputs['Normal']
    pale=v('MULTIPLY',dye,(1.111,1.084,1.064))
    shade=v('MULTIPLY',pale,(.397,.376,.421))
    colour=g.mix(damp,pale,shade,'Oak inside the wet rim')
    if dry:
        colour=pale
        scale=0.
        rough=.54
    else:
        scale=o('MULTIPLY_ADD',edge,.82,o('MULTIPLY_ADD',damp,.141,.032))
        rough=o('MULTIPLY_ADD',damp,-.165,.54)
    # Match the IOR of the brine droplets already present on the same board.
    for name in ('Base Color','Roughness','Coat Normal','Coat Weight','Coat Roughness'):
        for link in list(oak.inputs[name].links):
            g.graph.links.remove(link)
    g.link(colour,oak.inputs['Base Color'])
    g.link(rough,oak.inputs['Roughness'])
    g.link(coat,oak.inputs['Coat Normal'])
    g.link(scale,oak.inputs['Coat Weight'])
    g.link(o('MULTIPLY_ADD',flat,-.116,.153),oak.inputs['Coat Roughness'])
    oak.inputs['Coat IOR'].default_value=1.335
    return dict(name=m.name,nodes=len(g.graph.nodes),pitch=.188,width=.181,sag_mm=1.28,centre=centre,
                raised_mm=.234,dry=dry)


def build(s,dry=False):
    obj=s.objects['T0 · Slippery running boards']
    chosen=[m for m in obj.data.materials if 'Slippery red oak ' in m.name]
    assert len(chosen)==4
    return dict(object=obj.name,materials=[set_coat(m,dry) for m in chosen],
                axis=[list(A),list(B)],dry=dry,lights=0,geometry='bump only')
