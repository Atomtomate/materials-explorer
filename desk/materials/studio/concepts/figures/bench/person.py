"""Build a dressed, posed MakeHuman figure from a small recipe."""
from pathlib import Path

import bpy
import numpy as np
from mathutils import Vector

from . import mpfb

# A recipe is plain data. Start from the cast below. Names under clothes, skin and eyebrows are assets in the
# pinned packs, wardrobe names are in wardrobe.py, stances in stance.py and hairstyles in scalp.py.
_MACROS = dict(gender=0., age=.5, muscle=.5, weight=.5, height=.5, proportions=.6, cupsize=.5, firmness=.5,
               african=0., asian=0., caucasian=0.)


def macros(**changes):
    """MPFB counts age .5 as 25 years and 1 as 90. African, asian and caucasian are its shape targets."""
    return {**_MACROS, **changes}


# head draws one face: sex 0 or 1, group as in heads.numbers, seed any whole number. Look at the result and
# draw again if you do not like it. The same seed always gives the same face.
CAST = {
    'keeper': dict(
        macros=macros(age=.54, muscle=.52, weight=.46, height=.56, proportions=.62, caucasian=1.), head=dict(sex=0, group=2, seed=5),
        skin='young_caucasian_female', iris='brownlight', eyebrows='eyebrow001', style='knot', melanin=.42, redness=.85,
        clothes=['punkduck_riding_boots'], wardrobe=['working_dress'], stance='easy'),
    'gentleman': dict(
        macros=macros(gender=1., age=.66, muscle=.55, weight=.5, height=.56, caucasian=1.), head=dict(sex=1, group=2, seed=3),
        skin='middleage_caucasian_male', iris='brown', eyebrows='eyebrow008', style='short', melanin=.75, redness=.3,
        clothes=['toigo_male_suit_3', 'shoes04', 'elvs_tophat1'], wardrobe=['frock_coat'], stance='attentive',
        dye={'suit': dict(saturation=.3, value=.55), 'tophat': dict(saturation=.05, value=.35)}),
    'traveller': dict(
        macros=macros(age=.6, weight=.42, height=.58, proportions=.65, caucasian=1.), head=dict(sex=0, group=2, seed=7),
        skin='middleage_caucasian_female', iris='brownlight', eyebrows='eyebrow001', style='knot', melanin=.8, redness=.35,
        clothes=['punkduck_riding_boots'], wardrobe=['working_dress'], stance='attentive',
        dye={'Faldaa': dict(saturation=.5, value=.9, tint=(1, .62, .5))}),
    'smith': dict(
        macros=macros(gender=1., age=.62, muscle=.6, weight=.58, height=.6, asian=1.), head=dict(sex=1, group=1, seed=2),
        skin='middleage_asian_male', iris='brown', eyebrows='eyebrow001', style='short', melanin=.95, redness=.4,
        clothes=['male_worksuit01', 'shoes01'], stance='easy'),
    'elder': dict(
        macros=macros(age=.86, muscle=.42, weight=.6, height=.47, african=1.), head=dict(sex=0, group=3, seed=12),
        skin='old_african_female', iris='brown', eyebrows='eyebrow012', style='knot', melanin=.6, redness=.2, grey=.8,
        clothes=['female_elegantsuit01', 'shoes03'], stance='attentive'),
    'clerk': dict(
        macros=macros(gender=1., age=.56, muscle=.7, height=.56, african=1.), head=dict(sex=1, group=3, seed=12),
        skin='young_african_male', iris='brown', eyebrows='eyebrow009', style='short', melanin=.97, redness=.3,
        clothes=['male_elegantsuit01', 'shoes04'], stance='easy'),
    'student': dict(
        macros=macros(age=.55, height=.55, asian=1.), head=dict(sex=0, group=1, seed=2),
        skin='young_asian_female', iris='brown', eyebrows='eyebrow010', style='waves', melanin=.95, redness=.3,
        clothes=['female_casualsuit01', 'shoes05'], stance='attentive'),
    'captain': dict(
        macros=macros(gender=1., age=.88, muscle=.45, weight=.55, height=.55, caucasian=1.), head=dict(sex=1, group=2, seed=2),
        skin='old_caucasian_male', iris='blue', eyebrows='eyebrow008', style='short', melanin=.5, redness=.2, grey=.85,
        clothes=['male_casualsuit05', 'shoes02'], stance='easy'),
}

# The recipes below use the packs alone, with MakeHuman's averaged face. check.py counts skin that comes through
# their clothes. They are kept for that and as the state before.
KEEPER = dict(
    macros=dict(gender=0., age=.54, muscle=.52, weight=.46, height=.56, proportions=.62, cupsize=.5, firmness=.5,
                african=0., asian=0., caucasian=1.),
    face={'mouth-corner-puller': .22, 'eyebrows-left-extern-up': .12, 'eyebrows-right-extern-up': .12},
    skin='young_caucasian_female', eyes='high-poly', iris='brownlight', eyebrows='eyebrow001', eyelashes='eyelashes01',
    teeth='teeth_base', hair='long01', clothes=['female_elegantsuit01', 'male_boots', 'fedora01'], pose='standing01')

# Five more adults from the same packs. MPFB counts age .5 as 25 years and 1 as 90.
PEOPLE = [
    dict(macros=dict(gender=1., age=.62, muscle=.6, weight=.58, height=.6, asian=1., african=0., caucasian=0.),
         skin='middleage_asian_male', iris='brown', eyebrows='eyebrow001', hair='short01',
         clothes=['male_worksuit01', 'shoes01'], pose='standing02'),
    dict(macros=dict(gender=0., age=.86, muscle=.42, weight=.6, height=.47, asian=0., african=1., caucasian=0.),
         skin='old_african_female', iris='brown', eyebrows='eyebrow012', hair='short03', melanin=.12, redness=.2,
         clothes=['female_elegantsuit01', 'shoes03'], pose='standing04'),
    dict(macros=dict(gender=1., age=.56, muscle=.7, weight=.5, height=.56, asian=0., african=1., caucasian=0.),
         skin='young_african_male', iris='brown', eyebrows='eyebrow009', hair='afro01',
         clothes=['male_elegantsuit01', 'shoes04'], pose='idle2'),
    dict(macros=dict(gender=0., age=.55, muscle=.5, weight=.62, height=.55, asian=1., african=0., caucasian=0.),
         skin='young_asian_female', iris='brown', eyebrows='eyebrow010', hair='ponytail01',
         clothes=['female_casualsuit01', 'shoes05'], pose='idle1'),
    dict(macros=dict(gender=1., age=.9, muscle=.4, weight=.55, height=.52, asian=0., african=0., caucasian=1.),
         skin='old_caucasian_male', iris='blue', eyebrows='eyebrow008', hair='short04',
         clothes=['male_casualsuit05', 'shoes02'], pose='standing04'),
]

# Two travellers in older formal dress. The hats and boots are CC BY, so credit their makers.
PASSENGERS = [
    {**KEEPER, 'clothes': ['toigo_female_suit', 'punkduck_riding_boots', 'elvs_tophat1'], 'pose': 'standing04'},
    dict(macros=dict(gender=1., age=.72, muscle=.55, weight=.55, height=.55, asian=0., african=0., caucasian=1.),
         skin='middleage_caucasian_male', iris='brown', eyebrows='eyebrow008', melanin=.8, redness=.6,
         ready=['short_crown', 'wild_thick_beard', 'wild_thick_moustache'],
         clothes=['toigo_male_suit_3', 'shoes04', 'culturalibre_cl_bowler_hat'], pose='idle2'),
]


def build(recipe, pose=True, tidy=True):
    """Return the parts by role. Order matters: shape, rig, skin, garments, then pose.

    MPFB discards unused materials whenever it dresses someone. Build every person
    before making materials of your own.
    """
    recipe = {'eyes': 'high-poly', 'eyelashes': 'eyelashes01', 'teeth': 'teeth_base', **recipe}
    human, props = mpfb.service('HumanService'), mpfb.properties()
    body = human.create_human()
    for name, value in recipe['macros'].items():
        assert name in mpfb.MACROS, name
        props.set_value(name, value, entity_reference=body)
    targets = mpfb.service('TargetService')
    targets.reapply_macro_details(body)
    parts = dict(body=body, clothes=[])
    if recipe.get('head'):
        # One individual instead of the averaged face. It comes first, because all else is fitted to it.
        from . import heads
        parts['head'] = heads.put(body, recipe['head'])
    # Face units go in before the brows and lashes, which are fitted to the shaped face.
    for name, value in recipe.get('face', {}).items():
        targets.load_target(body, mpfb.face(name), weight=value)
    rig = human.add_builtin_rig(body, 'default')
    human.set_character_skin(mpfb.asset('skins', recipe['skin']), body, skin_type='ENHANCED_SSS')
    parts['rig'] = rig
    for kind, role in mpfb.PARTS.items():
        names = recipe.get(kind) or []
        for name in [names] if isinstance(names, str) else names:
            path = mpfb.asset(kind, name)
            other = {mpfb.uuid(path): 'materials/' + recipe['iris'] + '.mhmat'} if kind == 'eyes' and 'iris' in recipe else None
            piece = human.add_mhclo_asset(path, body, asset_type=role, alternative_materials=other)
            if kind == 'clothes':
                parts['clothes'].append(piece)
            else:
                parts[kind] = piece
    # Garments that were made for someone else are fitted after the pack's own, which may lie beneath.
    for name in recipe.get('wardrobe', ()):
        from . import wardrobe
        wardrobe.wear(parts, name)
    for name, colour in recipe.get('dye', {}).items():
        from . import wardrobe
        for piece in (c for c in parts['clothes'] if name in c.name):
            wardrobe.dye(piece, **colour)
    # MPFB smooths garments only at render time, which shrinks them. Check what will be rendered.
    for piece in [body, *parts['clothes']]:
        for m in piece.modifiers:
            if m.type == 'SUBSURF':
                m.levels = m.render_levels
    # Judge cover in the rest pose, where no hand rests against a garment.
    parts['hidden'] = 0
    if tidy:
        clothes = parts['clothes']
        # A full skirt stands further off the leg than a trouser does. This does not catch every leg in a wide stride.
        parts['hidden'] = cover(body, clothes, .35 if recipe.get('wardrobe') else .09)
        # The packs' shoes include a sock that can push through a trouser leg.
        for shoe in [c for c in clothes if points(c)[:, 2].max() < .5]:
            cover(shoe, [c for c in clothes if c is not shoe])
    if recipe.get('head') or recipe.get('style'):
        # The base mesh is a coarse cage, which shows as corners on the skull. A drawn head is fitted to its smooth surface.
        smooth = body.modifiers.new('Round', 'SUBSURF')
        smooth.levels = smooth.render_levels = 2
    if pose and recipe.get('stance'):
        from . import stance
        stance.stand(rig, recipe['stance'])
    elif pose and recipe.get('pose'):
        mpfb.service('AnimationService').import_bvh_file_as_pose(rig, mpfb.asset('poses', recipe['pose']))
    bpy.context.view_layer.update()
    if tidy:
        ground(parts)
    return parts


def finish(parts, recipe, share=1., skip=()):
    """Skin with pores, wet eyes, and hair grown from the scalp. Call it once everyone is built and posed.

    share: 1 for a portrait, .3 for a preview or a figure that fills less than a third of the picture.
    skip: 'eyes' or 'pores', to see what one step adds.
    """
    from . import face, scalp, skin
    skin.tune(parts['body'])
    parts['skin_gain'] = skin.balance(parts['body'])
    if 'eyes' not in skip:
        skin.wet_eyes(parts['eyes'])
        face.iris(parts['eyes'], wide=.84 / parts.get('head', {}).get('eye_scale', 1))
    if 'pores' not in skip:
        face.detail(parts['body'], parts['eyes'])
        if share > .6:
            face.down(parts['body'], parts['eyes'])
    hats = [c for c in parts['clothes'] if points(c)[:, 2].min() > height(parts) - .3]
    if recipe.get('style'):
        scalp.dress(parts, recipe['style'], recipe.get('melanin', .42), recipe.get('redness', .85), share,
                    male=recipe['macros']['gender'] > .5, grey=recipe.get('grey', 0), hat=hats[0] if hats else None)
    return parts


def points(obj):
    """World positions after pose, masks and subdivision."""
    seen = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = seen.to_mesh()
    out = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get('co', out)
    out = out.reshape(-1, 3)
    m = np.array(obj.matrix_world)
    seen.to_mesh_clear()
    return out @ m[:3, :3].T + m[:3, 3]


def surface(obj):
    """A ray and nearest-point tree over the posed mesh."""
    from mathutils.bvhtree import BVHTree
    seen = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = seen.to_mesh()
    tree = BVHTree.FromPolygons([obj.matrix_world @ v.co for v in mesh.vertices],
                                [tuple(p.vertices) for p in mesh.polygons])
    seen.to_mesh_clear()
    return tree


def cover(body, garments, reach=.09):
    """Mask skin, or a shoe, where cloth surrounds it. Returns the number of vertices hidden.

    The packs' own delete groups leave some covered skin in place, and a posed hip can
    push it through a skirt. A vertex counts as covered when five rays, one straight out
    and four tilted by 45 degrees, all meet cloth. Skin near a hem or an open collar
    lets one ray out and stays.
    """
    # Work on the plain mesh, so that every point matches one vertex.
    paused = [m for m in body.modifiers if m.type in ('MASK', 'SUBSURF') and m.show_viewport]
    for m in paused:
        m.show_viewport = False
    bpy.context.view_layer.update()
    at = points(body)
    seen = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    out = np.array([v.normal[:] for v in seen.data.vertices]) @ np.array(body.matrix_world)[:3, :3].T
    for m in paused:
        m.show_viewport = True
    under = np.zeros(len(at), bool)
    for garment in garments:
        cloth, spread = surface(garment), points(garment)
        # Headwear is left out because the scalp still has to carry the hair.
        if spread[:, 2].min() > 1.2:
            continue
        near = ((at > spread.min(0) - reach) & (at < spread.max(0) + reach)).all(1) & ~under
        for i in np.flatnonzero(near):
            n = Vector(out[i]).normalized()
            side = n.orthogonal().normalized()
            across = n.cross(side)
            start = Vector(at[i]) - n * .008  # begin just inside, so skin already through the cloth counts too
            under[i] = all(cloth.ray_cast(start, d.normalized(), reach)[0] is not None
                           for d in (n, n + side, n - side, n + across, n - across))
    edges = np.array([e.vertices[:] for e in body.data.edges])
    # Close pinholes, then keep two rings of skin under every edge. A mask also drops
    # the faces next to a hidden vertex, so one ring would show as a notch at the hem.
    covered = under.copy()
    for flip in (False, True, True, True):
        more = under ^ flip
        ring = more.copy()
        np.logical_or.at(ring, edges[:, 0], more[edges[:, 1]])
        np.logical_or.at(ring, edges[:, 1], more[edges[:, 0]])
        under = ring ^ flip
    chosen = np.flatnonzero(under)
    # The rings that stay are drawn in slightly, so that a bent leg does not reach the cloth.
    rim = body.vertex_groups.new(name='Under an edge')
    rim.add(np.flatnonzero(covered & ~under).tolist(), 1, 'REPLACE')
    draw = body.modifiers.new('Under an edge', 'DISPLACE')
    draw.vertex_group, draw.mid_level, draw.strength = rim.name, 0, -.009
    group = body.vertex_groups.new(name='Under garments')
    group.add(chosen.tolist(), 1, 'REPLACE')
    mask = body.modifiers.new('Under garments', 'MASK')
    mask.vertex_group, mask.invert_vertex_group = group.name, True
    bpy.context.view_layer.update()
    return len(chosen)


def ground(parts):
    """A BVH pose can lift or sink the figure. Seat its lowest point, shod or barefoot, at Z = 0."""
    low = min(float(points(o)[:, 2].min()) for o in [parts['body'], *parts['clothes']])
    parts['rig'].location.z -= low
    bpy.context.view_layer.update()
    return low


def height(parts):
    return float(points(parts['body'])[:, 2].max())


def triangles(obj):
    """Posed triangles with their UVs."""
    seen = obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = seen.to_mesh()
    mesh.calc_loop_triangles()
    n = len(mesh.loop_triangles)
    vi, li = np.empty(n * 3, np.int32), np.empty(n * 3, np.int32)
    mesh.loop_triangles.foreach_get('vertices', vi)
    mesh.loop_triangles.foreach_get('loops', li)
    co = np.empty(len(mesh.vertices) * 3, np.float32)
    mesh.vertices.foreach_get('co', co)
    uv = np.empty(len(mesh.loops) * 2, np.float32)
    mesh.uv_layers.active.data.foreach_get('uv', uv)
    m = np.array(obj.matrix_world)
    co = co.reshape(-1, 3) @ m[:3, :3].T + m[:3, 3]
    seen.to_mesh_clear()
    return co[vi].reshape(-1, 3, 3), uv.reshape(-1, 2)[li].reshape(-1, 3, 2)


def folder(path):
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def aim(obj, target):
    obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z', 'Y').to_euler()
