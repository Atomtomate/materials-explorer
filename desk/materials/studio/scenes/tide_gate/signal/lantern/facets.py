"""An alternative allocation along the same four ribs. No change to Pin itself."""
from .. import kite, module
from . import option


def _spread(stone):
    # Return half the striped regions' output to the wider blue planes.
    # Leave the pin, edge, dark facets, core body and whole reverse untouched.
    mesh = stone.data
    area = kite._area(mesh)
    pool = [0., 0., 0.]
    for i, mat in enumerate(mesh.materials):
        if mat.name.split(' ')[-1] in ('Skirt', 'Ray', 'Spine', 'Frost'):
            ink, gain = option._sockets(mat)
            moved = gain.default_value*.5
            for c in range(3):
                pool[c] += area[i]*ink.default_value[c]*moved
            gain.default_value -= moved
    index = mesh.materials.find(module.PREFIX+'Ice')
    if index < 0 or min(pool) <= 0:
        raise ValueError('Missing radiating facets')
    ink, gain = option._sockets(mesh.materials[index])
    light = [gain.default_value*ink.default_value[c]+pool[c]/area[index] for c in range(3)]
    gain.default_value = max(light)
    ink.default_value = (*(c/max(light) for c in light), 1.)


def build(scene, state="field", *, bevel="base"):
    """Build instead of option. The off and day controls are identical."""
    result = option.build(scene, state, bevel=bevel)
    if result['active']:
        group = scene.collection.children[result['collection']]
        _spread(group.objects[module.PREFIX+'Wind rose'])
    result.update(pattern='facets', fractionToIce=.5)
    return result
