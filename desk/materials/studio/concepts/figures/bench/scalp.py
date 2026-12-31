"""Hair that grows from the scalp of an MPFB figure: hairline, parting, clumps, baby hair, brows, lashes.

groom.py turns the strips of a MakeHuman hairstyle into strands. Those strips leave the crown bald and
stop at a hard line, which reads as a wig. Here every strand starts on the skin and no hair mesh is needed.
Metres, Z up, the figure faces -Y. Hair count and width are measured averages for Caucasian hair,
https://doi.org/10.2147/CCID.S394045, table 6. The other numbers were set by eye.
"""
import bpy
import numpy as np
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree

from . import groom, person

UP = np.array([0, 0, 1.])
# Height of the hairline above the eye centre (mm) by angle round the head (degrees, 0 = nose, 90 = ear).
FEMALE = ([0, 15, 30, 42, 52, 60, 65, 71, 78, 84, 88, 94, 104, 114, 122, 135, 150, 180],
          [63, 63.5, 60, 50, 38, 24, 8, -12, -22, -22, 4, 20, 20, 0, -26, -55, -73, -78])


# Men's foreheads are higher by about 7 mm in the middle and 12 mm at the temples (same source, table 5).
MALE = (FEMALE[0], [70, 70.5, 69, 63, 52, 36, 14, *FEMALE[1][7:]])


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def tree_of(points):
    k = KDTree(len(points))
    for i, p in enumerate(points):
        k.insert(p.tolist(), i)
    k.balance()
    return k


class Field:
    """Signed distance to the figure on a grid, so that whole arrays of points can collide at once."""

    def __init__(self, objects, low, high, step=.005):
        self.low, self.step = np.asarray(low, float), step
        self.n = np.ceil((np.asarray(high) - low) / step).astype(int) + 1
        axes = [self.low[a] + step * np.arange(self.n[a]) for a in range(3)]
        at = np.stack(np.meshgrid(*axes, indexing='ij'), -1).reshape(-1, 3)
        best = np.full(len(at), np.inf)
        for obj in objects:
            find = person.surface(obj).find_nearest
            for i, p in enumerate(at.tolist()):
                spot, normal, _, gap = find(p, .09)
                if spot is None:
                    continue
                sign = 1 if (p[0] - spot[0]) * normal[0] + (p[1] - spot[1]) * normal[1] + (p[2] - spot[2]) * normal[2] >= 0 else -1
                if sign * gap < best[i] and abs(gap) < .09:
                    best[i] = sign * gap
        best[~np.isfinite(best)] = .09
        self.d = best.reshape(self.n).astype(np.float32)

    def __call__(self, p):
        q = np.clip((p - self.low) / self.step, 0, self.n - 1.001)
        i = q.astype(int)
        f = q - i
        out = 0
        for c in np.ndindex(2, 2, 2):
            w = np.prod(np.where(np.array(c), f, 1 - f), -1)
            out = out + w * self.d[i[..., 0] + c[0], i[..., 1] + c[1], i[..., 2] + c[2]]
        return out

    def normal(self, p):
        h = self.step
        return unit(np.stack([self(p + h * np.eye(3)[a]) - self(p - h * np.eye(3)[a]) for a in range(3)], -1))

    def push(self, p, gap):
        """Move points that are nearer than gap back out."""
        d = self(p)
        near = d < gap
        if near.any():
            g = np.broadcast_to(gap, d.shape)[near]
            p[near] += self.normal(p[near]) * (g - d[near])[:, None]
        return p


class Skin(Field):
    """The same questions answered by the mesh itself. Slower and exact, for hair that lies on the skin."""

    def __init__(self, body):
        self.find = person.surface(body).find_nearest

    def _ask(self, p):
        flat = p.reshape(-1, 3)
        gap, face = np.empty(len(flat)), np.empty((len(flat), 3))
        for i, q in enumerate(flat.tolist()):
            spot, n, _, d = self.find(q)
            way = (q[0] - spot[0], q[1] - spot[1], q[2] - spot[2])
            out = way[0] * n[0] + way[1] * n[1] + way[2] * n[2] >= 0
            gap[i], face[i] = d if out else -d, n[:]
        return gap.reshape(p.shape[:-1]), face.reshape(p.shape)

    def __call__(self, p):
        return self._ask(p)[0]

    def normal(self, p):
        return self._ask(p)[1]

    def push(self, p, gap):
        d, n = self._ask(p)
        return p + n * np.maximum(gap - d, 0)[..., None]


class Head:
    """The posed head surface, its rest frame and the hairline."""

    def __init__(self, body, eyes, line=FEMALE, seed=1):
        arm = [m for o in (body, eyes) for m in o.modifiers if m.type == 'ARMATURE']
        world = person.points(body)
        for m in arm:
            m.show_viewport = False
        bpy.context.view_layer.update()
        rest = person.points(body)
        eye = person.points(eyes)
        for m in arm:
            m.show_viewport = True
        bpy.context.view_layer.update()
        self.eye = np.array([np.abs(eye[:, 0]).mean(), eye[:, 1].mean(), eye[:, 2].mean()])
        # The styles are written for one head. Slide every other head so that its eyes sit at the same depth.
        ahead = np.array([0, self.eye[1] + .1198, 0])
        rest, self.eye, self.ahead = rest - ahead, self.eye - ahead, ahead
        self.top = rest[:, 2].max()
        h = rest[:, 2] > self.top - .1
        a, b = rest[h].mean(0), world[h].mean(0)
        u, _, v = np.linalg.svd((rest[h] - a).T @ (world[h] - b))
        self.turn = u @ np.diag([1, 1, np.sign(np.linalg.det(u @ v))]) @ v
        self.a, self.b = a, b
        self.scale = (self.top - self.eye[2]) / .1085
        self.axis_y = -.05
        seen = body.evaluated_get(bpy.context.evaluated_depsgraph_get())
        mesh = seen.to_mesh()
        mesh.calc_loop_triangles()
        tri = np.empty(len(mesh.loop_triangles) * 3, np.int32)
        mesh.loop_triangles.foreach_get('vertices', tri)
        seen.to_mesh_clear()
        tri = tri.reshape(-1, 3)
        tri = tri[(rest[tri][:, :, 2] > self.eye[2] - .1).all(1)]
        self.tri, self.rest, self.world = tri, rest, world
        self.line = line
        # The hairline as points on the skin, with a slow wander of 3 mm and a fast one of 1.2 mm.
        rng = np.random.default_rng(seed)
        self.wander = [(rng.uniform(0, 6.3), k) for k in (5, 9, 14, 23, 41, 67)]
        phi = np.radians(np.arange(-180, 180, .5))
        way = np.stack([np.sin(phi), -np.cos(phi), 0 * phi], 1)
        skin = BVHTree.FromPolygons(rest.tolist(), tri.tolist())
        z = self.eye[2] + self.level(phi)
        out = []
        for w, k in zip(way, z):
            start = np.array([0, self.axis_y, k])
            hit = skin.ray_cast((start + w * .2).tolist(), (-w).tolist(), .2)[0]
            if hit:
                out.append(hit[:])
        self.edge = tree_of(np.array(out))
        self.skin = skin

    def knot(self, style):
        """Where tied hair meets: `gather` is sideways, away from the skull and above the eyes, in metres."""
        x, off, z = style['gather']
        z = self.eye[2] + z * self.scale
        back = self.skin.ray_cast((x, self.axis_y + .2, z), (0, -1, 0), .4)[0]
        return np.array([x, back[1] + off, z])

    def level(self, phi):
        d = np.degrees(np.abs((phi + np.pi) % (2 * np.pi) - np.pi))
        z = np.interp(d, *self.line)
        z = z + sum(a * np.sin(k * phi + p) for (p, k), a in zip(self.wander, (1.4, 1.2, 1., .8, .7, .6)))
        return z / 1000 * self.scale

    def to_rest(self, p):
        return (p - self.b) @ self.turn.T + self.a

    def to_world(self, p):
        return (p - self.a) @ self.turn + self.b

    def inside(self, r):
        """Signed distance from the hairline in metres, positive on the scalp."""
        phi = np.arctan2(r[:, 0], -(r[:, 1] - self.axis_y))
        above = r[:, 2] > self.eye[2] + self.level(phi)
        d = np.array([self.edge.find(p)[2] for p in r.tolist()])
        return np.where(above, d, -d)

    def scatter(self, per_cm2, rng, margin=.012):
        """Random points on the head at a given density. Returns world, rest, normal, distance inside."""
        t = self.tri
        w, r = self.world[t], self.rest[t]
        n = np.cross(w[:, 1] - w[:, 0], w[:, 2] - w[:, 0])
        area = np.linalg.norm(n, axis=1) / 2
        count = rng.poisson(area.sum() * 1e4 * per_cm2)
        k = rng.choice(len(t), count, p=area / area.sum())
        s, q = np.sqrt(rng.random(count)), rng.random(count)
        bary = np.stack([1 - s, s * (1 - q), s * q], 1)[:, :, None]
        world, rest = (w[k] * bary).sum(1), (r[k] * bary).sum(1)
        d = self.inside(rest)
        keep = d > -margin
        return world[keep], rest[keep], unit(n[k])[keep], d[keep]


def comb(head, rest, style):
    """Which way hair is combed at each scalp point, in the rest frame. Also the side of the parting."""
    part, crown = style['part'], np.array([style['part'] * .5, style['crown']])
    side = np.where(rest[:, 0] > part, 1., -1.)
    front = smooth(crown[1] - rest[:, 1], -.01, .03)
    across = np.stack([side * style['across'], np.full(len(rest), style['back']), 0 * side], 1)
    round_ = np.stack([rest[:, 0] - crown[0], rest[:, 1] - crown[1], 0 * side], 1)
    way = unit(across) * front[:, None] + unit(round_) * (1 - front[:, None])
    return unit(way), side * front


def grow(head, field, world, rest, normal, inside, style, rng, step=.006):
    """Integrate guide curves: leave the skin, follow the comb, then fall and collide."""
    n = len(world)
    way, side = comb(head, rest, style)
    lift = np.interp(inside, [0, .012, .05], np.radians([min(18, style['root_lift']), min(28, style['root_lift']), style['root_lift']]))[:, None]
    way = way + rng.normal(0, .10, way.shape)
    if 'sides' in style:
        # Below the crown short hair is combed down. Combed only backwards, it stands out at the nape.
        way = way - UP * 1.6 * smooth(head.eye[2] + .07 - rest[:, 2], 0, .05)[:, None]
    lane = way @ head.turn
    lane = unit(lane - normal * (lane * normal).sum(1, keepdims=True))
    v = unit(lane * np.cos(lift) + normal * np.sin(lift))
    length = style['length'] * (1 + rng.normal(0, .06, n)) * np.interp(inside, [0, .02], [.86, 1])
    if 'sides' in style:
        # Barbered: short round the ears and the nape, full length on top.
        length = length * np.interp(rest[:, 2] - head.eye[2], [-.03, .03, .075], [style['sides'] * .6, style['sides'], 1])
    steps = int(np.ceil(length.max() / step))
    p = world.copy()
    path = [p.copy()]
    outer, nearest, still = np.abs(side), np.full(n, 9.), np.zeros(n, bool)
    # Hair from the front half falls before the shoulder, the rest behind it.
    knot = head.knot(style) if 'gather' in style else None
    fall_to = np.where(rest[:, 1] < style['split'], -1.4, 1.4)
    for i in range(steps):
        arc = i * step
        if 'gather' in style:
            # Combed over the skull to one point and held there.
            r = head.to_rest(p)
            aim = knot - r
            left = np.linalg.norm(aim, axis=1)
            g = field.normal(p)
            way = unit(aim) @ head.turn
            way = unit(way - g * (way * g).sum(1, keepdims=True) * smooth(left, .025, .06)[:, None])
            v = unit(v * (1 - step / style['stiff']) + (way + .25 * lane * (1 - smooth(np.array(arc), 0, .05))) * step / style['stiff'])
            nearest = np.minimum(nearest, left)
            # Arrived, or already past the nearest point: stay where it is.
            still |= (left < .02) | ((left > nearest + .003) & (nearest < .06))
            go = (~still)[:, None]
            v = unit(v * smooth(left, 0, .07)[:, None] + unit(aim) @ head.turn * (1 - smooth(left, 0, .07))[:, None])
            p = p + v * step * go
            gap = .0012 + np.minimum(style['pile'] * arc, style['pile_max']) * smooth(left, .0, .05)
            # Tied hair is under tension. Without this it leaves the round skull and stands up in two puffs.
            over = np.maximum(field(p) - gap, 0) * smooth(left, .03, .07)
            p = p - field.normal(p) * (over * style['cling'])[:, None]
            p = np.where(go, field.push(p.copy(), gap), path[-1])
            path.append(p.copy())
            continue
        pull = smooth(np.array(arc), 0, style['fall'])
        target = lane * (1 - pull) * 1.3 + -UP * (.12 + 1.5 * pull)
        # Keep the face clear: in front of the temples, hair is drawn back and outwards.
        r = head.to_rest(p)
        phi = np.degrees(np.arctan2(np.abs(r[:, 0]), -(r[:, 1] - head.axis_y)))
        low = smooth(head.eye[2] + .05 - r[:, 2], 0, .02)
        shy = smooth(style['face'] - phi, 0, 14) * low * smooth(r[:, 2] - (head.eye[2] - .2), 0, .06)
        away = np.stack([np.sign(r[:, 0]) * .8, np.full(n, .9), 0 * shy], 1) @ head.turn
        target = target + away * (shy * 2.2)[:, None]
        # On a shoulder, hair slides to the chest or to the back instead of heaping up.
        d = field(p)
        rest_on = np.flatnonzero((d < .03) & (r[:, 2] < head.eye[2] - .12))
        if len(rest_on):
            g = field.normal(p[rest_on])
            flat = smooth(g[:, 2], .1, .5) * smooth(.03 - d[rest_on], 0, .02)
            slide = np.stack([-.35 * np.sign(r[rest_on, 0]), fall_to[rest_on], np.full(len(rest_on), -.6)], 1)
            slide = unit(slide - g * (slide * g).sum(1, keepdims=True))
            target[rest_on] = target[rest_on] * (1 - flat)[:, None] + slide * (3 * flat)[:, None]
        v = unit(v * (1 - step / style['stiff']) + unit(target) * step / style['stiff'])
        p = p + v * step
        # Hair lies on the hair below it, so the layer thickens with the distance covered.
        gap = .0012 + np.minimum(style['pile'] * arc, style['pile_max']) * (.75 + .25 * outer)
        d = field(p)
        if 'cling' in style:
            # Short hair is combed onto the skull. It would shoot off at a tangent otherwise.
            p = p - field.normal(p) * (np.maximum(d - gap, 0) * style['cling'])[:, None]
            d = field(p)
        near = d < gap
        if near.any():
            g = field.normal(p[near])
            p[near] += g * (gap if np.isscalar(gap) else gap[near] - d[near])[:, None]
            v[near] -= g * np.minimum((v[near] * g).sum(1), 0)[:, None]
            v = unit(v)
        path.append(p.copy())
    path = np.stack(path, 1)
    if 'gather' in style:
        # Each guide ends where it arrives, so no point is left over to drift behind the knot.
        run = np.linalg.norm(np.diff(path, axis=1), axis=2).cumsum(1)
        length = (1 + (run < run[:, -1:] - .002).sum(1)) * step
    # Same number of points on every guide, each at its own length.
    count = style['points']
    at = np.linspace(0, 1, count)[None] * (length / step)[:, None]
    at = np.minimum(at, steps)
    i = np.minimum(at.astype(int), steps - 1)
    f = (at - i)[..., None]
    k = np.arange(n)[:, None]
    return path[k, i] * (1 - f) + path[k, i + 1] * f, length, side


def sway(lines, length, size, wave, rng, start=.03, hold=False):
    """Smooth sideways drift: two sine waves per axis, in metres, that begin a little above the root."""
    n, count = lines.shape[:2]
    arc = np.linspace(0, 1, count)[None] * length[:, None]
    out = np.zeros_like(lines)
    for share in (.7, .45):
        k = 2 * np.pi / rng.uniform(wave[0], wave[1], (n, 1, 3)) * (1 if share == .7 else 2.1)
        out += share * np.sin(arc[..., None] * k + rng.uniform(0, 6.3, (n, 1, 3)))
    out -= out[:, :1]
    ramp = np.clip(arc / start, 0, 1) ** 1.3
    if hold:
        ramp = ramp * (1 - np.linspace(0, 1, count)[None] ** 3)
    size = np.broadcast_to(np.asarray(size, float).reshape(-1, 1, 1), (n, 1, 1))
    return lines + out * ramp[..., None] * size


def follow(roots, side, guides, groots, gside, k=3, meet=False):
    """Shape for each root from its nearest guides on the same side of the parting."""
    g = groots + np.outer(gside, [.06, 0, 0])
    r = roots + np.outer(side, [.06, 0, 0])
    tree = tree_of(g)
    hit = [tree.find_n(p, k) for p in r.tolist()]
    idx = np.array([[h[1] for h in q] for q in hit])
    w = 1 / (np.array([[h[2] for h in q] for q in hit]) + .0015) ** 2
    w /= w.sum(1, keepdims=True)
    shape = np.zeros((len(roots),) + guides.shape[1:], np.float32)
    for j in range(k):
        shape += w[:, j, None, None] * (guides[idx[:, j]] - guides[idx[:, j], :1])
    if meet:
        # Gathered hair: strands start apart and end together.
        t = np.linspace(0, 1, guides.shape[1])[None, :, None] ** 2
        shape += t * ((w[:, :, None] * guides[idx][:, :, 0]).sum(1) - roots)[:, None]
    return shape + roots[:, None], idx[:, 0]


def bundle(lines, roots, side, centres, croots, cside, factor, shape):
    """Draw each strand towards its nearest clump centre, more towards the tip."""
    tree = tree_of(croots + np.outer(cside, [.06, 0, 0]))
    to = np.array([tree.find(p)[1] for p in (roots + np.outer(side, [.06, 0, 0])).tolist()])
    t = np.linspace(0, 1, lines.shape[1])[None, :, None] ** shape
    return lines + (centres[to] - lines) * t * factor[to][:, None, None], to


SIDE_PART = dict(part=-.021, crown=-.012, across=.86, back=.42, root_lift=52, length=.40, fall=.075, stiff=.022, pile=.085,
                 pile_max=.014, face=66, points=44, split=-.055, density=226, radius=3.25e-5,
                 clumps=((.024, .55, .8, .014, (.11, .18)), (.008, .62, .7, .0065, (.06, .11)), (.0026, .66, .55, .0018, (.035, .07))),
                 frizz=.0006, stray=.035, baby=34)


def hair(head, field, skin, style=SIDE_PART, share=1., seed=5, zone=.010):
    """Return a list of (points, radius, per-strand tone) layers: main hair, strays and baby hair.

    share < 1 grows fewer, thicker strands with the same cover, for previews.
    """
    rng = np.random.default_rng(seed)
    gw, gr, gn, gd = head.scatter(6, rng, margin=0)
    guides, glen, gside = grow(head, field, gw, gr, gn, gd, style, rng)
    # Follicular units: one to four hairs leave the skin together. Density climbs over the transition zone.
    w, r, n, d = head.scatter(style['density'] / 2.2, rng)
    climb = smooth(d, -.0015, zone)
    keep = rng.random(len(d)) < climb
    w, r, n, d = w[keep], r[keep], n[keep], d[keep]
    many = 1 + (rng.random((len(d), 3)) < np.interp(d, [.002, .012], [.05, .4])[:, None]).sum(1)
    take = np.repeat(np.arange(len(d)), many)
    take = take[rng.random(len(take)) < share]
    w, r, n, d = w[take] + rng.normal(0, .00016, (len(take), 3)), r[take], n[take], d[take]
    _, side = comb(head, r, style)
    # At the parting a few hairs fall to the wrong side, which keeps the line of bare scalp narrow and uneven.
    side = np.where(rng.random(len(r)) < .5 * smooth(.0035 - np.abs(r[:, 0] - style['part']), 0, .003), -side, side)
    lines, _ = follow(w, side, guides, gw, gside, meet='gather' in style)
    length = np.interp(np.arange(len(w)), np.arange(len(w)), np.full(len(w), style['length']))
    tone = np.zeros(len(w))
    # Clump centres are strands of the head itself. Each level first follows the level above.
    levels, tied = [], 'gather' in style
    for spacing, factor, shape, size, wave in style['clumps']:
        cw, cr, cn, cd = head.scatter(1e-4 / spacing ** 2, rng, margin=0)
        _, cs = comb(head, cr, style)
        cl, _ = follow(cw, cs, guides, gw, gside, meet=tied)
        cl = sway(cl, np.full(len(cl), style['length']), size * rng.uniform(.5, 1.4, len(cl)), wave, rng, hold=tied)
        ctone = rng.normal(0, 1, len(cl))
        if levels:
            up = levels[-1]
            cl, to = bundle(cl, cw, cs, up[0], up[1], up[2], up[3], up[4])
            ctone = .6 * ctone + .6 * up[5][to]
        levels.append((cl, cw, cs, np.clip(factor * rng.uniform(.45, 1.45, len(cl)), 0, .96), shape, ctone))
    last = levels[-1]
    # No strays from the first 15 mm: they would hang down the forehead as parallel lines.
    free = rng.random(len(w)) < style['stray'] * smooth(d, .015, .03)
    firm = last[3].copy()
    held, to = bundle(lines, w, side, last[0], last[1], last[2], firm, last[4])
    tone += .55 * last[5][to] + rng.normal(0, .7, len(w))
    held = sway(held, length, style['frizz'] * rng.lognormal(0, .5, len(w)), (.012, .035), rng, start=.02, hold=tied)
    loose = sway(lines[free], length[free], rng.uniform(.002, .010, free.sum()), (.05, .16), rng, start=.05, hold=tied)
    # Strays also stand off the head.
    t = np.linspace(0, 1, lines.shape[1])
    off = field.normal(loose.reshape(-1, 3)).reshape(loose.shape)
    loose += off * (np.sin(np.clip(t * 2.4, 0, np.pi))[None, :, None] * rng.uniform(0, .010, (len(loose), 1, 1)))
    held[free] = loose
    # Uneven ends. A cut end is blunt, but the ends do not line up.
    end = np.where(free, rng.uniform(.25, 1, len(w)), 1 - .28 * rng.random(len(w)) ** 2.2)
    if tied:
        end[:] = 1
    # Behind the edge some hairs are new growth and stop short.
    young = rng.random(len(w)) > np.interp(d, [0, .004, .014, .03], [.35, .7, .95, .985])
    end[young] = rng.uniform(.04, .3, young.sum()) * np.interp(d[young], [0, .02], [.35, 1])
    held = cut(held, end)
    held = field.push(held.reshape(-1, 3), .0006).reshape(held.shape)
    held[:, 0] = w - n * .0006
    for i in range(1, 6):
        held[:, i] = skin.push(held[:, i], .00025 * i)
    width = style['radius'] / share ** .8 * rng.lognormal(0, .16, len(w)) * np.interp(d, [-.001, .004, .012], [.55, .78, 1])
    taper = np.where(young[:, None], np.linspace(1, .12, held.shape[1])[None], np.interp(np.linspace(0, 1, held.shape[1]), [0, .85, 1], [1, .9, .55])[None])
    layers = [('Main', held, width[:, None] * taper, tone)]
    # Baby hair: fine, short, loosely combed, on and in front of the edge.
    w, r, n, d = head.scatter(style['baby'], rng, margin=.006)
    keep = rng.random(len(d)) < smooth(d, -.006, .001) * (1 - smooth(d, .008, .016))
    w, r, n, d = w[keep], r[keep], n[keep], d[keep]
    layers.append(('Baby',) + fine(head, skin, w, r, n, style, rng, share, d))
    return [clear_face(head, field, *layer) for layer in layers]


def clear_face(head, field, name, lines, width, tone, wide=.048, past=.010, close=.012):
    """Drop strands that lie on the middle of the forehead or on the front of the neck."""
    flat = lines.reshape(-1, 3)
    r = head.to_rest(flat).reshape(lines.shape)
    near = field(flat).reshape(lines.shape[:2]) < close
    out = head.inside(r.reshape(-1, 3)).reshape(lines.shape[:2]) < -past
    z = r[..., 2] - head.eye[2]
    x = np.abs(r[..., 0])
    face = near & out & (x < wide * head.scale) & (z > -.02) & (r[..., 1] < -.03)
    neck = near & (x < .062 * head.scale) & (z < -.10) & (r[..., 1] < .02)
    keep = ~(face | neck).any(1)
    return name, lines[keep], width[keep], tone[keep]


def cut(lines, end):
    """Shorten each strand to a share of its length, keeping the number of points."""
    count = lines.shape[1]
    at = np.linspace(0, 1, count)[None] * end[:, None] * (count - 1)
    i = np.minimum(at.astype(int), count - 2)
    f = (at - i)[..., None]
    k = np.arange(len(lines))[:, None]
    return (lines[k, i] * (1 - f) + lines[k, i + 1] * f).astype(np.float32)


def fine(head, field, w, r, n, style, rng, share, d, points=14):
    """Short curved hairs that stay close to the skin."""
    way, _ = comb(head, r, style)
    way = way @ head.turn
    turn = rng.normal(0, np.radians(24), len(w))
    way = unit(way - n * (way * n).sum(1, keepdims=True))
    v = unit(way * np.cos(turn)[:, None] + np.cross(n, way) * np.sin(turn)[:, None] + n * rng.uniform(.15, .6, len(w))[:, None])
    length = np.clip(rng.lognormal(np.log(.013), .45, len(w)), .004, .030) * np.interp(d, [-.006, .004], [.5, 1.2])
    bend = rng.normal(0, 14, len(w))
    step = (length / (points - 1))[:, None]
    p, path = w - n * .0004, []
    lift = rng.uniform(.0004, .004, len(w))
    for i in range(points):
        path.append(p.copy())
        t = i / (points - 1)
        v = unit(v + np.cross(field.normal(p), v) * bend[:, None] * step - UP * .1 * step / .02)
        p = field.push(p + v * step, .0003 + lift * t)
    lines = np.stack(path, 1).astype(np.float32)
    width = rng.uniform(1.0e-5, 1.9e-5, len(w)) / share ** .5
    return lines, width[:, None] * np.linspace(1, .1, points)[None], rng.normal(-.9, .8, len(w))


def brows(head, field, card, rng=None, count=800, radius=4.0e-5, texture=None):
    """Strands on the painted card's own shape. The picture becomes the density map."""
    rng = rng or np.random.default_rng(8)
    tri, uv = person.triangles(card)
    image = next(n.image for n in card.material_slots[0].material.node_tree.nodes if n.type == 'TEX_IMAGE')
    wide, high = image.size
    a = np.empty(wide * high * 4, np.float32)
    image.pixels.foreach_get(a)
    a = a.reshape(high, wide, 4)[..., 3]
    skin = tree = None
    out = []
    rest = head.to_rest(tri.reshape(-1, 3)).reshape(tri.shape)
    for hand in (-1, 1):
        mine = np.sign(rest[:, :, 0].mean(1)) == hand
        t, u, w = rest[mine], uv[mine], tri[mine]
        area = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1)
        k = rng.choice(len(t), 60000, p=area / area.sum())
        s, q = np.sqrt(rng.random(60000)), rng.random(60000)
        b = np.stack([1 - s, s * (1 - q), s * q], 1)[:, :, None]
        p, c = (t[k] * b).sum(1), (u[k] * b).sum(1)
        alpha = a[(c[:, 1] * (high - 1)).astype(int), (c[:, 0] * (wide - 1)).astype(int)]
        solid = alpha > .25
        # Arc length from the inner end outwards, and the height across the brow.
        x = np.abs(p[:, 0])
        lo, hi = np.percentile(x[solid], (.3, 99.7))
        along = np.clip((x - lo) / (hi - lo), 0, 1)
        grid = np.linspace(0, 1, 25)
        band = np.clip((along * 24).round().astype(int), 0, 24)
        mid = np.array([p[solid & (band == i), 2].mean() for i in range(25)])
        half = np.array([np.ptp(np.percentile(p[solid & (band == i), 2], (4, 96))) / 2 for i in range(25)])
        mid, half = (np.convolve(np.pad(v, 2, 'edge'), np.ones(5) / 5, 'valid') for v in (mid, half))
        centre, reach = np.interp(along, grid, mid), np.interp(along, grid, half)
        across = np.clip((p[:, 2] - centre) / reach, -1.6, 1.6)
        slope = np.interp(along, grid, np.gradient(mid, (hi - lo) / 24))
        # Thinner at the inner end, a soft fringe outside the painted edge.
        chance = np.where(solid, .35 + .65 * alpha, .10 * smooth(1.6 - np.abs(across), 0, .6)) * np.interp(along, [0, .06, .22, .85, 1], [.25, .55, 1, .9, .5])
        pick = np.flatnonzero(rng.random(len(p)) < chance)
        pick = rng.permutation(pick)[:count]
        s, v_, sl = along[pick], across[pick], slope[pick]
        # Inner hairs stand up, middle hairs lean outwards, upper and lower rows meet at the ridge.
        lean = np.interp(s, [0, .08, .2, .4, .7, 1], [82, 66, 42, 24, 9, 0]) - v_ * np.interp(s, [0, .2, .5, 1], [4, 14, 22, 10])
        lean = np.radians(lean + rng.normal(0, 8, len(pick)) + 6 * np.sin(s * 40 + rng.uniform(0, 6)))
        tangent = unit(np.stack([np.full(len(pick), float(hand)), 0 * s, sl], 1))
        way = tangent * np.cos(lean)[:, None] + UP * np.sin(lean)[:, None]
        way = way @ head.turn
        spot = head.to_world(p[pick])
        spot = spot - field.normal(spot) * field(spot)[:, None]
        length = np.interp(s, [0, .15, .5, .8, 1], [.0058, .0078, .0092, .008, .0055]) * rng.uniform(.62, 1.12, len(pick))
        thick = radius * np.interp(s, [0, .2, .8, 1], [.85, 1, .95, .7]) * rng.lognormal(0, .18, len(pick))
        soft = np.abs(v_) > 1.05
        thick[soft] *= .5
        length[soft] *= .65
        out.append(short(field, spot, way, length, thick, rng, curl=np.radians(28) * -np.sign(v_ + .2) * .6))
    lines, widths = (np.concatenate([o[i] for o in out]) for i in (0, 1))
    return lines, widths, rng.normal(0, 1, len(lines))


def short(field, spot, way, length, thick, rng, points=9, curl=0, rise=.45, gap=.00035):
    """One short hair per spot: rises from the skin, then lies down along it."""
    n = field.normal(spot)
    way = unit(way - n * (way * n).sum(1, keepdims=True))
    v = unit(way + n * (rise * rng.uniform(.5, 1.5, len(spot)))[:, None])
    step = (length / (points - 1))[:, None]
    p, path = spot - n * .0003, []
    for i in range(points):
        path.append(p.copy())
        n = field.normal(p)
        lie = unit(v - n * (v * n).sum(1, keepdims=True))
        side = np.cross(n, lie)
        v = unit(v * .72 + (lie + side * (curl / points if np.isscalar(curl) else (curl / points)[:, None])) * .28)
        p = field.push(p + v * step, gap * min(i, 2) / 2)
    shape = np.interp(np.linspace(0, 1, points), [0, .15, .55, 1], [.8, 1, .78, .06])
    return np.stack(path, 1).astype(np.float32), thick[:, None] * shape[None]


def lashes(card, rng=None, upper=150, lower=80, radius=5.0e-5):
    """Read the lid line and the lash direction from the card, then grow single tapered lashes."""
    rng = rng or np.random.default_rng(4)
    tri, uv = person.triangles(card)
    ids = groom.islands(uv)
    image = next(n.image for n in card.material_slots[0].material.node_tree.nodes if n.type == 'TEX_IMAGE')
    wide, high = image.size
    a = np.empty(wide * high * 4, np.float32)
    image.pixels.foreach_get(a)
    a = a.reshape(high, wide, 4)[..., 3]
    out = []
    mids = {k: tri[ids == k][:, :, 2].mean() for k in np.unique(ids)}
    centre = np.mean(list(mids.values()))
    for k in np.unique(ids):
        t, u = tri[ids == k], uv[ids == k]
        grid = groom.unwrap(t, u, 200, 90)
        lo, span = u.min((0, 1)), np.ptp(u, axis=(0, 1))
        is_up = u[:, :, 0].max() < .8
        px = ((lo[0] + span[0] * np.arange(200) / 199) * (wide - 1)).astype(int)
        py = ((lo[1] + span[1] * np.arange(90) / 89) * (high - 1)).astype(int)
        ink = a[np.ix_(py, px)].T > .4
        ink &= np.isfinite(grid[..., 0])
        cols = np.flatnonzero(ink.any(1))
        base = np.array([np.flatnonzero(ink[c])[0 if is_up else -1] for c in cols])
        # A smooth lid line through the painted roots.
        fit = np.polyfit(cols, base, 5)
        n = upper if is_up else lower
        at = rng.uniform(cols.min() + 2, cols.max() - 4, n)
        share = (at - cols.min()) / np.ptp(cols)
        # The card is laid out left to right from the inner corner for one eye and mirrored in space.
        inner = np.abs(grid[cols.min() + 3][np.isfinite(grid[cols.min() + 3][:, 0])][:, 0]).mean()
        outer = np.abs(grid[cols.max() - 3][np.isfinite(grid[cols.max() - 3][:, 0])][:, 0]).mean()
        grp = np.round(at / 7) * 7
        fill = np.isfinite(grid[..., 0])
        for c, s, g in zip(at, share, grp):
            c0 = int(np.clip(c, 0, 199))
            rows = np.flatnonzero(fill[c0])
            if len(rows) < 12:
                continue
            base = int(np.clip(round(np.polyval(fit, c)), rows[0], rows[-1]))
            far = int(np.clip(base + (14 if is_up else -14), rows[0], rows[-1]))
            p = grid[c0, base].copy()
            c1 = int(np.clip(c0 + np.interp(s, [0, .5, 1], [-5, 3, 16]) + (g - c) * .8 + rng.normal(0, 2), 0, 199))
            ahead = grid[c1, far] if fill[c1, far] else grid[c0, far]
            v = unit(ahead - p)
            # Upper lashes are 7 to 10 mm and sweep up. Lower ones are 4 to 6 mm and nearly straight.
            size = (np.interp(s, [0, .3, .75, 1], [.0062, .0086, .0098, .0078]) if is_up else np.interp(s, [0, .5, 1], [.0038, .0055, .0060])) * rng.uniform(.65, 1.08)
            turn = rng.uniform(1.2, 1.9) if is_up else rng.uniform(.1, .5)
            line = [p - v * .0003]
            for q in range(8):
                p = p + v * size / 8
                v = unit(v + UP * turn / 8 * (.4 + q / 6))
                line.append(p.copy())
            out.append(line)
    lines = np.array(out, np.float32)
    shape = np.interp(np.linspace(0, 1, 9), [0, .2, .6, 1], [.9, 1, .75, .06])
    return lines, (radius * rng.lognormal(0, .15, len(lines)))[:, None] * shape[None], rng.normal(0, 1, len(lines))


def curves(name, lines, widths, tone, material):
    """Write the arrays to one hair-curves object. tone becomes a per-strand attribute for the shader."""
    data = bpy.data.hair_curves.new(name)
    data.add_curves([lines.shape[1]] * len(lines))
    data.position_data.foreach_set('vector', lines.astype(np.float32).ravel())
    r = data.attributes.get('radius') or data.attributes.new('radius', 'FLOAT', 'POINT')
    r.data.foreach_set('value', widths.astype(np.float32).ravel())
    t = data.attributes.new('tone', 'FLOAT', 'CURVE')
    t.data.foreach_set('value', tone.astype(np.float32))
    obj = bpy.data.objects.new(name, data)
    bpy.context.scene.collection.objects.link(obj)
    data.materials.append(material)
    return obj


def pigment(name, melanin, redness, spread=.055, tips=-.05, roughness=.3, radial=.35):
    """Principled Hair (Chiang) by melanin. Clump and strand tone vary it, and the ends are a little lighter."""
    mat = bpy.data.materials.new(name)
    mat.use_nodes = True
    t = mat.node_tree
    t.nodes.clear()
    out, b = t.nodes.new('ShaderNodeOutputMaterial'), t.nodes.new('ShaderNodeBsdfHairPrincipled')
    b.model, b.parametrization = 'CHIANG', 'MELANIN'
    for k, v in {'Melanin Redness': redness, 'Roughness': roughness, 'Radial Roughness': radial, 'IOR': 1.55,
                 'Offset': np.radians(2.5), 'Random Color': .1, 'Random Roughness': .25}.items():
        b.inputs[k].default_value = v
    tone, info = t.nodes.new('ShaderNodeAttribute'), t.nodes.new('ShaderNodeHairInfo')
    tone.attribute_name = 'tone'
    one, two = t.nodes.new('ShaderNodeMath'), t.nodes.new('ShaderNodeMath')
    for n in (one, two):
        n.operation = 'MULTIPLY_ADD'
    one.inputs[1].default_value, one.inputs[2].default_value = spread, melanin
    t.links.new(tone.outputs['Fac'], one.inputs[0])
    two.inputs[1].default_value = tips
    t.links.new(info.outputs['Intercept'], two.inputs[0])
    t.links.new(one.outputs[0], two.inputs[2])
    top = t.nodes.new('ShaderNodeClamp')
    top.inputs['Min'].default_value, top.inputs['Max'].default_value = .012, 1
    t.links.new(two.outputs[0], top.inputs[0])
    t.links.new(top.outputs[0], b.inputs['Melanin'])
    t.links.new(b.outputs[0], out.inputs[0])
    return mat


def shade_scalp(head, body, colour=(.52, .46, .42), depth=.55):
    """Darken the skin under the hair, fading out across the hairline, as cut follicles do."""
    arm = [m for m in body.modifiers if m.type in ('ARMATURE', 'MASK', 'DISPLACE', 'SUBSURF')]
    seen = [m.show_viewport for m in arm]
    for m in arm:
        m.show_viewport = False
    bpy.context.view_layer.update()
    rest = person.points(body) - head.ahead
    for m, s in zip(arm, seen):
        m.show_viewport = s
    bpy.context.view_layer.update()
    value = np.zeros(len(rest), np.float32)
    near = rest[:, 2] > head.eye[2] - .1
    value[near] = smooth(head.inside(rest[near]), -.002, .014)
    a = body.data.attributes.get('haired') or body.data.attributes.new('haired', 'FLOAT', 'POINT')
    a.data.foreach_set('value', value)
    done = set()
    for slot in body.material_slots:
        for g in [n for n in slot.material.node_tree.nodes if n.type == 'GROUP' and 'SSS strength' in n.inputs]:
            t = g.node_tree
            if t.name in done:
                continue
            done.add(t.name)
            bsdf = next(n for n in t.nodes if n.type == 'BSDF_PRINCIPLED')
            base = bsdf.inputs['Base Color'].links[0].from_socket
            at, m, k = t.nodes.new('ShaderNodeAttribute'), t.nodes.new('ShaderNodeMixRGB'), t.nodes.new('ShaderNodeMath')
            at.attribute_name = 'haired'
            k.operation = 'MULTIPLY'
            k.inputs[1].default_value = depth
            t.links.new(at.outputs['Fac'], k.inputs[0])
            m.blend_type = 'MULTIPLY'
            t.links.new(k.outputs[0], m.inputs['Fac'])
            t.links.new(base, m.inputs['Color1'])
            m.inputs['Color2'].default_value = (*colour, 1)
            t.links.new(m.outputs[0], bsdf.inputs['Base Color'])


WAVES = dict(SIDE_PART, clumps=((.024, .55, .8, .024, (.09, .15)), (.008, .62, .7, .009, (.05, .09)),
                                (.0026, .66, .55, .0025, (.03, .06))), frizz=.0009)
KNOT = dict(SIDE_PART, gather=(0, .008, .012), part=0., across=.8, back=.6, length=.26, pile=.05, pile_max=.008, cling=.5,
            root_lift=22, stray=.02)


def under_hat(lines, hat, gap=.004):
    """Press hair inside a hat. The hat is read once as a radius map round its own centre."""
    at = person.points(hat)
    centre = np.array([at[:, 0].mean(), at[:, 1].mean(), at[:, 2].min() + .02])
    tree = person.surface(hat)
    rows, cols = 91, 180
    far = np.full((rows, cols), 9.)
    for i in range(rows):
        for j in range(cols):
            a, b = np.pi * i / (rows - 1), 2 * np.pi * j / cols
            hit = tree.ray_cast(centre.tolist(), (np.sin(a) * np.cos(b), np.sin(a) * np.sin(b), np.cos(a)), .4)
            if hit[0] is not None:
                far[i, j] = hit[3]
    way = lines - centre
    d = np.linalg.norm(way, axis=-1)
    i = np.arccos(np.clip(way[..., 2] / np.maximum(d, 1e-6), -1, 1)) / np.pi * (rows - 1)
    j = (np.arctan2(way[..., 1], way[..., 0]) % (2 * np.pi)) / (2 * np.pi) * cols
    room = far[i.round().astype(int).clip(0, rows - 1), j.round().astype(int) % cols] - gap
    scale = np.where(d > room, room / np.maximum(d, 1e-6), 1)
    # Ease in over neighbouring points, or the strand would show a step at the brim.
    for _ in range(3):
        scale[:, 1:-1] = np.minimum(scale[:, 1:-1], (scale[:, :-2] + scale[:, 2:]) / 2)
    return (centre + way * scale[..., None]).astype(np.float32)


def bun(head, field, style, share, rng, wide=.034, strands=9000):
    """A coiled knot at the gather point."""
    at = head.knot(style) - [0, .008, 0]
    n = int(strands * max(share, .3))
    turns, points = 1.6, 60
    t = np.linspace(0, 1, points)[None]
    lane = rng.integers(0, 14, n)
    base = lane / 14 * 2 * np.pi
    ang = base[:, None] + t * turns * 2 * np.pi
    ring = wide * (.42 + .5 * ((lane % 7) / 6))[:, None] + rng.normal(0, .0028, (n, 1))
    ring = ring * (1 + .06 * np.sin(ang * 3 + lane[:, None])) * np.interp(t, [0, .08, .92, 1], [.55, 1, 1, .5])
    lift = np.sqrt(np.clip(1 - (ring / (wide * 1.1)) ** 2, 0, 1)) * wide * .85 + rng.normal(0, .0022, (n, 1)) + .004 * np.sin(ang * 2 + lane[:, None] * 2)
    p = np.stack([ring * np.cos(ang), lift, ring * np.sin(ang)], -1) + at
    p = sway(p, np.full(n, .25), .0012 * rng.uniform(.3, 1.6, n), (.03, .08), rng)
    return head.to_world(p.reshape(-1, 3)).reshape(p.shape).astype(np.float32), rng.normal(0, 1, n) * .5 + lane % 3 * .4


# Hair that is cut short follows the same roots and parting but stands up a little and ends early.
SHORT = dict(SIDE_PART, length=.055, sides=.3, cling=.35, fall=.5, root_lift=30, stiff=.02, pile=.18, pile_max=.007, part=-.034,
             across=.6, back=.8, clumps=((.014, .3, .8, .004, (.05, .09)), (.006, .45, .7, .002, (.03, .06)), (.0022, .5, .55, .0008, (.02, .04))),
             frizz=.0006, stray=.03, baby=20)
STYLES = dict(knot=KNOT, waves=WAVES, loose=SIDE_PART, short=SHORT)


def dress(parts, style='knot', melanin=.42, redness=.85, share=1., male=False, seed=5, grey=0, hat=None, **changes):
    """Give a built figure scalp hair, brows and lashes, and hide the painted cards. Call it after posing.

    melanin: about .1 blond, .4 light brown or red with redness .85, .7 brown, .95 black.
    grey: the share of white strands. Grey hair is a mix of white and dark ones. Low melanin alone turns out blond.
    share: 1 for a portrait, .3 for a preview or a small figure. Fewer strands are made thicker.
    """
    body, eyes = parts['body'], parts['eyes']
    style = {**STYLES[style], **changes}
    head = Head(body, eyes, MALE if male else FEMALE)
    c = head.to_world(np.array([[0, -.05, head.eye[2]]]))[0]
    # Long hair must rest on the outfit. Tied and short hair never reaches it, and an open collar would push it away.
    loose = 'gather' not in style and 'sides' not in style
    cloth = [o for o in parts['clothes'] if loose and o is not hat and person.points(o)[:, 2].max() > c[2] - .42]
    field = Field([body, *cloth], [c[0] - .26, c[1] - .22, c[2] - .42], [c[0] + .26, c[1] + .26, c[2] + .16], .006)
    skin = Skin(body)
    dye = pigment(body.name + ' hair', melanin, redness)
    soft = pigment(body.name + ' baby hair', melanin * .75, redness)
    grown = [(*layer, soft if layer[0] == 'Baby' else dye) for layer in hair(head, field, skin, style, share, seed)]
    if 'gather' in style:
        lines, tone = bun(head, field, style, share, np.random.default_rng(3))
        grown.append(('Knot', lines, np.full(lines.shape[:2], style['radius'] / share ** .8), tone, dye))
    if hat:
        grown = [(name, under_hat(lines, hat), *rest) for name, lines, *rest in grown]
    if grey:
        rng = np.random.default_rng(seed + 1)
        # A white strand has no pigment. The shader clamps a very low tone to that.
        grown = [(name, lines, width, np.where(rng.random(len(tone)) < grey, -99, tone), dye) for name, lines, width, tone, dye in grown]
        melanin *= 1 - .7 * grey
    shade_scalp(head, body, depth=.45 + .5 * min(melanin, 1))
    grown.append(('Brows', *brows(head, skin, parts['eyebrows']), pigment(body.name + ' brow', min(melanin + .3, .95), redness * .8)))
    grown.append(('Lashes', *lashes(parts['eyelashes']), pigment(body.name + ' lash', .9, .5)))
    for card in ('eyebrows', 'eyelashes', 'hair'):
        if parts.get(card):
            parts[card].hide_render = True
    made = [groom.follow(curves(f'{body.name} {name}', *layer), parts['rig']) for name, *layer in grown]
    parts['strands'] = sum(len(layer[1]) for layer in grown)
    return made
