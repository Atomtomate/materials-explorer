"""An optional native comparison copy. The four reference scenes stay intact.

The extra cameras expose the 10, the refitted 40 and the room reflection.
The materials and the room are linked wherever the experiment permits.
"""
import argparse
import json
import shutil
from hashlib import sha256
from pathlib import Path
import bpy
import numpy as np
from library.trial.portable import replace_path
from scenes.trial import editable,evidence
from .. import model,render,study
from . import compare

TARGET=render.WORK/'Star-glass-workbench.blend'
INTEGRATED=[
    ('10 · Precision, room','room'),
    ('11 · Precision, dial','dial'),
    ('12 · Precision, instrument','whole'),
    ('13 · Precision, reflection','glance'),
]
SHOTS=[
    ('05 · Ten, study','one','control'),
    ('06 · Ten, refitted','one','refit'),
    ('07 · Forty, rounded fill','macro','curved'),
    ('08 · Reflection, study','glance','strip'),
    ('09 · Reflection, polished','glance','polish'),
]


def pieces(scene):
    result={o['pieceId']:o for o in scene.objects if 'pieceId' in o}
    assert len(result)==574
    return result


def variant(scene,root,trial):
    # Duplicate the hierarchy for the trial. Everything outside the upper
    # instrument is shared. Only the affected meshes get their own data.
    original,=[c for c in scene.collection.children if root.name in c.objects]
    assert original.name=='02 · Star glass' and not original.children
    scope={root,*root.children_recursive}
    assert scope.issubset(set(original.objects))
    group=bpy.data.collections.new('02 · Star glass · '+trial)
    replica={o:o.copy() for o in original.objects if o in scope}
    for o in original.objects:
        if o not in replica:
            group.objects.link(o)
            continue
        item=replica[o]
        if o.parent in replica:
            item.parent=replica[o.parent]
            item.matrix_parent_inverse=o.matrix_parent_inverse.copy()
            item.matrix_basis=o.matrix_basis.copy()
        tag=o.get('pieceId','')
        if tag=='equator.face' or (tag.startswith('equator.number') and trial!='polish'):
            item.data=o.data.copy()
        group.objects.link(item)
    scene.collection.children.unlink(original)
    scene.collection.children.link(group)
    out=replica[root]
    compare.apply(out,trial)
    out['inspectionTrial']=trial
    for k in ('roomSHA256','sourceSHA256'):
        if k in scene:
            del scene[k]
    return out


def camera(s,root,title,view,trial):
    extra=model.inspection(s,root,'macro' if view=='one' else view,title)
    if view=='one':
        compare.one_camera(extra)
    if trial not in ('control','strip'):
        variant(extra,root,trial)
    tag=title[:2]
    replace_path(extra.render,'filepath',f'//star-glass-{tag}-{trial}.png')
    doc=json.loads(s['document'])
    doc.update(inspection=trial,changes=compare.CASES[trial],view=view)
    extra['document']=json.dumps(doc,sort_keys=True)
    extra['renderProfile']='Star glass inspection '+tag
    extra['sourceStudy']=s['sourceSHA256']
    extra.view_layers[0].update()
    return extra


def integrated(scene,root):
    # Reuse one physical assembly for the four final cameras.
    title,view=INTEGRATED[0]
    parent=model.inspection(scene,root,view,title)
    candidate=variant(parent,root,'precision')
    for title,view in INTEGRATED:
        sample=parent if view=='room' else model.inspection(parent,candidate,view,title)
        replace_path(sample.render,'filepath',f'//star-glass-precision-{view}.png')
        doc=json.loads(scene['document'])
        doc.update(inspection='precision',changes=compare.CASES['precision'],view=view)
        sample['document']=json.dumps(doc,sort_keys=True)
        sample['renderProfile']='Star glass precision '+view
        sample['sourceStudy']=scene['sourceSHA256']
        sample.view_layers[0].update()


def verified_camera(s,trial,view,strict):
    path=render.WORK/f'{trial}-{view}-{s.cycles.samples}.json'
    if not strict and not path.exists():
        return
    shot=json.loads(path.read_bytes())
    assert np.allclose(shot['matrix'],s.camera.matrix_world,rtol=0.,atol=.0002)
    assert abs(shot['focal']-s.camera.data.lens)<.001
    ratio=s.render.resolution_x/shot['resolution'][0]
    assert abs(shot['sensor']*ratio-s.camera.data.sensor_width)<.00001
    shift=s.camera.data.shift_x,s.camera.data.shift_y
    assert np.allclose(np.array(shot['shift'])/ratio,shift,atol=.000001)
    assert [s.render.resolution_x,s.render.resolution_y]==[d-2*shot['guard'] for d in shot['resolution']]
    assert shot['rig']==sha256(json.dumps(json.loads(s['lightRig']),sort_keys=True).encode()).hexdigest()


def verify(strict=False):
    views=sorted(bpy.data.scenes,key=lambda x:x.name)
    assert len(views)==13 and bpy.context.scene==views[0]
    assert not bpy.data.libraries and not bpy.utils.blend_paths(packed=False)
    assert len([im for im in bpy.data.images if im.packed_file])==5
    main=pieces(views[0])
    silver=main['equator.silver']
    enamel=main['equator.face']
    assert len(enamel.data.loop_triangles)==856782
    for s in views[:4]:
        assert pieces(s)==main and s.camera
    for s,(title,view,trial) in zip(views[4:9],SHOTS):
        assert title==s.name and s.world==views[0].world
        s.view_layers[0].update()
        obj=pieces(s)
        assert set(obj)==set(main)
        assert s.camera and s.camera in set(s.objects)
        assert s.cycles.seed==views[0].cycles.seed and s.cycles.samples==64
        assert (s.render.resolution_x,s.render.resolution_y)==(1188,792)
        assert all(np.allclose(o.matrix_world,main[k].matrix_world,rtol=0.,atol=.0002)
                   for k,o in obj.items())
        assert obj['equator.silver'].data==silver.data
        glass=obj['equator.face']
        if trial in ('strip','control'):
            assert obj==main
        elif trial in ('curved','refit'):
            assert len(glass.data.loop_triangles)==1029260
            assert glass.data.materials[0]==enamel.data.materials[0]
            assert obj['equator.number10'].data!=main['equator.number10'].data
        output=glass.data.materials[0].node_tree.nodes['Material Output']
        surface=output.inputs['Surface'].links[0].from_node
        assert surface.type=='BSDF_GLASS'
        assert output.inputs['Volume'].links[0].from_node.type=='VOLUME_ABSORPTION'
        bump=surface.inputs['Normal'].links[0].from_node
        gap=bump.inputs['Distance'].default_value
        assert abs(gap-(.0075 if trial=='polish' else .029))<.00001
        verified_camera(s,trial,view,strict)
        print(title,'has',len(glass.data.loop_triangles),'triangles in the enamel. Bump',round(gap,5))
    shared=pieces(views[9])
    for s,(title,view) in zip(views[9:],INTEGRATED):
        assert title==s.name and s.world==views[0].world
        s.view_layers[0].update()
        assert pieces(s)==shared and set(shared)==set(main)
        assert s.cycles.seed==views[0].cycles.seed and s.cycles.samples==render.SAMPLES[view]
        assert shared['equator.silver'].data==silver.data
        glass=shared['equator.face']
        assert len(glass.data.loop_triangles)==1029260
        assert all(np.allclose(o.matrix_world,main[k].matrix_world,rtol=0.,atol=.0002)
                   for k,o in shared.items())
        output=glass.data.materials[0].node_tree.nodes['Material Output']
        surface=output.inputs['Surface'].links[0].from_node
        assert surface.type=='BSDF_GLASS'
        bump=surface.inputs['Normal'].links[0].from_node
        assert abs(bump.inputs['Distance'].default_value-.0075)<.00001
        assert output.inputs['Volume'].links[0].from_node.type=='VOLUME_ABSORPTION'
        verified_camera(s,'precision',view,strict)
        print(title,'has',s.render.resolution_x,'by',s.render.resolution_y,'pixels')
    assert views[0]['roomSHA256']==evidence.measure(views[0])['geometrySHA256']


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--verify',action='store_true',help='Check the finished file against all render records.')
    if parser.parse_args().verify:
        bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False)
        verify(strict=True)
        print('All camera records and assembly checks passed')
        return
    if TARGET.exists():
        raise FileExistsError('Keep or rename the previous inspection copy.')
    if shutil.disk_usage(render.WORK).free<1_000_000_000:
        raise OSError('Allow 1 GB of free space for the optional comparison.')
    scene,root,_,_=compare.setup('control')
    sky=editable.pixels(bpy.data.images['The rings'])
    for title,view,trial in SHOTS:
        print('Preparing',title,flush=True)
        camera(scene,root,title,view,trial)
    integrated(scene,root)
    note=bpy.data.texts.new('Inspection · Compare the layers')
    note.write("""Use the scene menu and F12 to inspect these pairs at native scale.

01 to 04    Original flinque assembly, from the room to the glass.
05 and 06   The same view of the 10. Only the seat and fill geometry change.
03 and 07   The 40 with the original and the recut, paler rounded inlay.
08 and 09   Same room reflection. Only the glass bump distance changes.
10 to 13    The 06 geometry and 09 polish together. Room, dial,
            instrument and reflection. These four scenes share one model.

Scenes 01 to 05 and 08 share the study instrument. The others have copies
of the upper assembly. The silver blank is shared throughout. Each changed
mesh is independent, but shared materials remain linked. Duplicate a
material before editing it to change just one example.

The extra scenes are for inspection. None changes the default builder.
""")
    bpy.context.view_layer.update()
    verify()
    bpy.ops.wm.save_as_mainfile(filepath=str(TARGET),compress=True,check_existing=False,relative_remap=False)
    bpy.ops.wm.open_mainfile(filepath=str(TARGET),use_scripts=False,load_ui=False)
    verify()
    assert editable.pixels(bpy.data.images['The rings'])==sky
    print('Reopened',TARGET.name,'with thirteen cameras, five packed images and unchanged sky.')


if __name__=='__main__':
    main()
