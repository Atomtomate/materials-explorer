"""Short torn ends in the cut of the two printed leaves. Distances in mm."""
import numpy as np
from studio import mesh
from . import finishes


def _rims(sheet, side):
    # Both samples retain all 144 rows. Read outwards from the gutter.
    verts = np.empty(3*len(sheet.data.vertices), 'f')
    sheet.data.vertices.foreach_get('co', verts)
    grid = verts.reshape(144, -1, 3)[:, ::side]
    front = grid[-1]
    return front, grid[:, -1]


def _unit(a):
    return a / np.linalg.norm(a, axis=-1, keepdims=True)


def _ends(rim, side, front, rng):
    # In this frame u runs along the cut, y is up, w points out of the book.
    u, y, w = rim.T if front else rim.T[::-1]
    u, w = (side*u, w) if front else (u, side*w)
    def cut(t, a):
        return np.interp(t, u, a)

    # Islands of loosened fibres with occasional neighbours from one pull.
    # Leave the sewing, silk, and compound turn of each corner untouched.
    lo, hi = (32, 170) if front else (-138, 138)
    count = int((hi-lo)*(4.3 if front else 2.1))
    seeds = rng.uniform(lo, hi, count)
    root = np.repeat(seeds, rng.choice([1, 2, 3, 5], count, p=[.64, .21, .11, .04]))
    root += rng.normal(0, .14, len(root))
    root.sort()
    # Root every bundle at the measured height of the actual cut.
    valid = np.diff(root, prepend=-1000) > .052
    anchor = root[valid, None]
    n = len(anchor)

    def draw(a=0., b=1.):
        return rng.uniform(a, b, (n, 1))

    kind = draw()
    fleck, curl = kind < .15, kind > .91
    radius = np.where(fleck, draw(.015, .027), draw(.0055, .012))
    length = np.where(curl, draw(.18, .42), draw(.055, .21))
    # Short torn bundles remain at a few patches on the exposed foot. A
    # slender root fans out as the paper splits, then curls back to a point.
    islands = np.exp(-((anchor-(121 if side<0 else 149))/11)**2)
    bundle = (kind < .26) & (islands>.12) & front
    length = np.where(bundle,.28+islands*(.11+.18*np.sin(2.7*anchor)),length)
    # Break the longer splinters at uneven heights. Reuse the same seeded
    # sample so the shanks, neighbouring fine hairs and fore-edge stay put.
    torn = np.maximum(.54*bundle, np.clip((length-.22)/.21, 0, 1))*front
    length *= 1 - torn*(.53 + .105*np.sin(37*anchor+18*kind))
    # A short embedded shank, a flattened blade, then a thinning, bent tip.
    t = np.array([0., .26, .61, 1.])
    sweep = draw(-.74, .74)*t + np.where(curl, draw(-.88, .88), draw(-.22, .22))*t**2
    along = anchor + sweep*length
    inner = cut(along, w)
    out = inner - .032 + t*(.032 + length*(1-.39*fleck))
    edge_height = cut(along, y)
    low = edge_height - (.119 if front else .077)
    high = edge_height - .034
    if side>0:
        local = np.clip((anchor-(111 if front else 99))/(47 if front else 34),0,1)
        low += (.045 if front else .010)*local
    depth = draw(.15, .95)
    up = high + depth*(low-high)
    up += (1-.42*torn)*(draw(-.021, .034)*t + np.where(curl, draw(.035, .12), draw(-.038, .054))*t**2)
    if side>0:
        # Only the very short broken ends facing the reader should interrupt
        # the highlight. Leave the shank well inside the physical cut.
        fleece = local*(.30+.70*np.cos(.81*anchor+.45*kind)**2)*(.68+.32*fleck)
        up -= fleece*t**2*.078
        out += fleece*t*.031
        # The last strands bend into the plane of the cut. Limit how far
        # a released tip can descend, without cropping it to a level line.
        drop = np.maximum(0.,edge_height-up-.106)
        up += local * (drop-.032*np.tanh(drop/.032))
    if front:
        centers = np.stack((along*side, up, out), axis=-1)
    else:
        centers = np.stack((out*side, up, along), axis=-1)

    # Four-sided elliptical sections turn with the stalk. One closed shell
    # per fragment, batched into a single smooth mesh for each side.
    axis = _unit(np.gradient(centers, axis=1))
    across = _unit(np.cross((0., 1., 0.), axis))
    normal = np.cross(axis, across)
    twist = (draw(-.67, .67) + draw(-1., 1.)*t)[..., None]
    a = across*np.cos(twist) + normal*np.sin(twist)
    b = (normal*np.cos(twist) - across*np.sin(twist))*draw(.31, .75)[..., None]
    section = np.stack((a, b, -a, -b), axis=2)
    widths = radius*np.array([.92, 1., .74, .18])
    widths += bundle * np.array([0., .005, .004, .0005])
    widths *= 1 - torn*np.array([0., .27, .49, .69])
    if side>0:
        # Thin the exposed blades. A thick, bright blade narrows into a
        # conspicuous triangle even if its centre line is short.
        widths += fleece*np.array([0., .005, .003, .0003])
        widths *= 1-local*(.43+.44*fleck)*np.array([0., .24, .52, .78])
    xyz = centers[:, :, None, :] + widths[..., None, None]*section
    tint = draw(.678, .898) + np.array([0., .02, .056, .087])
    tint -= torn*np.array([0., .11, .195, .265])
    if side>0:
        tint -= fleece*np.array([0., .085, .17, .245])
    return xyz.reshape(-1, 3), np.repeat(tint.ravel(), 4)


def add_detail(sheet, side, values, add):
    """Attach the printed leaf's broken cut fibres, in its local frame."""
    rng = np.random.default_rng(12871+side)
    front, fore = _rims(sheet, side)
    ends = [_ends(front, side, True, rng), _ends(fore, side, False, rng)]
    vertices, shades = [np.concatenate(a) for a in zip(*ends)]
    ring = np.arange(16).reshape(4, 4)
    i = ring[:-1].ravel()
    j = np.roll(ring[:-1], -1, axis=1).ravel()
    shell = np.vstack((ring[0, ::-1], np.stack((i, j, j+4, i+4), axis=1), ring[-1]))
    faces = shell + np.arange(0, len(vertices), 16)[:, None, None]
    stock = finishes.cut(values['paper'])
    obj = mesh('Atlas · Cut fibres', vertices.tolist(), faces.reshape(-1, 4).tolist(), stock, True)
    obj.data.attributes.new('Pulp', 'FLOAT', 'POINT').data.foreach_set('value', shades.astype('f'))
    obj['fibres'] = len(vertices)//16
    add(obj, 'fibres.' + ('left' if side < 0 else 'right'), 'paperEdge')
