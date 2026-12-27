"""The open Atlas. Call build(m) inside the trial's '04 · Atlas' section."""
import json
from math import hypot

import bpy
from scenes.trial import reading, workshop
from . import binding, finishes, ribbon, tucked
from .profile import height
from . import leaves

OPTIONS = {
    'plate': ('meridian', 'transit'),
    'detail': ('engraved', 'survey'),
    'gatherings': (12, 20),
    'tooling': ('gilt', 'single'),
    'paper': ('ivory', 'oat'),
    'cover': ('oxblood', 'indigo'),
    'ribbon': ('corded', 'plain'),
    'route': ('tucked', 'exposed'),
}
DEFAULTS = {key: values[0] for key, values in OPTIONS.items()}


def resolve(settings=None):
    if settings is None:
        return DEFAULTS.copy()
    if not isinstance(settings, dict):
        raise ValueError('atlas settings must be an object')
    for key, value in settings.items():
        if key not in OPTIONS:
            raise ValueError(f'unknown atlas setting {key!r}')
        choices = OPTIONS[key]
        if type(value) is not type(choices[0]) or value not in choices:
            raise ValueError(f'{key} must be one of {choices}')
    return {**DEFAULTS, **settings}


def leaf(side, mat, paper):
    """Measure width along the bent paper. Fit each uninterrupted row of ink."""
    verts, uv, faces = [], [], []
    x, z, X, Z, Y, _ = paper
    width = x.shape[1]
    for j in range(len(x)):
        arc = [0.]
        for k in range(width):
            i = k if side == 1 else width-1-k
            u, y, v = X[j,i], Y[j,i], Z[j,i]
            if k:
                a, b, c = verts[-1]
                arc.append(arc[-1] + hypot(u-a, y-b, v-c))
                if j:
                    p = len(verts)
                    faces.append((p-width-1, p-1, p, p-width))
            verts.append((u,y,v))
        uv.extend((s/arc[-1], (143-z[j,0])/286) for s in arc)
    obj = workshop.mesh('Atlas · Verso' if side < 0 else 'Atlas · Recto', verts, faces, mat, True)
    layer = obj.data.uv_layers.new(name='Impression')
    layer.data.foreach_set('uv', [v for loop in obj.data.loops for v in uv[loop.vertex_index]])
    return obj


def build(m, settings=None):
    return make(m, settings)


def make(m, settings=None, *, step=1, study_stock=True, show_ends=True, detailed=True):
    """Internal diagnostics may sample the same paper geometry more sparsely."""
    values = resolve(settings)
    root = bpy.data.objects.new('Atlas · Star Glass', None)
    bpy.context.collection.objects.link(root)
    root.location = reading.BOOK
    root.rotation_euler = workshop.tilt(10).to_euler()
    root['componentId'] = 'nocturne.atlas@1'
    root['settings'] = json.dumps(values, sort_keys=True)

    def add(obj, key, slot):
        obj['partId'], obj['slotId'] = key, slot
        obj.parent = root

    mats = finishes.binding(m, values, detailed=detailed)
    loose = finishes.cut(values['paper'], loose=True)
    for side, name in [(-1, 'left'), (1, 'right')]:
        binding.board(side, name, mats, values['tooling'], add)
        paper = leaves.grid(side, step)
        add(leaves.pack(side, mats['edge'], values['gatherings'], step), 'edges.' + name, 'paperEdge')
        add(leaves.lifted(side, loose, paper), 'leaves.' + name, 'paperEdge')
        ink = finishes.impression(side, values) if study_stock else finishes.impression(side, values, study_stock=False)
        sheet = leaf(side, ink, paper)
        add(sheet, 'sheet.' + name, 'print')
        if show_ends:
            from . import fringe
            fringe.add_detail(sheet, side, values, add)
        if side > 0:
            recto = ink
    binding.spine(mats, add)
    cloth = (tucked.build(m, height, values['ribbon'], recto) if values['route'] == 'tucked'
             else ribbon.build(m, height, values['ribbon']))
    for obj in cloth:
        add(obj, obj['partId'], obj['slotId'])
        if show_ends and obj['partId']=='ribbon.marker':
            from . import loom
            loom.add_detail(obj, values, add)
    return root
