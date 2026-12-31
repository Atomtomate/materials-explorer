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
    # One woman throughout. hair-strands is the finished portrait and figure is the finished full figure.
    # Every other picture here takes one thing away from one of those two.
    'hair': ('strands', 'shell'),
    'head': ('averaged',),
    'light': ('dusk',),
    'eyes': ('shipped', 'film'),
    'pores': ('map', 'detail'),
    'figure': ('figure',),
    'stance': ('pack',),
    'dress': ('pack',),
    # Everyone else.
    'passengers': ('passengers',),
    'people': ('people',),
    'size': ('15', '25', '35'),
    'pose': ('dressed', 'checked'),
    'fur': ('bare', 'coat'),
    'scan': ('imported', 'wet'),
    'rat': ('rat',),
    'cast': ('coat', 'jacket', 'hat'),
    'einar': ('portrait', 'platform', '15', '25', '35'),
    # Compare with einar-portrait: another base in the same light, seen by the same camera.
    'base': ('standin',),
}
# These need an optional download, so ask for them by name.
OPTIONAL = ('cast', 'einar')


def clear():
    from . import mpfb
    bpy = mpfb.enable()
    # Remove by data, not by selection: Einar keeps many objects hidden.
    bpy.data.batch_remove(bpy.data.objects)
    bpy.data.batch_remove(bpy.data.collections)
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
    return groom.follow(hair, parts['rig'])


def cast_names():
    clear()
    from . import person
    return list(person.CAST)


def framed(eye, share, distance=3.6):
    """Frame a standing figure so that the head fills this share of the picture height, with the eyes at 30 per cent."""
    from . import stage
    x, y, z = eye
    view = .23 / share
    stage.camera((x - .27 * distance, y - .96 * distance, z - .1), (x, y, z - .2 * view), 36 * distance / view, 5.6, focus=eye)


def eye_level(parts):
    from . import person
    e = person.points(parts['eyes'])
    return float(e[:, 0].mean()), float(e[:, 1].min()), float(e[:, 2].mean())


def keeper(plate, variant, quick):
    """One woman, seven comparisons. The recipe loses one thing at a time."""
    from . import person, stage
    recipe, skip = dict(person.CAST['keeper']), ()
    if variant == 'averaged':
        recipe.pop('head')
    if variant == 'shell':
        recipe.update(style=None, hair='long01')
    if plate == 'stance':
        recipe.update(stance=None, pose='standing01')
    if plate == 'dress':
        recipe.update(wardrobe=[], clothes=['female_elegantsuit01', 'male_boots'])
    if variant == 'shipped':
        skip = ('eyes',)
    if variant == 'map':
        skip = ('pores',)
    parts = person.build(recipe)
    whole = plate in ('figure', 'stance', 'dress', 'size')
    person.finish(parts, recipe, .15 if quick else .4 if whole else 1., skip)
    facts = dict(height=round(person.height(parts), 3), strands=parts.get('strands', 0), credits=parts.get('credits', []), **parts.get('head', {}))
    x, y, z = eye_level(parts)
    if whole:
        stage.platform()
        stage.light()
        if plate == 'size':
            framed((x, y, z), int(variant) / 100)
        else:
            stage.camera((-.9, -3.6, 1.3), (0, 0, .87), 58, focus=(x, y, z))
        return facts
    if variant == 'dusk':
        stage.room()
        stage.light()
    else:
        stage.window((x, y, z))
    if plate == 'eyes':
        stage.camera((x - .2, y - .75, z + .01), (x, y, z - .004), 175, 11, focus=(x - .03, y, z))
    elif plate == 'pores':
        stage.camera((x - .22, y - 1.05, z), (x - .016, y, z - .022), 330, 16, focus=(x - .03, y, z))
    else:
        stage.camera((x - .3, y - 1.4, z + .01), (x, y, z - .035), 105, 5.6, focus=(x - .03, y, z))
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
            hair = groom.follow(animal.coat(name, lines, uv, radius * (1 if quick else .7), dye), beast['root'])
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
    """Five more adults in everyday clothes from the packs."""
    from . import person, stage
    import bpy
    recipes = [person.CAST[name] for name in ('smith', 'elder', 'clerk', 'student', 'captain')]
    everyone = [person.build(r) for r in recipes]
    for i, parts in enumerate(everyone):
        parts['rig'].location.x += (i - 2) * .74
        parts['rig'].location.y += .28 * (i % 2)
    bpy.context.view_layer.update()
    for recipe, parts in zip(recipes, everyone):
        person.finish(parts, recipe, .06 if quick else .25)
    stage.daylight()
    stage.camera((-.5, -7.2, 1.35), (0, 0, .9), 62, 8)
    return dict(heights=[round(person.height(p), 2) for p in everyone], hidden=[p['hidden'] for p in everyone])


def passengers(plate, variant, quick):
    """Two travellers in period dress, turned towards each other."""
    from . import person, stage
    import bpy
    recipes = [person.CAST['traveller'], person.CAST['gentleman']]
    everyone = [person.build(r) for r in recipes]
    for x, turn, parts in zip((-.36, .4), (.35, -.45), everyone):
        parts['rig'].location.x += x
        parts['rig'].rotation_euler.z += turn
    bpy.context.view_layer.update()
    for recipe, parts in zip(recipes, everyone):
        person.finish(parts, recipe, .1 if quick else .4)
    stage.platform()
    stage.light()
    stage.camera((-1.1, -4.3, 1.25), (0, 0, .95), 60)
    return dict(heights=[round(person.height(p), 2) for p in everyone], hidden=[p['hidden'] for p in everyone],
                credits=[c for p in everyone for c in p.get('credits', [])])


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


def cast(plate, variant, quick):
    """Real people from photographs, exactly as scanned.

    For private comparison only. Never commit, publish or share a picture of a scanned person.
    """
    from . import cast as people, person, stage
    name = dict(coat='HSR0081-Body-004-LOD1', jacket='HSR0040-Body-004-LOD1', hat='HSR0161-Body-002-LOD0')[variant]
    body = people.scan(name)
    at = person.points(body)
    top = float(at[:, 2].max())
    head = at[at[:, 2] > top - .24]
    face = (float(head[:, 0].mean()), float(head[:, 1].min()), top - .17)
    stage.window(face, full=variant != 'hat')
    if variant != 'hat':
        # The scans keep scraps of the studio floor round the shoes. A floor 1 cm higher hides them.
        body.location.z -= .01
        stage.camera((-.9, -4.8, 1.25), (0, 0, top * .5), 75, 5.6, focus=face)
    else:
        stage.camera((face[0] - .25, face[1] - 1.35, face[2] + .02), (face[0], face[1], face[2] - .04), 90, 5.6, focus=face)
    return dict(height=round(top, 3), without_colour=body['faces_without_colour'], credit=people.SCAN_CREDIT)


def standin(plate, variant, quick):
    """An old man from the MakeHuman base, finished with every step here, in Einar's portrait light and camera."""
    from . import person, stage
    recipe = person.CAST['captain']
    parts = person.build(recipe)
    person.finish(parts, recipe, .15 if quick else 1.)
    x, y, z = eye_level(parts)
    stage.window((x, y, z))
    stage.camera((x - .62, y - 1.28, z - .02), (x - .02, y + .04, z - .04), 95, 8, focus=(x - .05, y - .01, z))
    return dict(own_height=round(person.height(parts), 3), strands=parts['strands'], **parts['head'])  # Einar's differs


def film(plate, variant, quick):
    """Einar, alone under a portrait light or on the platform in his whole outfit."""
    from . import cast as people, stage
    portrait = variant == 'portrait'
    rig = people.einar(look=(-.7, -2.6, 1.95) if portrait else (-1.2, -4.4, 1.3))
    if portrait:
        # Chin up a little, so that the window reaches his eyes under the brow.
        people.turn(rig, 'FK-Head', 'X', -7)
        people.gaze(rig, (-.7, -2.6, 1.75))
        stage.window((0, -.12, 1.66))
        stage.camera((-.62, -1.4, 1.64), (-.02, -.08, 1.62), 95, 8, focus=(-.05, -.13, 1.66))
    else:
        stage.platform()
        stage.light()
        if variant == 'platform':
            stage.camera((-1.2, -4.4, 1.3), (.1, 0, .92), 62, 4, focus=(0, -.13, 1.66))
        else:
            framed((-.05, -.13, 1.66), int(variant) / 100)
    return dict(credit=people.EINAR_CREDIT)


SCENES = dict(cast=cast, einar=film, base=standin, pose=fitting, fur=fox, scan=fish, people=people, passengers=passengers, rat=rat,
              **dict.fromkeys(('head', 'hair', 'eyes', 'pores', 'light', 'stance', 'dress', 'figure', 'size'), keeper))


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
    for plate in args.plates or [p for p in PLATES if p not in OPTIONAL]:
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
            # Height of the picture in metres at the focus distance. A head is about .23 m high.
            lens = scene.camera.data
            facts['view_height_m'] = round(lens.sensor_width * lens.dof.focus_distance / lens.lens * size[1] / max(size), 3)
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
