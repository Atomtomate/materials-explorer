"""Formed vs straight star band. Heights and coating masks in object-local mm."""
from library.trial.window import Finish


def elevation(h):
    """Radial build above the underlying cone, zero at both lands."""
    return .255*(1-((h+1.6)/3.21)**2)


def border(row,pooled=False):
    """Two low polished rails beside a shallow enamel meniscus.

    Each rail blends into the old die. Optionally crown the middle of
    the band. Preserve the inside section and the original curl.
    """
    # Heights measured from the inner edge of each rail. Positive distances
    # run into the blue field. The rail stands proud of the nominal sheet.
    for sign,h0,width in ((1,-4.81,.31),(-1,1.61,.48)):
        brass = [(-width,0),(-width*.88,.012),(-width*.70,.042),
                 (-width*.51,.066),(-width*.36,.072),(-width*.23,.068),
                 (-width*.12,.058),(-width*.05,.045)]
        glass = [(0,.032),(.032,.022),(.071,.014),(.14,.006),(.24,.001),(.34,0)]
        path = brass+glass
        if sign==-1:
            path.reverse()
        for d,rise in path:
            h=h0+sign*d
            mat = 'ink' if (d>=0 if sign==1 else d>0) else 'bright'
            if sign==-1 and d==-width:
                mat='oxide'
            extra=elevation(h) if pooled and d>=0 else 0
            row(h,51-.25*h+rise+extra,mat)
        if sign==1 and pooled:
            for i in range(-19,20):
                h=-1.60+2.87*i/20
                row(h,51-.25*h+elevation(h),'ink')


def glass():
    """An opaque blue ground and clear, slightly uneven fused surface.

    Strength and roughness share a slow flow field. The contact masks stay
    under the rolled borders, separate from the cool central reflection.
    """
    from .surfaces import _distance
    g=Finish('Kiln blue · shade · formed')
    h=g.dot(g.object,(0,0,1))
    u=g.linear(h,1/3.21,1.60/3.21)
    depth=g.linear(g.mul(u,u),-1,1,True)
    wave=g.grain((1.37,1.37,1.06),1.5,.20)
    bath=g.grain((5.7,5.7,2.1),2.3,.21)
    fine=g.noise(.26,1.35)
    # More colour path at the heart of the enamel. Let the blue lighten at
    # the two edges where the glass runs thinner beside the exposed metal.
    mass=g.linear(g.add(g.mul(depth,.49),g.add(g.mul(bath,.62),g.mul(wave,.27))),1,-.08,True)
    ground=g.mix(mass,(.009,.055,.139,1),(.0027,.012,.043,1))
    edge=g.math('MAXIMUM',_distance(g,h,-4.81,.32),_distance(g,h,1.61,.32))
    worn=g.mul(edge,g.cut(g.grain((1.9,1.9,.45),2.1,.18),.54,6))
    deposit=g.mul(edge,g.mul(g.linear(g.add(fine,g.mul(wave,.49)),1.9,-.85,True),
                              g.linear(worn,-.88,1)))
    pigment=g.mix(g.mul(deposit,.67),ground,(.021,.009,.004,1))
    # Keep one dominant glass highlight, with a much quieter ground.
    g.finish(pigment,g.linear(bath,.129,.312),0,g.linear(deposit,-.43,.93))
    g.put('Specular IOR Level',.17)
    g.put('Coat IOR',1.51)
    g.relief(fine,.006,.26)
    crown=g.mul(depth,.89)
    texture=g.add(g.mul(wave,.46),g.mul(fine,.117))
    field=g.add(crown,g.add(texture,g.mul(bath,.43)))
    coat=g.node('Bump',.86,.043)
    g.wire(coat.inputs['Height'],field)
    g.put('Coat Normal',coat.outputs[0])
    ripple=g.linear(g.add(g.mul(wave,.81),g.mul(bath,.57)),.119,.09)
    rough=g.add(ripple,g.add(g.mul(deposit,.183),g.mul(worn,-.059)))
    g.put('Coat Roughness',g.linear(rough,1,0,True))
    return g.material


def polishing(g,h,r,warp,rough):
    """Interrupted passes of a buffing wheel sealed below the lacquer."""
    drift=g.noise(6.7,1.8)
    coord=g.node('CombineXYZ',g.add(h,g.linear(drift,.48,-.24)),g.mul(r,.49),
                 g.dot(g.object,(.081,.11,0))).outputs[0]
    lap=g.noise(1.09,2.1,coord,.13)
    # Smooth interrupted passes below the longitudinal highlight.
    # The common scale approximates a shared polishing process.
    track=g.linear(g.add(lap,g.mul(warp,.46)),1.45,-.54,True)
    rough=g.linear(g.add(rough,g.linear(track,.175,-.082)),1,0,True)
    return rough,lap,track


def revise(stock,trial,finish):
    from .surfaces import _turned
    if trial not in ('rails','glaze','formed','pooled','coined'):
        raise ValueError(trial)
    stock['raised_rails']=trial in ('rails','formed','pooled','coined')
    stock['pooled']=trial in ('pooled','coined')
    stock['coined']=trial=='coined'
    if trial in ('glaze','formed','pooled','coined'):
        stock['shade_band']=glass()
        if finish=='brass':
            stock['shade']=_turned('Bell · radial brush · lapped',bell=True,worked=True)
