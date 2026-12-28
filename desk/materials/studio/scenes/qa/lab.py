"""Check and open a locally packed observatory frame for a lighting trial."""
import json
import os
import re
from hashlib import sha256
from pathlib import Path
import bpy
from ..trial.evidence import measure
from ..chamber.shine import inventory


def fingerprint(file):
    return sha256(file.read_bytes()).hexdigest()


def open_study(name,frame):
    if frame not in ('0615-off','0000-on'):
        raise ValueError('Choose a packed dawn or midnight frame')
    if not re.fullmatch('[a-z][a-z0-9-]{0,40}', name):
        raise ValueError('Pass a local study name')
    root = Path(os.environ.get('STAR_GLASS_CACHE', '.work/star-glass')).resolve()/'prints'/name
    stem = root/'final'/frame
    record = json.loads(stem.with_suffix('.json').read_text(encoding='utf-8'))
    assert record['plan']['version']=='nocturne.observatory@1' and record['plan']['frame']==frame
    assert record['pass']['renderer']==bpy.app.version_string
    source = stem.with_suffix('.blend')
    assert record['blendSHA256']==fingerprint(source)
    bpy.ops.wm.open_mainfile(filepath=str(source), load_ui=False, use_scripts=False)
    scene = bpy.context.scene
    assert scene['frameId']==frame
    assert scene['roomSHA256']==record['pass']['fixed']['geometrySHA256']
    assert scene.cycles.seed==23 and not scene.cycles.use_adaptive_sampling
    assert not bpy.data.libraries and not bpy.utils.blend_paths(packed=False)
    expected = json.loads(scene['lightRig'])
    assert expected==record['pass']['rig']
    actual = {'reading':{}}
    inventory(scene,actual)
    assert actual['reading']['lights']==expected['reading']['lights']
    assert actual['ambientLights']==expected['ambientLights']
    assert measure(scene)==record['pass']['fixed']
    return scene,source,record,root
