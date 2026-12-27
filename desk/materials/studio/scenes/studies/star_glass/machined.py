"""Local Cycles finishes. In Studio geometry one object-space unit is one mm."""
from math import tau

from mathutils import Vector
from library.trial.window import Finish


def turned(obj, p, n):
    """Keep the original lathe centre and spindle axis with the moving stock."""
    obj['turnOriginMm'] = tuple(float(x) for x in p)
    obj['turnAxis'] = tuple(Vector(n).normalized())
    if obj.get('partId') in ('vernier', 'crown') or obj.get('pieceId','').startswith('poise.collet'):
        obj['turnTouch'] = 1.
    return obj


# Tinted faces, rubbed edge, deposit, roughness, anisotropy, relative tarnishing.
# The exposed brass colour uses the linear RGB example in Arnold's OpenPBR
# Base reference. The warmer body and extent of wear are art-directed.
BRASS = (.962,.713,.464)
STOCK = {
    'satin':  ((.801,.465,.156), BRASS,          (.149,.061,.018), .279, .64, .89),
    'brass':  ((.714,.392,.112), BRASS,          (.118,.044,.015), .247, .49, 1.0),
    'gilt':   ((.791,.361,.071), (.986,.64,.24),(.161,.052,.009), .243, .47, .77),
    'gold':   ((.932,.572,.183), (.986,.70,.31),(.219,.085,.023), .183, .29, .45),
    'bronze': ((.183,.087,.038), (.542,.249,.09),(.042,.017,.007), .316, .43, .97),
    'steel':  ((.314,.377,.483), (.573,.61,.66),(.058,.052,.049), .237, .61, .65),
}


def _attribute(g, key, output='Vector'):
    return g.node('Attribute', attribute_type='OBJECT', attribute_name=key).outputs[output]


def _lay(g, anisotropy, detail):
    """Concentric tool paths on end faces and circumferential ones on barrels."""
    origin = _attribute(g,'turnOriginMm')
    axis = _attribute(g,'turnAxis')
    delta = g.vector('SUBTRACT',g.object,origin)
    circle = g.vector('CROSS_PRODUCT',axis,delta)
    radius = g.node('VectorMath',circle,operation='LENGTH').outputs['Value']
    height = g.dot(delta,axis)

    def world(v):
        return g.node('VectorTransform',v,vector_type='VECTOR',convert_from='OBJECT',
                      convert_to='WORLD').outputs[0]

    # Principled stretches the lobe *along* Tangent. The feed direction is
    # across the cut, where the slopes of the tool marks vary the most.
    direction = g.node('VectorMath',world(circle),operation='NORMALIZE').outputs[0]
    feed = g.vector('CROSS_PRODUCT',direction,g.geo['Normal'])
    tangent = g.node('VectorMath',feed,operation='NORMALIZE').outputs[0]
    g.put('Tangent',tangent)
    # Attribute outputs default to zero on unturned parts. Also fade at a
    # spindle's centre and at the sawn ends of partial arcs.
    valid = g.mul(g.linear(radius,4,-.4,True),g.linear(g.dot(feed,feed),1.6,-.6,True))
    g.put('Anisotropic',g.mul(valid,anisotropy))

    # Feed pitches in mm. Modulate both gloss and relief with the same cuts.
    # A two-coordinate chatter pattern goes all the way around without a seam.
    rz = g.node('CombineXYZ',radius,height,0).outputs[0]
    chatter = g.linear(g.noise(.38,2.1,rz),2.65,-1.325)
    facing = g.math('ABSOLUTE',g.dot(world(axis),g.geo['Normal' if detail else 'True Normal']))
    mix = g.linear(facing,2.5,-1.15,True)
    face_pitch, barrel_pitch = (.060,.052) if detail else (.215,.187)
    end = g.math('COSINE',g.add(g.mul(radius,tau/face_pitch),chatter))
    side = g.math('COSINE',g.add(g.mul(height,tau/barrel_pitch),chatter))
    scallops = g.add(g.mul(mix,end),g.mul(g.linear(mix,-1,1),side))
    rough = g.mul(valid,g.add(g.mul(scallops,.45),chatter))
    if not detail:
        return rough,rough
    # A shorter feed needs shallower grooves to preserve microfacet slopes.
    # A few broken cuts remain where the tool picked up a chip.
    depth = g.mul(valid,g.add(g.mul(scallops,.125),chatter))
    ring = g.noise(1/.068,1.3,rz)
    broken = g.mul(g.linear(g.noise(.92,2.1),5,-2.36,True),valid)
    nick = g.mul(broken,g.linear(ring,12,-8.19,True))
    return g.add(rough,g.mul(nick,1.8)),g.add(depth,g.mul(nick,-.84))


def _metal(slot, rubbed, detail):
    base, edge, oxide, rough, anisotropy, ageing = STOCK[slot]
    g = Finish('SG · machined '+slot)
    lay, relief = _lay(g,anisotropy,detail)
    tooth = g.noise(.164,1.8)
    slope = g.add(g.mul(lay,.038),g.linear(tooth,.086,-.043))
    height = g.add(relief,g.mul(tooth,.59))
    color, metallic = (*base,1), 1.
    if rubbed:
        # Pointiness measures local convexity. Let broken films persist on
        # sheltered surfaces and clear first along the hand-polished edges.
        crest = g.linear(g.geo['Pointiness'],11.8,-6.02,True)
        hollow = g.linear(g.geo['Pointiness'],-10.7,5.29,True)
        touch = _attribute(g,'turnTouch','Factor')
        cloud = g.noise(4.6,3.3,distortion=.28)
        fleck = g.noise(.73,2.2)
        stain = g.linear(g.add(cloud,g.mul(fleck,.36)),4.25,-2.92,True)
        wear = g.linear(g.add(g.mul(crest,g.linear(fleck,.78,.45)),g.mul(touch,.17)),1,0,True)
        deposit = g.linear(g.add(g.mul(stain,.51),g.mul(hollow,.83)),ageing,0,True)
        retained = g.mul(deposit,g.linear(wear,-.89,1))
        clean = g.mix(g.mul(wear,.84),color,(*edge,1))
        color = g.mix(retained,clean,(*oxide,1))
        metallic = g.linear(retained,-.58,1)
        slope = g.add(slope,g.add(g.mul(retained,.255),g.mul(wear,-.089)))
        height = g.add(g.mul(height,g.linear(wear,-.44,1)),g.mul(retained,1.45))
    g.relief(height,.0058,.48)
    g.finish(color,g.math('MAXIMUM',g.add(slope,rough),.11),metallic)
    g.material['rubbed'] = rubbed
    return g.material


def finish(s, rubbed=True, detail=False):
    """Bind new metal nodes on this instance only, retaining the chosen scale."""
    if type(rubbed) is not bool:
        raise ValueError('rubbed must be boolean')
    metals = {slot:_metal(slot,rubbed,detail) for slot in STOCK}
    for alias in ('plate','figures'):
        for slot,new in metals.items():
            if slot in s and s[alias] is s[slot]:
                s[alias] = new
                break
    s.update(metals)
