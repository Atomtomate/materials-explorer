"""Dressed lamp, with only the inner opal's diffuse transmission share raised."""
from scenes.studies.reading_lamp.examples.reflector import study as dressed

CHOICE = 'opal84'
DEFAULTS = dressed.DEFAULTS.copy()
resolve = dressed.resolve
aim_light = dressed.aim_light
fitting = dressed.fitting


def apply(root):
    """Use the existing inner scattering graph. Refuse a different covering."""
    cover, = (p for p in root.children_recursive if p.get('partId') == 'globe.envelope')
    outer, inner = (slot.material for slot in cover.material_slots)
    if outer == inner or inner.users != 1:
        raise ValueError('Expected a dedicated opal facing')

    def source(socket):
        link, = socket.links
        return link.from_node

    mix = source(inner.node_tree.nodes['Material Output'].inputs['Surface'])
    if mix.type != 'MIX_SHADER' or [source(mix.inputs[i]).type for i in (1, 2)] != [
            'BSDF_DIFFUSE', 'BSDF_TRANSLUCENT']:
        raise ValueError('Expected the Dressed diffuse/translucent pair')
    share = source(mix.inputs[0])
    if share.type != 'MATH' or share.operation != 'MULTIPLY_ADD' or not share.use_clamp:
        raise ValueError('Expected the clamped opal field')
    field, scale, offset = share.inputs[:3]
    if (source(field).type != 'TEX_NOISE' or scale.is_linked or offset.is_linked or
            abs(scale.default_value - .106) > 1e-6 or
            abs(offset.default_value - (.56 - .053)) > 1e-6):
        raise ValueError('Expected the unmodified Dressed facing')
    offset.default_value = .84 - .053
    return root


def build(m, settings=None):
    """Drop-in builder for a fresh room, before normal lighting."""
    return apply(dressed.build(m, settings))
