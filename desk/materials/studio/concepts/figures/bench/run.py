"""Render the figure pairs. Each pair changes one thing and keeps the camera, light and seed.

From Studio, with the renderer's Python:
    python -B -m concepts.figures.bench.run --list
    python -B -m concepts.figures.bench.run hair skin --quick
Plates go to .work/figures/plates. --quick is for looking, not for publishing.
"""
import argparse
import json
from pathlib import Path
import time

import numpy as np

from .setup import HOME, SOURCES

OUT = HOME / 'plates'
PLATES = {
    'hair': ('shell', 'strands'),
    'eyes': ('shipped', 'film'),
    'skin': ('stock', 'measured'),
    'pose': ('dressed', 'checked'),
    'fur': ('bare', 'coat'),
    'scan': ('imported', 'wet'),
    'figure': ('figure',),
    'people': ('people',),
    'passengers': ('passengers',),
    'rat': ('rat',),
}


def clear():
    from . import mpfb
    bpy = mpfb.enable()
    bpy.ops.object.select_all(action='SELECT')
    bpy.ops.object.delete()
    # MPFB reuses a skin group that has the same name, such as Human.body. If the old group
    # stays, the next person gets the last person's skin.
    bpy.data.orphans_purge(do_recursive=True)
    return bpy


def locks(parts, recipe, count, radius, curl=True):
    """Strands for a hairstyle whose strips run from root to tip."""
    from . import groom, person
    lines = groom.strands(*person.triangles(parts['hair']), count, spread=.007 if curl else .004)
    lines = groom.seat(lines, person.surface(parts['body']))
    for hat in parts['clothes']:
        p = person.points(hat)
        if p[:, 2].min() > person.height(parts) - .3:
            centre = [p[:, 0].mean(), p[:, 1].mean(), p[:, 2].min() + .02]
            lines = groom.tuck(lines, person.surface(hat), centre)
    pigment = groom.hair_material(parts['body'].name + ' hair', recipe.get('melanin', .36), recipe.get('redness', 1.))
    hair = groom.curves(parts['body'].name + ' strands', lines, radius, pigment)
    if curl:
        groom.node(hair, 'Clump Hair Curves', Factor=.45, Shape=.4, Tip_Spread=.004, Guide_Distance=.011,
                   Existing_Guide_Map=False)
        groom.node(hair, 'Curl Hair Curves', Factor=1., Subdivision=1, Curl_Start=.12, Radius=.012, Factor_Start=.2,
                   Factor_End=1., Frequency=6., Random_Offset=.8, Guide_Distance=.011, Existing_Guide_Map=True)
    groom.node(hair, 'Frizz Hair Curves', Distance=.0035, Factor=.6)
    parts['hair'].hide_render = True
    return hair


def keeper(plate, variant, quick):
    from . import person, skin, stage
    parts = person.build(person.KEEPER)
    if variant != 'stock':
        skin.tune(parts['body'])
    if variant != 'shipped':
        skin.wet_eyes(parts['eyes'])
    facts = dict(height=round(person.height(parts), 3), hidden=parts['hidden'], skin=skin.describe(parts['body']))
    if variant != 'shell':
        count = 12000 if quick else 75000
        # .036 mm is a real strand. The quick view has fewer, so they are thicker.
        locks(parts, person.KEEPER, count, 1.1e-4 if quick else 3.6e-5)
        facts['strands'] = count
    stage.platform()
    stage.light()
    top = person.height(parts)
    if plate == 'figure':
        stage.camera((-1, -3.6, 1.2), (0, 0, .88), 52)
    elif plate == 'eyes':
        stage.camera((-.2, -.7, top - .1), (0, -.09, top - .118), 135, 5.6, focus=(-.02, -.13, top - .115))
    elif plate == 'skin':
        stage.camera((-.3, -.95, top - .13), (.005, -.05, top - .145), 105, 4, focus=(-.02, -.12, top - .13))
    else:
        stage.camera((-.34, -1.25, top - .12), (0, -.02, top - .13), 85, 2.8, focus=(0, -.1, top - .12))
    return facts


def fitting(plate, variant, quick):
    """The figure whose skirt lets the most skin through, close to the hip."""
    from . import person, skin, stage
    parts = person.build(person.PEOPLE[1], tidy=variant == 'checked')
    person.ground(parts)
    skin.tune(parts['body'])
    stage.daylight()
    stage.camera((-.7, -1.7, .82), (0, -.02, .7), 100, 8)
    return dict(height=round(person.height(parts), 3), hidden=parts['hidden'])


def fox(plate, variant, quick):
    from . import animal, groom, person, stage
    import bpy
    beast = animal.load(sample('Fox'), 1.08)
    body, rig = beast['body'], beast['rig']
    for track in rig.animation_data.nla_tracks:
        track.mute = True
    rig.animation_data.action = bpy.data.actions['Survey']
    rig.animation_data.action_slot = bpy.data.actions['Survey'].slots[0]
    bpy.context.scene.frame_set(20)
    smooth = body.modifiers.new('Round', 'SUBSURF')
    smooth.levels = smooth.render_levels = 2
    bpy.context.view_layer.update()
    beast['root'].location.z -= float(person.points(body)[:, 2].min())
    bpy.context.view_layer.update()
    at = person.points(body)
    nose = at[np.argmin(at[:, 1])]
    facts = dict(welded=beast['welded'])
    if variant == 'coat':
        def guard(share, height):
            return (np.interp(share, [0, .06, .16, .3, .62, .8, 1], [.003, .006, .02, .036, .03, .055, .065])
                    * np.interp(height, [0, .12, .4, 1], [.35, .5, 1, 1]))
        many = 1 if quick else 4
        under = animal.fur(body, nose, 70000 * many, lambda s, h: guard(s, h) * .55, 2e-5)
        over = animal.fur(body, nose, 26000 * many, guard, 3e-5, lift=.55, seed=9)
        dye = animal.coat_material('Fox coat', animal.picture(body), saturation=.78, value=.8)
        for name, (lines, uv), radius in (('Undercoat', under, 3.6e-5), ('Guard hair', over, 6.5e-5)):
            hair = animal.coat(name, lines, uv, radius * (1 if quick else .7), dye)
            groom.node(hair, 'Clump Hair Curves', Factor=.6, Shape=.3, Tip_Spread=.001, Guide_Distance=.012,
                       Existing_Guide_Map=False)
            groom.node(hair, 'Frizz Hair Curves', Distance=.0015, Factor=.6)
        facts['strands'] = 96000 * many
    stage.platform()
    stage.light()
    stage.camera((-1.25, -1.5, .62), (0, .02, .3), 62, 4, focus=nose.tolist())
    return facts


def fish(plate, variant, quick):
    from . import animal, person, stage
    import bpy
    beast = animal.load(sample('BarramundiFish'), .62)
    root, body = beast['root'], beast['body']
    root.rotation_euler.y += np.pi / 2 * .97
    bpy.context.view_layer.update()
    # The lower fin is stiff in the scan. Let the flank, not the fin, touch the stone.
    z = person.points(body)[:, 2]
    root.location.z -= float(np.percentile(z, 6))
    bpy.context.view_layer.update()
    if variant == 'wet':
        animal.wet(body)
    stage.platform()
    stage.light()
    c = person.points(body).mean(0)
    stage.camera((c[0] - .5, c[1] - .85, .6), (c[0], c[1], .03), 68, 5.6)
    return dict(welded=beast['welded'])


def people(plate, variant, quick):
    from . import person, skin, stage
    import bpy
    everyone = [person.build(r) for r in person.PEOPLE]
    for i, parts in enumerate(everyone):
        parts['rig'].location.x += (i - 2) * .82
        parts['rig'].location.y += .25 * (i % 2)
    bpy.context.view_layer.update()
    for recipe, parts in zip(person.PEOPLE, everyone):
        skin.tune(parts['body'])
        skin.wet_eyes(parts['eyes'])
        if 'melanin' in recipe:
            locks(parts, recipe, 8000 if quick else 30000, 1.2e-4 if quick else 6e-5, curl=False)
    stage.daylight()
    stage.camera((-.5, -7.2, 1.35), (0, 0, .9), 58, 8)
    return dict(heights=[round(person.height(p), 2) for p in everyone], hidden=[p['hidden'] for p in everyone])


def passengers(plate, variant, quick):
    """Older formal dress from the MPFB packs, one hairstyle made from strips and one from the hair pack."""
    from . import groom, person, skin, stage
    import bpy
    everyone = [person.build(r) for r in person.PASSENGERS]
    for x, parts in zip((-.42, .42), everyone):
        parts['rig'].location.x += x
    bpy.context.view_layer.update()
    for parts in everyone:
        skin.tune(parts['body'])
        skin.wet_eyes(parts['eyes'])
    locks(everyone[0], person.PASSENGERS[0], 12000 if quick else 60000, 1.1e-4 if quick else 4.5e-5)
    recipe = person.PASSENGERS[1]
    dye = groom.hair_material('Beard', recipe['melanin'], recipe['redness'])
    for style in recipe['ready']:
        groom.ready(everyone[1]['body'], style, dye)
    stage.platform()
    stage.light()
    stage.camera((-1.1, -4.3, 1.25), (0, 0, .93), 58)
    return dict(heights=[round(person.height(p), 2) for p in everyone], hidden=[p['hidden'] for p in everyone])


def rat(plate, variant, quick):
    """A finished CC0 mammal, opened as it comes."""
    from . import animal, person, stage
    import bpy
    body = animal.append(sample('street_rat'), 'street_rat')
    stage.platform()
    stage.light()
    at = person.points(body)
    # Focus beside the eye. This close, a wide aperture would blur half of the body.
    near = at[np.argmin(at[:, 1])] + (.006, .022, .008)
    stage.camera((.15, -.15, .05), (0, -.012, .018), 85, 20, focus=near.tolist())
    bpy.context.scene.camera.data.clip_start = .004
    return dict(length=round(float(np.ptp(at[:, 1])), 3))


SCENES = dict(figure=keeper, hair=keeper, eyes=keeper, skin=keeper, pose=fitting, fur=fox, scan=fish, people=people, passengers=passengers,
              rat=rat)


def sample(name):
    """A pinned animal file, fetched by setup."""
    return next(HOME / 'animals' / a['file'] for a in SOURCES['animals'] if a['file'].startswith(name))


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('plates', nargs='*', choices=[*PLATES, []])
    args.add_argument('--only', help='One variant of the chosen plate')
    args.add_argument('--quick', action='store_true')
    args.add_argument('--list', action='store_true')
    args = args.parse_args()
    if args.list:
        return print(json.dumps(PLATES, indent=1))
    OUT.mkdir(parents=True, exist_ok=True)
    for plate in args.plates or PLATES:
        for variant in PLATES[plate]:
            if args.only and args.only != variant:
                continue
            bpy = clear()
            import cycles_device
            from . import stage
            started = time.time()
            facts = SCENES[plate](plate, variant, args.quick)
            size = (1120, 700) if plate == 'people' else (900, 720) if plate in ('fur', 'scan', 'eyes', 'pose', 'rat') else (720, 900)
            if args.quick:
                size = tuple(v // 2 for v in size)
            # White fur and blond hair pass light on many times before it leaves.
            scene = stage.exposure(*size, 16 if args.quick else 64, bounces=24 if plate in ('fur', 'people', 'rat') else 16)
            device = cycles_device.configure(scene)
            built = time.time() - started
            name = f'{plate}-{variant}' if variant != plate else plate
            scene.render.image_settings.file_format = 'PNG'
            scene.render.filepath = str(OUT / (name + '.png'))
            bpy.ops.render.render(write_still=True)
            facts.update(size=size, samples=scene.cycles.samples, seed=scene.cycles.seed, bounces=scene.cycles.max_bounces, device=device['device'],
                         build_seconds=round(built, 1), render_seconds=round(time.time() - started - built, 1),
                         blender=bpy.app.version_string)
            (OUT / (name + '.json')).write_text(json.dumps(facts, indent=1), encoding='utf-8')
            print('PLATE', name, json.dumps(facts), flush=True)


if __name__ == '__main__':
    main()
