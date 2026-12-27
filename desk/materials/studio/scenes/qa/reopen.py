"""Independent check of a packed copy of a Star Glass frame."""
import sys
import json
from pathlib import Path
import bpy
from ..trial.evidence import measure


def verify(job):
    source=Path(job['input'])
    report=json.loads(source.with_suffix('.json').read_text(encoding='utf-8'))
    printed='plan' in report
    if printed:
        assert report['plan']['version']=='nocturne.room-print@1'
        report={**report['plan'],**report['pass']}
    bpy.ops.wm.open_mainfile(filepath=str(source),load_ui=False,use_scripts=False)
    assert not bpy.data.libraries and not bpy.utils.blend_paths(packed=False)
    scene=bpy.context.scene
    assert bpy.app.version_string==report['renderer']
    assert scene['frameId']==report['frame']
    assert scene['sourceSHA256']==report['sourceSHA256']
    assert scene['roomSHA256']==report['fixed']['geometrySHA256']
    assert json.loads(scene['lightRig'])==report['rig']
    assert json.loads(scene['document'])==report['document']
    assert scene.render.filepath=='//star-glass.png'
    assert scene.render.resolution_x==report['width']
    assert scene.cycles.samples==report['samples']
    assert scene.view_settings.look==report['fixed']['look']
    assert scene.view_settings.view_transform==report['fixed']['transform']
    assert sorted(im.name for im in bpy.data.images if im.packed_file)==report['packed']
    for name in report['packed']:
        im=bpy.data.images[name]
        path=im.filepath.replace('\\','/')
        assert path.startswith('//stock/'),name
        assert im.packed_file.size>0
        assert im.packed_files[0].filepath.replace('\\','/')==path
    bpy.context.view_layer.update()
    assert measure(scene)==report['fixed']
    if printed:
        assert json.loads(scene['physicalRoom'])==report['fixed']
        assert scene['modelInputs']==report['inputs']
        assert json.loads(scene['studyDefaults'])==report['studyDefaults']
    if job.get('output'):
        if printed:
            from ..trial.atelier import device
            assert device(scene,report)==report['device']
        scene.render.filepath=job['output']
        bpy.ops.render.render(write_still=True)
    print('PACKED '+report['frame'])


if __name__=='__main__':
    verify(json.load(sys.stdin))
