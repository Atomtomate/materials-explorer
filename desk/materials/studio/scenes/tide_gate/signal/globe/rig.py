"""Read the locked hatch-3 scene as a separate namespace. Never write into it."""
from argparse import Namespace
import hashlib
import importlib
import json
from pathlib import Path
import sys
import types

import bpy
import cycles_device

from .. import module as baseline

ROOT = Path(__file__).parent
ORIGINAL = Path('D:/Constellate-render-cache/TideGate/joint/hatch-3/code')
DEST = Path('D:/Constellate-render-cache/TideGate/signal/globe-3')
W, H = 2048, 1152
BOX = (168, 88, 576, 576)
SMALL = (256, 248, 352, 256)
FIRST, SECOND = 1827, 7643


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def lock(root):
    root = root.resolve()
    folder = root/'scenes/tide_gate'
    manifest = json.loads((ROOT/'lock.json').read_text(encoding='utf-8'))
    for path, want in manifest.items():
        assert digest(root/path) == want, f'Frozen revision mismatch for {path}'
    assert digest(baseline.__file__) == digest(folder/'signal/module.py')
    assert digest(cycles_device.__file__) == digest(root/'cycles_device.py')
    # Avoid path shadowing of the live scripts and their helper modules.
    isolated = types.ModuleType('t5_hatch3')
    isolated.__path__ = [str(folder)]
    sys.modules[isolated.__name__] = isolated
    return importlib.import_module('.expose', isolated.__name__)


def prepare(expose, mood, star=True, seed=FIRST, samples=36, local=False, pinned=None):
    """The assembly handles factory reset and cycles_device.configure for every frame."""
    assert mood in ('day','night','dawn')
    lamps = ['all'] if star else [k for k in expose.LIGHTS if k != 'Star']
    omit = [k for k in (*expose.TOPICS,*expose.FABRIC) if k not in ('glass','signal','frame','fluids')]
    args = Namespace(width=W, view='inlet', samples=samples, seed=seed, bounces=5,
                     groups=True, control=[], ev=0., lamps=lamps, without=omit if local else [])
    scene, record = expose.assemble(args, mood, pinned)
    assert record['parts']['signal']['active'] == (star and mood != 'day')
    assert record['parts']['glass']['cuts'] == 24
    record['fixture'] = 'local' if local else 'hatch-3'
    return scene, record


def crop(scene, box):
    """Extract a sensor subwindow. Original eye, orientation and pixel pitch are fixed."""
    x,y,w,h = box
    r = scene.render
    cam = scene.camera.data
    assert (r.resolution_x,r.resolution_y,cam.lens)==(W,H,32)
    assert cam.sensor_fit == 'HORIZONTAL' and w >= h and cam.sensor_width == 36
    r.resolution_x, r.resolution_y = w,h
    cam.lens = 32*W/w
    cam.shift_x, cam.shift_y = (x+w/2-W/2)/w, (H/2-y-h/2)/w
    bpy.context.view_layer.update()
    return dict(parent=[W,H], box=list(box), lens=cam.lens, shift=[cam.shift_x,cam.shift_y])
