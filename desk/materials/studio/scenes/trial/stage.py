"""Store the unlit, packed model once and check it again on every exposure."""
from pathlib import Path
import json

import bpy
from library.trial.portable import replace_path, relative_name
from .evidence import measure


def freeze(scene, m, defaults, job, fixed):
    name=Path(job['stage']).resolve()
    name.parent.mkdir(parents=True,exist_ok=True)
    # Flints, dyes and lamp linings can be needed when the room is relit even
    # if their current node is not connected to a visible surface yet.
    for mat in m.values():
        mat.use_fake_user=True
    scene['pigments']=json.dumps({key:mat.name for key,mat in m.items()})
    scene['studyDefaults']=json.dumps(defaults)
    scene['modelInputs']=job['inputs']
    scene['physicalRoom']=json.dumps(fixed)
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
        if not image.users or image.source not in ('FILE','GENERATED'):continue
        if not image.packed_file:image.pack()
        path=relative_name(image.filepath,'stock') if image.filepath else f'//stock/plate-{len(names)}.png'
        replace_path(image,'filepath_raw',path)
        for part in image.packed_files:
            replace_path(part,'filepath',path)
        names.append(image.name)
    replace_path(scene.render,'filepath','//room.png')
    bpy.context.preferences.filepaths.save_version=0
    bpy.ops.wm.save_as_mainfile(filepath=str(name),compress=True,check_existing=False,relative_remap=False)
    other,_,_=reopen(job)
    assert measure(other)==fixed,'Writing the reusable room changed its geometry'
    for i in names:
        assert bpy.data.images[i].packed_file.size>0
    return names


def reopen(job):
    bpy.ops.wm.open_mainfile(filepath=str(Path(job['stage']).resolve()),use_scripts=False,load_ui=False)
    s=bpy.context.scene
    assert not bpy.data.libraries and not bpy.utils.blend_paths(packed=False)
    assert s['modelInputs']==job['inputs'],'The saved room belongs to a different study build'
    assert s.render.engine=='CYCLES' and s['physicalRoom']
    mats={k:bpy.data.materials[n] for k,n in json.loads(s['pigments']).items()}
    return s,mats,json.loads(s['studyDefaults'])
