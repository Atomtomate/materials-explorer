"""Tools travel in millimetres along a meridian. The footprint of a
stroke follows a circle in the sheet and has finite length in both axes.
"""
from math import tau
from library.trial.window import Finish
from scenes.studies.reading_lamp.examples.fitting.engraving import Layer
from scenes.studies.reading_lamp.examples.fitting.metal import INDEX,EXTINCTION
from scenes.studies.reading_lamp.surfaces import _brush,_distance
from .dome import LENGTH


def span(g):
    node=g.node('Attribute')
    node.attribute_name=LENGTH
    return node.outputs['Fac']


def frame(g):
    obj=g.node('SeparateXYZ',g.object)
    return span(g),obj.outputs['X'],obj.outputs['Y']


def feed(g,u,x,y,ratio):
    """Tangential correlation length in multiples of the across-grain length."""
    return g.node('CombineXYZ',u,g.mul(x,1/ratio),g.mul(y,1/ratio)).outputs[0]


def metric(slot):
    """A coordinate-only bypass of the six old compressed mappings.
    Keep the tone, every spatial frequency, BRDF, wear mix, normal and
    coat strength. The layer is copied before moving any socket.
    """
    g=Layer(slot.material,'Burnished · measured traverse')
    s,x,y=frame(g)
    groups=[(.385,.116),(1.09,),(.55,),(.083,),(1.48,.684),(1.06,.112)]
    shape=[13.,5.,8.,12.,6.,4.7]
    n=0
    warp=g.linear(g.noise(4.4,2.1),.124,-.062)
    for node in list(g.tree.nodes):
        if node.type!='COMBXYZ':
            continue
        targets=[link.to_node for link in node.outputs[0].links]
        if not targets or not all(item.type=='TEX_NOISE' for item in targets):
            continue
        sizes=tuple(round(1/t.inputs['Scale'].default_value,3) for t in targets)
        j=groups.index(sizes)
        u=g.add(s,warp)
        if j in (3,5):
            u=g.add(u,g.mul(x,.142 if j==3 else .069))
        frame_=feed(g,u,x,y,shape[j])
        for item in targets:
            g.wire(item.inputs['Vector'],frame_)
        n+=1
    assert n==6
    slot.material=g.material


def form(slot,kind='satin'):
    """An exposed circular cut, a shorter hand polish and a clear film.
    Neither the stamp count nor the sight line drives the surface colour.
    """
    g=Finish('Bell · '+kind+' traverse')
    s,x,y=frame(g)
    h=g.dot(g.object,(0,0,1))
    feed_run=g.linear(g.noise(6.23,1.9,distortion=.23),.118,-.059)
    u=g.add(s,feed_run)
    anneal=g.noise(10.21,3.8,distortion=.32)
    clouds=g.noise(3.47,2.4,distortion=.19)
    grit=g.noise(.128,2.2)
    coat=g.noise(.639,2.6)
    pass_=feed(g,u,x,y,6.8)
    fine=feed(g,u,x,y,11.35)
    brush=g.noise(.129,1.8,fine,.065)
    ribbon=g.noise(.48,2.14,pass_,.073)
    feed_mark=g.noise(1.16,2.14,pass_,.1)
    # A finite section of the turned track catches the polishing rag.
    phase=g.mul(g.add(u,g.mul(clouds,.045)),tau/.246)
    cut=g.cut(g.math('COSINE',phase),.662,2.95)
    cut=g.mul(cut,g.cut(g.add(ribbon,g.mul(anneal,.37)),.677,5.4))
    wipe=g.add(u,g.dot(g.object,(.058,-.079,0)))
    cloth=feed(g,wipe,x,y,8.82)
    fleck=g.cut(g.noise(.104,2.2,cloth,.12),.615,7.21)
    rag=g.noise(.72,2.5,cloth,.28)
    scuff=g.mul(fleck,g.cut(g.add(rag,g.mul(clouds,.51)),.805,4.27))
    # Accumulation at the socket neck and along the raised lower step.
    lip=_distance(g,s,.17,1.24)
    crown=_distance(g,h,35.14,2.73)
    protected=g.math('MAXIMUM',lip,crown)
    exposed=_distance(g,s,1.36,.63)
    field=g.add(anneal,g.add(g.mul(clouds,.69),g.mul(coat,.37)))
    tired=g.cut(field,1.213,3.52)
    pores=g.cut(g.add(grit,g.mul(clouds,.32)),.911,8.5)
    pits=g.mul(pores,g.linear(field,1.44,-.86,True))
    tarnish=g.add(g.mul(tired,.28),g.mul(protected,g.linear(coat,.72,.28)))
    dirt=g.linear(g.add(tarnish,g.mul(pits,.63)),1,0,True)
    clean=g.linear(g.add(exposed,g.mul(scuff,.59)),1,0,True)
    oxide=g.mul(dirt,g.linear(clean,-.87,1))
    # Approximate reflectance at the alloy/lacquer boundary. The clear
    # coat accounts for reflection at the air/film interface separately.
    n=1.49
    R=tuple(((a-n)**2+b*b)/((a+n)**2+b*b) for a,b in zip(INDEX,EXTINCTION))
    bright=(*[c*t for c,t in zip(R,(1,.946,.832))],1)
    warm=(*[c*t for c,t in zip(R,(.793,.571,.403))],1)
    tint=g.linear(g.add(field,g.add(g.mul(clean,.47),g.mul(feed_mark,.36))),.81,-.44,True)
    ground=g.mix(tint,warm,bright)
    base=g.mix(oxide,ground,(.147,.052,.016,1))
    polish=g.add(g.mul(brush,.42),g.add(g.mul(ribbon,.36),g.mul(rag,.22)))
    trace=g.add(g.mul(cut,.046),g.mul(scuff,.068))
    broken=g.add(g.add(g.mul(oxide,.174),trace),g.mul(clean,-.039))
    # Broad lacquer gloss and sharper tool scatter sit on separate normals.
    satin=kind=='satin'
    rough=g.add(g.linear(polish,.185,.173 if satin else .121),broken)
    coat_weight=g.linear(g.add(oxide,g.mul(clean,.32)),-.59,.76,True)
    g.finish(base,rough,g.linear(oxide,-.68,1,True),coat_weight)
    g.put('Coat Roughness',g.add(g.linear(g.add(anneal,g.mul(coat,.48)),.094,.088 if satin else .043),
                                 g.mul(broken,.36)))
    g.put('Coat IOR',n)
    g.put('Coat Tint',(.995,.885,.668,1))
    _brush(g,g.linear(oxide,-.26,.456 if satin else .369,True),.25)
    score=g.add(g.add(g.mul(brush,.62),g.mul(ribbon,.33)),
                g.add(g.mul(cut,-.194),g.add(g.mul(scuff,-.38),g.mul(pits,-.63))))
    g.relief(g.add(score,g.mul(feed_mark,.43)),.016 if satin else .011,.48)
    # Retain low, non-directional skin relief over the longer roller pass.
    orange=g.add(g.add(g.mul(anneal,3.52),g.mul(clouds,1.16)),
                 g.add(g.add(g.mul(coat,.54),g.mul(grit,.06)),g.mul(rag,.18)))
    veil=g.add(g.mul(feed_mark,.61),g.add(orange,g.add(g.mul(pits,-.277),g.mul(scuff,-.116))))
    face=g.node('Bump',.54,.0142)
    g.wire(face.inputs['Height'],veil)
    g.put('Coat Normal',face.outputs[0])
    slot.material=g.material
