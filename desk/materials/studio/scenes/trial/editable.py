"""Optional self-contained editable frame, written outside the release tree."""
import json
from hashlib import sha256
from pathlib import Path
import bpy
import numpy as np
from library.trial.portable import replace_path, relative_name
from .evidence import measure


def pixels(image):
    data=np.empty(len(image.pixels),dtype='f')
    image.pixels.foreach_get(data)
    return sha256(data.tobytes()).hexdigest()


def save(scene, sky, job, fixed):
    target=Path(job['blend']).resolve()
    scene['document']=json.dumps(job['document'],sort_keys=True)
    scene['lightRig']=json.dumps(job['rig'],sort_keys=True)
    scene['roomSHA256']=fixed['geometrySHA256']
    scene['sourceSHA256']=job['sourceSHA256']
    scene['renderProfile']=job['profile']
    scene['frameId']=job['frame']
    # Preserve the floating-point sky, including its sun. An 8-bit packed PNG
    # clips the light and changes the reflections when a saved file is reopened.
    scratch=target.with_suffix('.sky.exr')
    sky.filepath_raw=str(scratch)
    sky.file_format='OPEN_EXR'
    sky.save()
    before=pixels(sky)
    atlas=scene['document']
    for screen in bpy.data.screens:
        for area in screen.areas:
            for space in area.spaces:
                if space.type=='FILE_BROWSER' and space.params:
                    replace_path(space.params,'directory',b'//')
                    replace_path(space.params,'filename','')
                if space.type=='VIEW_3D':
                    space.clip_start,space.clip_end=1,150000
                    space.region_3d.view_perspective='CAMERA'
                    space.overlay.show_overlays=False
    names=[]
    for image in bpy.data.images:
        if image.source!='FILE' or not image.users:
            continue
        if not image.packed_file:
            image.pack()
        path=relative_name(image.filepath,'stock') if image!=sky else '//stock/sky.exr'
        replace_path(image,'filepath_raw',path)
        replace_path(image.packed_files[0],'filepath',path)
        names.append(image.name)
    assert sky.name in names and len(names)>=5,names
    replace_path(scene.render,'filepath','//star-glass.png')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(target),compress=True,check_existing=False,relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=str(target),use_scripts=False,load_ui=False)
    result=bpy.context.scene
    assert not bpy.data.libraries and not bpy.utils.blend_paths(packed=False)
    assert result['document']==atlas
    assert json.loads(result['lightRig'])==job['rig']
    assert result['frameId']==job['frame']
    assert pixels(bpy.data.images['The rings'])==before,'Sky precision changed'
    assert measure(result)==fixed,'Fixed geometry changed on reopening'
    for name in names:
        assert bpy.data.images[name].packed_file.size>0
    scratch.unlink()
    return sorted(names)
