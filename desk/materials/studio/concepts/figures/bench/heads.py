"""Give an MPFB figure the head of one individual, drawn from Google's GNM Head model.

MakeHuman's face sliders move one averaged face, so its people look alike. GNM learned head shape
from scans of many people. Random numbers give a new, plausible head that belongs to no real person.
heads.npz is our own map between the two meshes. The GNM files are fetched by setup, Apache-2.0.
Metres, Z up, the face looks to -Y.
"""
import gzip

import numpy as np

from .setup import CAST, HERE, HOME

NUMBERS = 173  # 170 for the head, 3 for the eyeballs
EYE_RADIUS = .0158  # of MPFB's own eyeball
_cache = {}


def _smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def _rigid(a, b, w):
    """Turn and shift that carry points a onto b."""
    ca, cb = w @ a / w.sum(), w @ b / w.sum()
    u, _, v = np.linalg.svd((a - ca).T @ ((b - cb) * w[:, None]))
    turn = v.T @ np.diag([1, 1, np.sign(np.linalg.det(v.T @ u.T))]) @ u.T
    return turn, cb - turn @ ca


def _model():
    """GNM's average head and its shapes, moved onto the head vertices of the MPFB mesh."""
    if 'model' in _cache:
        return _cache['model']
    link = dict(np.load(HERE / 'heads.npz'))
    raw = np.load(CAST / 'gnm' / 'gnm_head.npz', allow_pickle=False)
    names, groups = list(raw['vertex_group_names']), raw['vertex_groups'] > 0

    def turned(a):
        return np.stack([a[..., 0], -a[..., 2], a[..., 1]], -1) @ link['turn'].T
    mean = turned(raw['template_vertex_positions'].astype(float)) + link['shift']
    basis = turned(raw['vertex_identity_basis'][:NUMBERS]).astype(np.float32)
    follow, weight = link['follow'].astype(int), link['weight']
    eyes = []
    for side in ('left_eye', 'right_eye'):
        ball = groups[names.index(side)]
        p = mean[ball & groups[names.index('scleras')]]
        s = np.linalg.lstsq(np.c_[2 * p, np.ones(len(p))], (p ** 2).sum(1), rcond=None)[0]
        eyes.append((s[:3], np.sqrt(s[3] + s[:3] @ s[:3]), basis[:, ball].mean(1)))
    link.update(mean=np.einsum('vk,vki->vi', weight, mean[follow]) + link['offset'],
                basis=np.einsum('vk,nvki->nvi', weight, basis[:, follow]),
                eye=np.array([e[0] for e in eyes]), radius=np.array([e[1] for e in eyes]),
                eye_basis=np.array([e[2] for e in eyes]), ids=link['ids'].astype(int))
    _cache['model'] = link
    return link


def _sampler():
    """Google's small network: 64 random numbers and two labels in, 253 shape numbers out."""
    if 'axes' in _cache:
        return _cache['axes']
    net = np.load(CAST / 'gnm' / 'identity_decoder_model.npz', allow_pickle=False)
    layers = [(net[f'kernel_{i}'], net[f'bias_{i}'], str(a)) for i, a in enumerate(net['activations'])]
    rng = np.random.default_rng(0)
    mean, spread = {}, 0
    for sex in (0, 1):
        for group in range(4):
            x = np.zeros((400, 70))
            x[:, :64], x[:, 64 + sex], x[:, 66 + group] = rng.normal(size=(400, 64)), 1, 1
            for k, b, act in layers:
                x = x @ k + b
                x = np.maximum(x, 0) if act == 'relu' else x
            mean[sex, group] = x[:, :NUMBERS].mean(0)
            spread = spread + np.cov(x[:, :NUMBERS].T) / 8
    spread += np.eye(NUMBERS) * np.trace(spread) / NUMBERS * .15
    ways = [np.mean([mean[1, g] - mean[0, g] for g in range(4)], 0)]
    middle = np.mean(list(mean.values()), 0)
    ways += [np.mean([mean[s, g] for s in (0, 1)], 0) - middle for g in range(3)]
    _cache['axes'] = mean, np.linalg.solve(spread, np.array(ways).T)
    return _cache['axes']


def numbers(sex, group, seed, spread=.85):
    """Shape numbers for one person, and a second set for the difference between left and right.

    sex is 0 for a woman and 1 for a man. group is the model's own label: 0 Middle Eastern, 1 Asian,
    2 White, 3 Black. Its sampler stays close to the average, so the person is drawn wider and only
    the part that would change those two labels is taken out.
    """
    mean, axes = _sampler()
    rng = np.random.default_rng(seed)
    x = np.r_[rng.normal(size=170).clip(-2.2, 2.2), 0, 0, 0] * spread
    x -= axes @ np.linalg.lstsq(axes, x, rcond=None)[0]
    return mean[sex, group] + x, np.r_[rng.normal(size=170), 0, 0, 0]


def _normals(at, quads):
    n = np.cross(at[quads[:, 2]] - at[quads[:, 0]], at[quads[:, 3]] - at[quads[:, 1]])
    out = np.zeros_like(at)
    for i in range(4):
        np.add.at(out, quads[:, i], n)
    return out / (np.linalg.norm(out, axis=1)[:, None] + 1e-12)


def _build(b, uneven=None):
    m = _model()
    at, eye = m['mean'] + np.tensordot(b, m['basis'], 1), m['eye'] + np.einsum('k,skj->sj', b, m['eye_basis'])
    if uneven is not None:
        # The left half is one person and the right half a slightly different one.
        side = 2 * _smooth(m['mean'][:, 0], -.03, .03) - 1
        at = at + np.tensordot(uneven, m['basis'], 1) * side[:, None]
        eye = eye + np.einsum('k,skj->sj', uneven, m['eye_basis']) * [[1], [-1]]
    return at, eye


def unevenness(at, mirror, quads, face):
    """Millimetres between a face and its own mirror image after a best fit, along the surface."""
    a, b = at[face], (at[mirror] * [-1, 1, 1])[face]
    turn, shift = _rigid(b, a, np.ones(len(a)))
    return float(np.sqrt((((b @ turn.T + shift - a) * _normals(at, quads)[face]).sum(1) ** 2).mean()) * 1e3)


def _open_eyes(at, eye, above=.0035, below=.0055, reach=.0065):
    """GNM's people look slightly down, so both lids hang too low. Turn each lid about its eyeball
    until an 11.7 mm iris is cut by the upper lid and just meets the lower one."""
    m, at = _model(), at.copy()
    upper, share = m['lid_upper'], m['lid_share']
    for s, side in enumerate(('lid_left', 'lid_right')):
        rim = at[m[side].astype(int)]
        middle = share > .97
        lift, drop = ((goal - (rim[part & middle][:, 2] - eye[s, 2]).mean()) / .0149
                      for part, goal in ((upper, above), (~upper, -below)))
        near = np.flatnonzero(np.linalg.norm(at - eye[s], axis=1) < .045)
        d = np.linalg.norm(at[near][:, None] - rim[None], axis=2)
        w = np.exp(-(d / .004) ** 2) + 1e-30
        angle = (w / w.sum(1)[:, None]) @ (np.where(upper, lift, drop) * share) * np.exp(-(d.min(1) / reach) ** 2 / 2)
        q, c, k = at[near] - eye[s], np.cos(angle), np.sin(angle)
        at[near] = eye[s] + np.stack([q[:, 0], q[:, 1] * c + q[:, 2] * k, q[:, 2] * c - q[:, 1] * k], 1)
    return at


def shape(body):
    """The mixed base mesh, the plain one, and the vertex groups MPFB fits helpers by."""
    keys = body.data.shape_keys.key_blocks
    a = np.empty(len(body.data.vertices) * 3, np.float32)
    keys[0].data.foreach_get('co', a)
    base = a.astype(float)
    mixed = base.copy()
    for k in keys[1:]:
        k.data.foreach_get('co', a)
        mixed += k.value * (a - base)
    names, groups = {g.index: g.name for g in body.vertex_groups}, {}
    for v in body.data.vertices:
        for g in v.groups:
            if g.weight > 0:
                groups.setdefault(names[g.group], []).append(v.index)
    return mixed.reshape(-1, 3), base.reshape(-1, 3), {k: np.array(v) for k, v in groups.items()}


def fit(body, sex=0, group=2, seed=1, spread=.85, uneven_mm=.8, fine=1., young=None):
    """Offsets that turn the body's own head into the drawn one, and what was measured on the way.

    uneven_mm: healthy adults measure 0.79 (SD 0.17), https://doi.org/10.3390/diagnostics14222573.
    young: the same body's vertices at age .5. GNM has no age, so MPFB's own ageing is added on top.
    """
    m = _model()
    ids, (mixed, base, groups) = m['ids'], shape(body)
    own, mean = mixed[ids], m['mean']
    place = np.full(len(base), -1)
    place[ids] = np.arange(len(ids))
    quads = np.array([p.vertices[:] for p in body.data.polygons if len(p.vertices) == 4])
    quads = place[quads]
    quads = quads[(quads >= 0).all(1)]
    spot = {tuple(p): i for i, p in enumerate(np.round(base[ids] * 1e5).astype(int).tolist())}
    mirror = np.array([spot[-x, y, z] for x, y, z in np.round(base[ids] * 1e5).astype(int).tolist()])
    face = (mean[:, 1] < -.055) & (mean[:, 2] > 1.445) & (mean[:, 2] < 1.62)
    b, u = numbers(sex, group, seed, spread)
    low, high = 0., 6.
    for _ in range(18):
        gain = (low + high) / 2
        low, high = (gain, high) if unevenness(_build(b, u * gain)[0], mirror, quads, face) < uneven_mm else (low, gain)
    at, eye = _build(b, u * gain)
    # GNM is soft at the lips and the upper lid. This layer comes from Blender's CC0 base heads.
    at = at + m['fine_male' if sex else 'fine_female'].astype(float) / 1e3 * fine
    facts = dict(uneven_mm=round(unevenness(at, mirror, quads, face), 2))
    # Seat it on this body's own head. Both are in real metres, so nothing is scaled.
    hold = _smooth(own[:, 2], mixed[groups['joint-neck']][:, 2].mean() + .05, mixed[groups['joint-head']][:, 2].mean()) + 1e-6
    turn, shift = _rigid(mean, own, hold)
    at, eye = at @ turn.T + shift, eye @ turn.T + shift
    if young is not None:
        t, s = _rigid(young[ids], own, hold)
        at = at + own - (young[ids] @ t.T + s)
    at = _open_eyes(at, eye)
    # Fade into the neck along a plane that falls from the nape to the throat.
    jaw, nape, neck = own[place[787]], mixed[groups['joint-head']].mean(0), mixed[groups['joint-neck']].mean(0)
    drop = own[:, 2] - np.interp(own[:, 1], [jaw[1], 0], [jaw[2], nape[2] - .03])
    out = np.zeros_like(mixed)
    out[ids] = (at - own) * _smooth(drop, -.075, -.004)[:, None]
    _carry(out, mixed, own, at, eye, groups, neck)
    facts['eye_scale'] = round(float(m['radius'].mean() / EYE_RADIUS), 4)
    return out, facts


def _carry(out, mixed, own, at, eye, groups, neck):
    """Move what sits on the head but is not skin: eyeballs, teeth, tongue, joints and fitting helpers."""
    m, done = _model(), set()
    for s, side in enumerate('lr'):
        ball = np.unique(np.r_[groups[f'helper-{side}-eye'], groups[f'joint-{side}-eye']])
        middle = mixed[groups[f'joint-{side}-eye']].mean(0)
        out[ball] = (mixed[ball] - middle) * m['radius'][s] / EYE_RADIUS + eye[s] - mixed[ball]
        done |= set(ball.tolist())
    turn, shift = _rigid(own[m['bag']], at[m['bag']], np.ones(m['bag'].sum()))
    for name in ('helper-lower-teeth', 'helper-upper-teeth', 'helper-tongue', 'joint-mouth', 'joint-jaw',
                 *(f'joint-tongue-{i}' for i in range(1, 5))):
        e = groups[name]
        out[e] = mixed[e] @ turn.T + shift - mixed[e]
        done |= set(e.tolist())
    rest = np.unique(np.r_[groups['HelperGeometry'], groups['JointCubes']])
    rest = np.array([v for v in rest if v not in done and mixed[v, 2] > neck[2] - .02])
    skin = np.flatnonzero(~(m['bag'] | m['socket']))
    for part in np.array_split(rest, len(rest) // 400 + 1):
        d = ((mixed[part][:, None] - own[skin][None]) ** 2).sum(2)
        near = np.argpartition(d, 8, 1)[:, :8]
        w = 1 / (np.take_along_axis(d, near, 1) + 1e-6)
        out[part] = ((w / w.sum(1)[:, None])[..., None] * out[m['ids'][skin]][near]).sum(1)


def target(offsets, name):
    """Write the offsets as a MakeHuman target, so that MPFB fits brows, lashes, hats and bones to it."""
    path = HOME / 'heads' / (name + '.target.gz')
    path.parent.mkdir(parents=True, exist_ok=True)
    with gzip.open(path, 'wt') as f:
        f.write('# A GNM head on the MakeHuman base mesh, in decimetres\n')
        for i in np.flatnonzero(np.abs(offsets).max(1) > 2e-6):
            x, y, z = offsets[i] * 10
            f.write(f'{i} {x:.5f} {z:.5f} {-y:.5f}\n')
    return str(path)


def put(body, recipe):
    """Load the head a recipe asks for, such as dict(seed=5), as one shape on the body."""
    from . import mpfb
    young, settings = None, dict(recipe)
    if settings.pop('aged', True):
        props, targets = mpfb.properties(), mpfb.service('TargetService')
        age = props.get_value('age', entity_reference=body)
        if age > .55:
            props.set_value('age', .5, entity_reference=body)
            targets.reapply_macro_details(body)
            young = shape(body)[0]
            props.set_value('age', age, entity_reference=body)
            targets.reapply_macro_details(body)
    offsets, facts = fit(body, young=young, **settings)
    name = 'head-' + '-'.join(str(settings.get(k, d)) for k, d in (('sex', 0), ('group', 2), ('seed', 1)))
    mpfb.service('TargetService').load_target(body, target(offsets, name), weight=1.)
    return facts
