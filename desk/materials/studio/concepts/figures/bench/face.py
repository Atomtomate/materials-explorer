"""What a MakeHuman face lacks up close: pores, gloss zones, blood colour, a real iris, down.

One 2048 pixel map covers the whole body, so a face gets about 1.5 pixels per millimetre.
Everything finer has to come from a second layer that is laid out in millimetres.
"""
import bpy
import numpy as np

from . import person
from .setup import CAST

STAMPS = CAST / 'skin_stamps' / 'CGC_skin-stamps_CC0'
TILE_M = .048  # one tile covers 48 mm of skin, so a pore is .25 to .5 mm wide
# Light skin (types I to III) from the OpenPBR reference set, Apache-2.0.
LIGHT_PATH_MM, DARK_PATH_MM = (4.82, 1.69, 1.09), (3.67, 1.37, .68)


def _blur(a, size):
    """Gaussian blur that wraps round, by Fourier transform."""
    fy, fx = np.fft.fftfreq(a.shape[0])[:, None], np.fft.rfftfreq(a.shape[1])[None]
    return np.fft.irfft2(np.fft.rfft2(a) * np.exp(-2 * (np.pi * size) ** 2 * (fx ** 2 + fy ** 2)), a.shape)


def tile(name, side=2048, count=70, seed=3):
    """Turn one round stamp into a seamless height tile with values around -1 to 1."""
    source = bpy.data.images.load(str(STAMPS / f'CGC_skin-{name}.png'), check_existing=True)
    source.colorspace_settings.name = 'Non-Color'
    w, h = source.size
    a = np.empty(w * h * source.channels, np.float32)
    source.pixels.foreach_get(a)
    a = a.reshape(h, w, -1)[..., 0]
    y, x = np.mgrid[:h, :w] - w // 2
    r = np.hypot(x, y)
    inside = (r < .46 * w).astype(float)
    share = np.maximum(_blur(inside, .047 * w), 1e-3)
    flat = (a - _blur(a * inside, .047 * w) / share) * (r < .45 * w)
    power = np.sqrt(np.maximum(_blur(flat ** 2, .094 * w), 0) / np.maximum(_blur(inside, .094 * w), 1e-3))
    flat *= np.clip(power[h // 2, w // 2] / np.maximum(power, 1e-6), 0, 3)
    soft = np.clip((.42 * w - r) / (.09 * w), 0, 1)
    soft = (soft * soft * (3 - 2 * soft)) ** 4
    total, weight = np.zeros((side, side)), np.zeros((side, side))
    rng = np.random.default_rng(seed)
    for k in range(count):
        part, mask = np.rot90(flat, k % 4) if name.startswith('pores') else flat, np.rot90(soft, k % 4)
        at = np.ix_(*((np.arange(n) + rng.integers(side)) % side for n in (h, w)))
        gain = rng.uniform(.5, 1)
        total[at] += part * mask * gain
        weight[at] += (mask * gain) ** 2
    out = total / np.sqrt(np.maximum(weight, 1e-5))
    out = np.clip(out / np.percentile(np.abs(out), 99.5), -1.4, 1.4)
    image = bpy.data.images.new('Skin ' + name, side, side, float_buffer=True, is_data=True)
    image.pixels.foreach_set(np.repeat(out[..., None], 4, 2).astype(np.float32).ravel())
    image.update()
    image.pack()
    return image


def _near(at, centre, size):
    return np.exp(-(((at - centre) / size) ** 2).sum(1))


def zones(body, eyes):
    """Store rest positions in metres, and where the face is red, oily and porous."""
    from . import heads
    # The shaped body. The base mesh alone would put the zones where an average person has a face.
    at = heads.shape(body)[0]
    e = np.array([v.co[:] for v in eyes.data.vertices])
    e = np.array([np.abs(e[:, 0]).mean(), e[:, 1].mean(), e[:, 2].mean()])
    middle = at[(np.abs(at[:, 0]) < .006) & (at[:, 2] < e[2]) & (at[:, 2] > e[2] - .06)]
    tip = middle[middle[:, 1].argmin()]
    side = np.abs(at) * [1, 0, 0] + at * [0, 1, 1]
    left = np.where(at[:, 0] > 0, 1.12, .88)  # the two cheeks of a real face differ
    red = (.85 * _near(side, tip + [.006, .004, 0], [.015, .014, .012])
           + .8 * left * _near(side, [.041, tip[1] + .034, tip[2] - .002], [.019, .03, .017])
           + .35 * _near(side, [0, tip[1] + .02, tip[2] - .068], [.02, .02, .014])
           + .6 * _near(side, [e[0] + .045, .0, tip[2] + .01], [.012, .05, .04])
           + .4 * _near(side, [e[0] - .008, e[1] - .012, e[2] - .012], [.016, .02, .007]))
    oil = (.8 * _near(side, tip + [0, .004, .01], [.013, .02, .03]) + _near(side, [0, tip[1] + .02, e[2] + .022], [.018, .03, .02])
           + .65 * _near(side, [0, tip[1] + .02, e[2] + .055], [.05, .03, .025])
           + .35 * _near(side, [.045, tip[1] + .04, e[2] - .022], [.016, .03, .012]))
    pore = .3 + _near(side, tip + [.012, .012, .002], [.026, .03, .024]) + .35 * _near(side, [0, tip[1] + .02, e[2] + .05], [.05, .03, .03])
    for name, values in (('zone', np.stack([red, oil, pore], 1)), ('rest', at)):
        held = body.data.attributes.get(name) or body.data.attributes.new(name, 'FLOAT_VECTOR', 'POINT')
        held.data.foreach_set('vector', values.astype(np.float32).ravel())


class _Nodes:
    def __init__(self, tree):
        self.tree = tree

    def add(self, kind, out=0, links=(), values=(), **settings):
        n = self.tree.nodes.new('ShaderNode' + kind)
        for k, v in settings.items():
            setattr(n, k, v)
        for k, v in dict(values).items():
            n.inputs[k].default_value = v
        for k, s in dict(links).items():
            self.tree.links.new(s, n.inputs[k])
        return n.outputs[out]

    def math(self, op, *terms, clamp=False):
        n = self.tree.nodes.new('ShaderNodeMath')
        n.operation, n.use_clamp = op, clamp
        for i, v in enumerate(terms):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                self.tree.links.new(v, n.inputs[i])
        return n.outputs[0]

    def step(self, x, low, high):
        return self.add('MapRange', 0, {'Value': x}, {'From Min': low, 'From Max': high}, interpolation_type='SMOOTHSTEP')

    def noise(self, at, scale, detail=2, rough=.55):
        return self.add('TexNoise', 0, {'Vector': at}, {'Scale': scale, 'Detail': detail, 'Roughness': rough})

    def scaled(self, at, factor):
        return self.add('VectorMath', 0, {0: at}, {1: factor}, operation='MULTIPLY')

    def stamp(self, image, at, size):
        n = self.tree.nodes.new('ShaderNodeTexImage')
        n.image, n.projection, n.projection_blend, n.interpolation = image, 'BOX', .25, 'Cubic'
        self.tree.links.new(self.scaled(at, (1 / size,) * 3), n.inputs[0])
        return n.outputs[0]

    def tint(self, base, colour, factor):
        return self.add('MixRGB', 0, {'Fac': factor, 'Color1': base}, {'Color2': (*colour, 1)}, blend_type='MULTIPLY')


def detail(body, eyes, depth_m=.00009, flush=1., path_mm=None):
    """Lay pores, fine lines, gloss and blood colour over the 2K map. Call after skin.tune."""
    zones(body, eyes)
    if path_mm is None:
        # Between the two published values by the lightness that skin.balance measured.
        fair = np.clip((body.get('skin_level', .33) - .06) / .27, 0, 1)
        path_mm = [fair * a + (1 - fair) * b for a, b in zip(LIGHT_PATH_MM, DARK_PATH_MM)]
    big, small, lines, crease = (tile(n) for n in ('pores-big', 'pores-small', 'wrinkles-small', 'wrinkles-lips'))
    for slot in body.material_slots:
        g = next((n for n in slot.material.node_tree.nodes if n.type == 'GROUP' and 'SSS strength' in n.inputs), None)
        if not g:
            continue
        for channel, path in zip('RGB', path_mm):
            g.inputs['SSS radius ' + channel].default_value = path
        lips = 'lips' in slot.name
        g.node_tree = t = g.node_tree.copy()
        n = _Nodes(t)
        bsdf = next(x for x in t.nodes if x.type == 'BSDF_PRINCIPLED')
        rest = n.add('Attribute', 1, attribute_name='rest')
        split = t.nodes.new('ShaderNodeSeparateXYZ')
        t.links.new(n.add('Attribute', 1, attribute_name='zone'), split.inputs[0])
        red, oil, pore = split.outputs
        pits = n.math('ADD', n.math('MULTIPLY', n.stamp(big, rest, TILE_M), pore), n.math('MULTIPLY', n.stamp(small, rest, TILE_M), .45))
        fine = n.stamp(lines, rest, TILE_M * .62)
        relief = n.math('ADD', pits, n.math('MULTIPLY', fine, .5))
        if lips:
            relief = n.math('MULTIPLY', n.stamp(crease, n.scaled(rest, (1, 1, .5)), .03), 1.5)
        swell = n.noise(rest, 150, 4)  # the 5 to 10 mm unevenness under the pores
        height = n.math('ADD', n.math('MULTIPLY', relief, depth_m), n.math('MULTIPLY', swell, .00022))
        bump = n.add('Bump', 0, {'Height': height}, {'Strength': 1, 'Distance': 1})
        for k in ('Normal', 'Coat Normal'):
            t.links.new(bump, bsdf.inputs[k])
        # Oil lowers the roughness, a pore raises it, and broad noise breaks up the rest.
        rough = n.math('SUBTRACT', .4 if lips else .53, n.math('MULTIPLY', oil, .13))
        rough = n.math('SUBTRACT', rough, n.math('MULTIPLY', relief, .07))
        rough = n.math('ADD', rough, n.math('MULTIPLY', n.math('SUBTRACT', n.noise(rest, 70, 3), .5), .22), clamp=True)
        t.links.new(rough, bsdf.inputs['Roughness'])
        for k in ('Coat Weight', 'Coat Roughness', 'Specular IOR Level'):
            for link in list(bsdf.inputs[k].links):
                t.links.remove(link)
        t.links.new(n.math('ADD', .16 if lips else .04, n.math('MULTIPLY', oil, .16)), bsdf.inputs['Coat Weight'])
        bsdf.inputs['Coat Roughness'].default_value = .3
        bsdf.inputs['Specular IOR Level'].default_value = .5
        # Blood takes green and blue away. It does not add red.
        base = bsdf.inputs['Base Color'].links[0].from_socket
        if lips:
            c = n.tint(base, (.8, .66, .66), n.math('MULTIPLY', n.math('SUBTRACT', .5, n.math('MULTIPLY', relief, .5)), .55, clamp=True))
        else:
            patch = n.math('MULTIPLY', red, n.math('MULTIPLY_ADD', n.step(n.noise(rest, 85, 4, .6), .25, .7), .6, .4))
            c = n.tint(base, (.98, .66, .64), n.math('MULTIPLY', patch, flush, clamp=True))
            c = n.tint(c, (.9, .82, .72), n.step(n.noise(rest, 32, 5, .65), .45, .8))
            spots = n.add('TexVoronoi', 0, {'Vector': n.add('VectorMath', 0, {0: rest, 1: n.scaled(n.add('TexNoise', 1, {'Vector': rest}, {'Scale': 300}), (.0012,) * 3)}, operation='ADD')}, {'Scale': 190})
            spots = n.math('MULTIPLY', n.math('SUBTRACT', 1, n.step(spots, .08, .26)), n.step(n.noise(rest, 55, 2), .52, .66))
            c = n.tint(c, (.72, .5, .36), n.math('MULTIPLY', spots, .5))
            c = n.tint(c, (.8, .62, .55), n.math('MULTIPLY', n.math('MULTIPLY', relief, -.5), 1, clamp=True))
        t.links.new(c, bsdf.inputs['Base Color'])


def iris(eyes, wide=.84, dim=.62, keep=.62):
    """Shrink the painted iris from 13.5 to 11.7 mm and take the glow out of it."""
    node = next(n for n in eyes.material_slots[0].material.node_tree.nodes if n.type == 'TEX_IMAGE')
    w, h = node.image.size
    a = np.empty(w * h * 4, np.float32)
    node.image.pixels.foreach_get(a)
    a = a.reshape(h, w, 4)
    y, x = np.mgrid[:h, :w].astype(np.float32)
    out, R = a.copy(), .114 * w  # iris radius in the 'brownlight' picture
    for cx, cy in ((205 / 700, 1 - 491 / 700), (494 / 700, 1 - 208 / 700)):
        dx, dy = x - cx * w, y - cy * h
        r = np.hypot(dx, dy) + 1e-6
        k = np.interp(r, [0, R * wide, R * 1.25], [1 / wide, 1 / wide, 1])
        near = r < R * 1.25
        sx, sy = (cx * w + dx * k).clip(0, w - 1).astype(int), (cy * h + dy * k).clip(0, h - 1).astype(int)
        out[near] = a[sy, sx][near]
        t = (r / (R * wide))[..., None]
        grey = out[..., :3].mean(-1, keepdims=True)
        tone = (grey + (out[..., :3] - grey) * keep) * dim * np.interp(t, [0, .78, .98], [1, 1, .4])
        soft = np.interp(t, [.97, 1.05], [1, 0])
        white = out[..., :3] * [.92, .86, .83]
        ball = (r < R * 2.1)[..., None]
        out[..., :3] = np.where(ball, tone * soft + white * (1 - soft), out[..., :3])
    image = bpy.data.images.new('Iris', w, h, alpha=True)
    image.colorspace_settings.name = node.image.colorspace_settings.name
    image.pixels.foreach_set(out.astype(np.float32).ravel())
    image.update()
    image.pack()
    node.image = image


def down(body, eyes, count=170000, seed=5):
    """Peach fuzz on face and neck: .6 to 1.8 mm long, 9 micrometres in radius, almost without pigment."""
    from . import groom
    rng = np.random.default_rng(seed)
    seen = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
    mesh = seen.to_mesh()
    mesh.calc_loop_triangles()
    n = len(mesh.loop_triangles)
    v, m = np.empty(n * 3, np.int32), np.empty(n, np.int32)
    mesh.loop_triangles.foreach_get('vertices', v)
    mesh.loop_triangles.foreach_get('material_index', m)
    at, out = (np.empty(len(mesh.vertices) * 3, np.float32) for _ in range(2))
    mesh.vertices.foreach_get('co', at)
    mesh.vertices.foreach_get('normal', out)
    seen.to_mesh_clear()
    world = np.array(body.matrix_world)
    at, out = at.reshape(-1, 3) @ world[:3, :3].T + world[:3, 3], out.reshape(-1, 3) @ world[:3, :3].T
    v = v.reshape(-1, 3)
    bare = [i for i, s in enumerate(body.material_slots) if s.name.endswith(('.body', '.ears'))]
    e = person.points(eyes)
    middle = at[v].mean(1)
    keep = np.isin(m, bare) & (middle[:, 2] > e[:, 2].mean() - .17)
    for half in (-1, 1):
        ball = e[np.sign(e[:, 0] - e[:, 0].mean()) == half].mean(0)
        keep &= np.linalg.norm((middle - ball) * [1, .6, 1.5], axis=1) > .021
    v = v[keep]
    corner = at[v]
    size = np.linalg.norm(np.cross(corner[:, 1] - corner[:, 0], corner[:, 2] - corner[:, 0]), axis=1)
    pick = rng.choice(len(v), count, p=size / size.sum())
    share = rng.dirichlet((1, 1, 1), count)[..., None]
    root, normal = (corner[pick] * share).sum(1), (out[v[pick]] * share).sum(1)
    normal /= np.linalg.norm(normal, axis=1, keepdims=True)
    lie = np.array([0, .25, -1.]) + rng.normal(0, .35, (count, 3))
    lie -= (lie * normal).sum(1, keepdims=True) * normal
    lie /= np.linalg.norm(lie, axis=1, keepdims=True)
    length = rng.uniform(.0006, .0018, (count, 1, 1))
    s = np.linspace(0, 1, 5)[None, :, None]
    lines = root[:, None] + length * (normal[:, None] * (.75 * s - .25 * s ** 2) + lie[:, None] * (.35 * s + .55 * s ** 2))
    return groom.curves('Down', lines.astype(np.float32), 9e-6, groom.hair_material('Down', .12, .3, .35, .5))
