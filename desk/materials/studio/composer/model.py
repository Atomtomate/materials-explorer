"""Render resolved Nocturne cabinet jobs, one JSON object per line on stdin.

The design engine handles validation and inheritance. This worker builds a new
scene for each effective design, leaving lettering to the export compositor.
"""
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import bpy

import alloy
import cabinet
import chasing
import dial
import hardware
import studio


LIGHTS = {'window': 'day', 'lamp': 'evening', 'rake': 'rake', 'flat': 'flat'}
WOOD = {'table': 'blend', 'plain': 'joiner'}
# Linear conductor colours. The turned copper bands and gilt accents are inlays.
METALS = {'brass': (.910, .778, .423), 'nickel': (.665, .695, .741),
          'copper': (.955, .400, .243)}
JEWELS = {'ruby': (.31, .005, .009), 'sapphire': (.008, .053, .55),
          'amber': (.8, .238, .007)}
GLAZES = {
    'teal': None,  # Original fired enamel from chasing.
    'cobalt': {
        'celadon': ((.021, .087, .39, 1), (.31, .58, .92, 1)),
        'peacock': ((.004, .013, .106, 1), (.037, .145, .68, 1)),
    },
    'wine': {
        'celadon': ((.228, .015, .048, 1), (.84, .32, .26, 1)),
        'peacock': ((.073, .003, .026, 1), (.48, .036, .107, 1)),
    },
}


def stock(materials, values, part):
    """Make local conductor slots only where the specified stock differs."""
    local = materials.copy()
    metal = values[part + '.alloy']
    color = METALS[metal]
    plaque = part == 'plaque'
    adjustable = plaque or part.startswith('handles.')
    wear = values[part + '.wear'] if adjustable else .5
    nominal = .31 if plaque else .225
    roughness = values[part + '.roughness'] if adjustable else nominal
    if metal == 'brass' and wear == .5 and roughness == nominal:
        return local
    for key in ('brass', 'plaque') if plaque else ('brass',):
        # Retain the difference in polish between the nameplate and its rim.
        rough = max(.05, roughness - .085) if plaque and key == 'brass' else roughness
        mat = studio.solid(f'{part} · {key} · {metal}', color, 1., rough)
        alloy.service(alloy.Graph(mat), key, (*color, 1), wear, rough)
        local[key] = mat
    return local


def mark(obj, component, name):
    obj['nocturne_component'] = component
    obj['nocturne_id'] = component + '.' + name


def tag_new(component):
    """The casting names describe each layer, independent of its assigned stock."""
    for obj in bpy.context.scene.objects:
        if 'nocturne_id' in obj:
            continue
        group = component
        if component == 'frame' and obj.name.startswith(('Hide ·', 'Waxed stitch')):
            group = 'backing'
        role = obj.get('nocturne_part') or re.sub('[^a-z0-9]+', '-', obj.name.lower()).strip('-')
        mark(obj, group, role)


def build(values, report=lambda *_: None):
    materials = studio.start('touch')
    cabinet.cabinet(materials, WOOD[values['frame.wood']],
                    hide=values['backing.hide'], roughness=values['backing.roughness'])
    tag_new('frame')
    report(12, 'Casting hardware')
    sides = ('handles.left', 'handles.right')
    handles = [(stock(materials, values, side), values[side + '.angleDeg']) for side in sides]
    parts = hardware.build(materials, handles=handles,
                           plaque_materials=stock(materials, values, 'plaque'))
    for index, side in enumerate(sides):
        mark(parts[index * 2], side, 'mount')
        mark(parts[index * 2 + 1], side, 'grip')
    mark(parts[-1], 'plaque', 'cartouche')

    report(20, 'Firing enamel')
    mounts = stock(materials, values, 'ornaments')
    jewel = values['ornaments.jewel']
    if jewel != 'ruby':
        finish = (JEWELS[jewel], .3, .19, .64)
        mounts['ruby'] = studio.solid(jewel, *finish)
        alloy.age(mounts, {'ruby': finish}, 'touch', keys=('ruby',))
    chasing.build(mounts, glazes=GLAZES[values['ornaments.enamel']])
    if values['ornaments.relief'] == 'pressed':
        chasing.flatten()
    tag_new('ornaments')

    report(27, 'Turning bezel')
    dial.build(materials, bezel_materials=stock(materials, values, 'dial'))
    tag_new('dial')
    return bpy.context.scene


def render(job):
    def report(progress, stage):
        event = dict(id=job['id'], progress=progress, stage=stage)
        print('NOCTURNE ' + json.dumps(event), flush=True)

    report(5, 'Preparing joinery')
    scene = build(job['values'], report)
    scene.cycles.seed = job['seed']
    scene.cycles.use_animated_seed = False
    report(35, 'Rendering with Cycles')
    studio.render(job['output'], **job['camera'], width=job['width'], samples=job['samples'],
                  mode=LIGHTS[job['values']['scene.lighting']])
    tag_new('scene')
    report(100, 'Rendered')


if __name__ == '__main__':
    for line in sys.stdin.buffer:
        if line.strip():
            render(json.loads(line))
