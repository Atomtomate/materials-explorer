"""Adapt one verified unlit observatory, then expose its locked geometry."""
import sys
import json
from pathlib import Path
import bpy
from cycles_device import configure
from ..trial import stage, evidence, atelier, editable
from ..trial.workshop import section
from . import shelter, craft, alcove, library, bay, shine, reader, works, optic, desk, atlas


def transit(m, defaults, job):
    import scenes.studies as studies
    folder = Path(job['subjects']).resolve()
    assert folder.is_relative_to(Path(job['stage']).resolve().parent)
    assert folder.parts[-5:] == ('desk','materials','studio','scenes','studies')
    studies.__path__ = [str(folder)]
    from scenes.studies.star_glass import study, parts
    parts.FONT = folder.parents[4]/'assets/games/wow/fonts/Cinzel.ttf'
    assert parts.FONT.is_file()
    assert Path(study.__file__).resolve().is_relative_to(folder)
    old = bpy.data.collections['02 · Star glass']
    for obj in list(old.objects):
        bpy.data.objects.remove(obj, do_unlink=True)
    bpy.data.collections.remove(old)
    settings = study.resolve({'scale':'brass','cut':'table'})
    with section('02 · Star glass'):
        # Reuse the study's two scales and brass carriage. Move its chart
        # to the atlas so the only diagram in the flint is the binary.
        study._assemble(m, settings, omit='chart')
        optic.glass(m)
    # The figures are already meshes. Blender keeps a font user on a
    # temporary, no-longer-linked text curve until the next file open.
    assert not any(o.type=='FONT' for o in bpy.context.scene.objects)
    for font in list(bpy.data.fonts):
        if font.filepath and font.filepath!='<builtin>':
            bpy.data.fonts.remove(font,do_unlink=True)
    defaults['star-glass'] = settings


def adapt(scene, m, defaults, job):
    transit(m, defaults, job)
    craft.palette(m)
    alcove.build(m)
    library.build(m)
    bay.build(m)
    reader.build(m)
    works.build(m)
    desk.build(m)
    atlas.build(m)
    bpy.context.view_layer.update()


def direct(scene, m, job):
    return shine.expose(scene,m,job)


def run(job):
    scene, m, defaults = stage.reopen(job.get('parent',job))
    if job.get('parent'):
        adapt(scene,m,defaults,job)
    report = dict(renderer=bpy.app.version_string, buildHash=bpy.app.build_hash.decode(),
                  studyDefaults=defaults)
    if job.get('freeze'):
        fixed = report['fixed'] = evidence.measure(scene)
        report['packed'] = stage.freeze(scene,m,defaults,job,fixed)
        return report
    scene.render.resolution_x = job['width']
    scene.render.resolution_y = job['width']*9//16
    scene.cycles.samples = job['samples']
    # Keep path queues small on a shared display card.
    scene.cycles.use_auto_tile = True
    scene.cycles.tile_size = 512
    scene.render.threads = job['threads']
    chosen = configure(scene,job.get('backend'))
    report.update(device=chosen['device'],backend=chosen['backend'])
    horizon, rig = direct(scene,m,job)
    report['rig'] = rig
    report['fields'] = [dict(name=name, distanceMm=radius, weight=strength)
                        for name,radius,strength in shelter.FIELDS]
    bpy.context.view_layer.update()
    fixed = report['fixed'] = evidence.measure(scene)
    if not job.get('parent'):
        assert fixed == json.loads(scene['physicalRoom']), 'Relighting moved the camera or a subject'
    out = Path(job['output']).resolve()
    scene.render.filepath = str(out)
    transient = shelter.attach(scene,out if job.get('controls') else None)
    if job.get('surfaces'):
        transient.append(atelier.painting_passes(scene,out))
    bpy.ops.render.render(write_still=True)
    if job.get('blend'):
        for node in transient:
            scene.compositing_node_group.nodes.remove(node)
        report['packed'] = editable.save(scene,horizon,{**job,'rig':rig},fixed)
    return report


if __name__ == '__main__':
    jobs = json.load(sys.stdin)
    for entry in jobs:
        data = json.dumps(run(entry), allow_nan=False)
        if 'evidence' in entry:
            Path(entry['evidence']).write_text(data,encoding='utf-8')
        print('ATELIER '+data,flush=True)
