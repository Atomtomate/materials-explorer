"""Fired dial, pale travelling rule and small pockets of contrasting glass."""
from scenes.trial.instrument import CENTER
from library.trial.window import Finish


def _fired(label, low, high, axis, edge=None, polished=.27, coat=.21):
    g = Finish('SG · '+label)
    # Fine powder and occasional pinholes in a mostly level polished glaze.
    # Absolute units keep this working across the moving and fixed rules.
    flow = g.grain((1.45,1.08,1.27),3.7,.28)
    powder = g.grain((.103,.092,.096),2.6,.18)
    grain = g.grain((.43,.29,.41),3.4,.15)
    pin = g.linear(g.grain((.219,.24,.211),1.9),17,-12.1,True)
    level = g.add(g.mul(flow,.39),g.add(g.mul(powder,.38),g.mul(grain,.23)))
    # The first inspection at 18× showed clouding resembling paper stock.
    # Let touch and glass relief carry fine variation, not large pigment clouds.
    pigment = g.add(g.mul(flow,.13),g.add(g.mul(powder,.67),g.mul(grain,.20)))
    color = g.mix(g.linear(pigment,1.63,-.315,True),(*low,1),(*high,1))
    color = g.mix(g.mul(pin,.21),color,(*low,1))
    height = g.add(g.mul(grain,.31),g.add(g.mul(powder,.18),g.mul(pin,-.83)))
    rough = g.add(g.linear(level,.209,polished-.125,True),g.mul(pin,.099))
    if edge is not None:
        # Buffing follows the arc just inside the two close-facing arrises.
        # Avoid an unbroken white stripe. Very fine individual drawn marks
        # appear intermittently in the polished band.
        z = g.add(g.dot(g.object,tuple(axis)),-axis.dot(CENTER))
        from_edge = g.math('ABSOLUTE',g.linear(z,1,-edge))
        strip = g.linear(g.add(from_edge,g.mul(flow,.93)),-.92,1.6,True)
        q = g.node('CombineXYZ',g.mul(z,24),g.mul(flow,.66),0).outputs[0]
        pull = g.linear(g.noise(1,1.75,q),10,-6.14,True)
        mark = g.mul(pull,g.mul(strip,g.linear(grain,3.3,-1.03,True)))
        height = g.add(height,g.mul(mark,-.38))
        rough = g.add(g.add(rough,g.mul(strip,-.057)),g.mul(mark,.152))
        color = g.mix(g.mul(mark,.11),color,(.29,.19,.107,1))
    g.relief(height,.012,.67)
    g.put('Coat Roughness',g.linear(rough,.82,.025,True))
    g.put('Coat IOR',1.51)
    g.finish(color,rough,0,coat+.064)
    # Same slight waviness on the outer polish as on the colour beneath.
    normal = g.bs.inputs['Normal']
    if normal.is_linked:
        g.wire(g.bs.inputs['Coat Normal'],normal.links[0].from_socket)
    return g.material


def bind(s, axis, settings):
    s['ivory'] = _fired('ivory enamel',(.718,.565,.327),(.963,.841,.591),axis,-8.44,.276,.24)
    s['oxide'] = _fired('blue-black enamel ink',(.002,.003,.008),(.009,.014,.026),axis,polished=.32)
    if settings['scale']=='ink':
        s['plate'] = _fired('fired midnight dial',(.0028,.005,.012),(.011,.021,.043),axis,-8,.292,.235)
        s['figures'] = _fired('cream infill',(.76,.58,.319),(.966,.836,.569),axis,polished=.315)
    else:
        s['plate'],s['figures'] = s['satin'],s['oxide']
    s['register-red'] = _fired('vermilion infill',(.293,.005,.003),(.754,.035,.012),axis,polished=.25,coat=.31)
