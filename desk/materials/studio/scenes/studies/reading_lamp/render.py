"""One local Cycles job at a time. Run as a module from Studio. No shared bake paths."""
import argparse
import json
from math import sin, cos, pi
from pathlib import Path
import subprocess
from time import monotonic

import bpy
from mathutils import Matrix, Vector as V

from scenes.trial import build as room_build, instrument, lighting, reading, room, workshop as w

HERE = Path(__file__).resolve().parent
SCRATCH = HERE.parents[2] / '.work' / 'study-reading_lamp'
# Target, offset from target, horizontal span in millimetres, output aspect.
SHOTS = {
    'profile': ((492,160,-58),(96,66,885),478,4/3),
    'pivot': ((526,270,-54),(114,48,300),83,3/2),
    'shade': ((481,247,-63),(-124,51,560),241,3/2),
    'socket': ((447,256,-70),(-42,66,475),144,3/2),
    'foot': ((526,22,-54),(-140,220,374),159,3/2),
    'beam': ((325,127,5),(-92,512,811),715,3/2),
    'hem': ((441.4,235.1,-18.35),(-33,-12,93),42,3/2),
    'clutch': ((526,275.9,-40),(-23,8,66),43.5,3/2),
    'seat': ((453.3,276,-76.8),(38,44,104),59,3/2),
    'bolt': ((532.93,283.31,-42.04),(18,15,37),12,3/2),
}
SIZES = {'profile': 960, 'pivot': 1152, 'shade': 1152, 'foot': 960,
         'socket': 864, 'beam': 960, 'dawn': 1248, 'night': 1248}
SAMPLES = {'profile': 6, 'pivot': 8, 'shade': 8, 'foot': 8,
           'socket': 7, 'beam': 8, 'dawn': 10, 'night': 10}
DIAGNOSTICS = {'unbanded':'hierarchy', 'clean':'wear', 'nostrip':'specular'}


def examples():
    cmd = "console.log(JSON.stringify(require(process.argv[1]).views))"
    views = json.loads(subprocess.check_output(['node','-e',cmd,str(HERE/'examples.js')]))
    return {f['file'][:-5]: f['settings'] for v in views for f in v['frames']}


def frame(scene, view, width):
    target, offset, span, aspect = SHOTS[view]
    eye = V(target) + V(offset)
    back = V(offset).normalized()
    right = w.UP.cross(back).normalized()
    cam = scene.camera
    cam.data.shift_y = 0
    cam.data.type = 'ORTHO'
    cam.data.ortho_scale = span
    cam.matrix_world = Matrix((right,back.cross(right),back)).transposed().to_4x4()
    cam.location = eye
    if view in ('hem','clutch','seat','bolt'):
        # A real perspective projection. Span is horizontal at the focal
        # plane. Keep deep focus for inspection of both sides of each joint.
        cam.data.type = 'PERSP'
        cam.data.lens = cam.data.sensor_width * V(offset).length/span
        cam.data.dof.focus_distance = V(offset).length
    scene.render.resolution_y = round(width / aspect)


def lamp(m, variant, settings):
    if variant == 'original':
        reading.lamp(m)
        return None
    from . import study
    if variant in ('production', 'dense', 'coarse'):
        return {'production':study.build,'coarse':study.coarse,'dense':study.dense}[variant](m,settings)
    if variant == 'checkpoint':
        return study.checkpoint(m,settings)
    if variant == 'control':
        return study.control(m,settings)
    if variant in ('formed','rails','glaze','pooled','coined'):
        return study.experiment(m,settings,finish=variant)
    root = (study.control if variant in ('amber','cream','fired','smooth') else study.build)(m,settings)
    if variant == 'amber':
        from .surfaces import clear
        parts = {obj.get('partId'):obj for obj in root.children_recursive}
        shade = parts['shade']
        inner, = [slot for slot in shade.material_slots if 'Cream vitreous' in slot.material.name]
        inner.material = m['lining']
        parts['bulb'].material_slots[1].material = clear(True)
    if variant == 'smooth':
        parts = {obj.get('partId'):obj for obj in root.children_recursive}
        for key in ('shade','socket'):
            ink, = [slot for slot in parts[key].material_slots if 'Kiln blue ·' in slot.material.name]
            ink.material = parts['stem.grip'].active_material
    return root


def compare_method(scene, root, variant):
    """One intervention per bench plate. Never called by the room builder."""
    parts = {obj.get('partId'):obj for obj in root.children_recursive}
    if variant == 'nostrip':
        scene.objects['Nut strip'].data.energy = 0
    elif variant == 'unbanded':
        sheet = parts['balance.weight'].active_material
        for key in ('shade','balance.weight'):
            band, = [slot for slot in parts[key].material_slots if 'Kiln blue' in slot.material.name]
            band.material = (sheet if key=='balance.weight' else next(
                s.material for s in parts[key].material_slots if 'Bell · radial brush' in s.material.name))
    elif variant == 'clean':
        # Local copies. Disable only the deposit mask, leave the turning
        # and radial scatter intact, and keep the original slot material.
        alloys = {parts[key].active_material for key in (
            'pivot.screw','pivot.welt','pivot.left','pivot.left.bolt','pivot.nut')}
        for metal in alloys:
            clean = metal.copy()
            mask, = [node for node in clean.node_tree.nodes
                     if node.label == 'Final oxide']
            assert mask.operation == 'MULTIPLY'
            for link in list(mask.inputs[1].links):
                clean.node_tree.links.remove(link)
            mask.inputs[1].default_value = 0
            for key, part in parts.items():
                if key and key.startswith('pivot.'):
                    for slot in part.material_slots:
                        if slot.material == metal:
                            slot.material = clean


def bench(s,view):
    # A separate photographic bench for the detail plates only. Room shots never use it.
    s.world = bpy.data.worlds.new('Slate tent')
    s.world.use_nodes = True
    bg = s.world.node_tree.nodes['Background'].inputs
    bg['Color'].default_value = (.085,.108,.16,1)
    bg['Strength'].default_value = .85
    surface = w.figured('Blue baize',(.007,.012,.021),(.021,.036,.055),
                        (1.3,1.3,1.3), .78, depth=.09)
    sweep = [(0,1800),(0,600),(0,-160)]
    sweep += [(300*(1-cos(i*pi/96)),-160-300*sin(i*pi/96)) for i in range(1,49)]
    sweep.extend([(480,-460),(1450,-460)])
    w.grid('Sweep',lambda x,y:(x*4000-1500,*sweep[round(y*(len(sweep)-1))]),1,len(sweep)-1,surface)
    target = (492,175,-54)
    for name,p,size,energy,rgb in [
        ('Silk', (80,580,266), (282,601), 590000, (1,.83,.62)),
        ('Right edge', (905,407,-291), (93,525), 700000, (.63,.78,1)),
        ('Muslin', (690,180,616), (250,410), 395000, (.94,.97,1)),
        ('Top return', (516,615,-131), (490,168), 255000, (1,.68,.38)),
        ('Pin', (227,28,149), (38,350), 86000, (1,.56,.27)),
    ]:
        lighting.panel(name, p, target, size, energy, rgb)
    if view in ('pivot','profile','clutch','bolt'):
        lighting.panel('Nut strip',(253,164,659),(526,270,-54),(244,510),354000,(1,.91,.77))
    if view == 'foot':
        lighting.panel('Heel return',(644,219,-369),(526,19,-54),(238,121),128000,(1,.92,.75))
    lighting.panel('Lower silk',(242,92,497),(472,141,-48),(420,158),181000,(1,.88,.68))
    lighting.panel('Cool strip',(188,173,-119),(526,118,-54),(38,309),138000,(.57,.79,1))


def setup(view, variant, settings, width, samples, threads):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = 'METRIC'
    s.unit_settings.scale_length = .001
    s.unit_settings.length_unit = 'MILLIMETERS'
    s.render.engine = 'CYCLES'
    s.cycles.seed = 23
    s.cycles.use_animated_seed = False
    s.cycles.samples = samples
    s.cycles.max_bounces = 6
    s.cycles.glossy_bounces = 3
    s.cycles.diffuse_bounces = 2
    s.cycles.transmission_bounces = 5
    s.cycles.use_denoising = True
    s.cycles.use_adaptive_sampling = False
    s.cycles.sample_clamp_indirect = 7
    s.render.threads_mode = 'FIXED'
    s.render.threads = threads
    s.render.resolution_percentage = 100
    s.render.resolution_x = width
    s.render.resolution_y = width*9//16
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look = 'AgX - Medium High Contrast'
    s.view_settings.exposure = 1
    room_build.camera(s)
    if view in ('desk','unlit','lit'):
        # A native perspective crop. Same eye and same world rays as the
        # observatory. Centre and span are expressed on the 1672 px gate.
        cx,cy,span = 1313,513,813
        if view!='desk':
            cx,cy,span = 1441,399,198
        d = s.camera.data
        d.lens = d.sensor_width*w.FOCAL/span
        d.shift_x = (cx-w.WIDTH/2)/span
        d.shift_y = (w.HORIZON-cy)/span
        s.render.resolution_y = round(width*2/3)
    if view in SHOTS:
        frame(s, view, width)
    m = w.materials()
    m['bulb'] = w.emittance('Reading light',(1,.41,.105),0)
    if view not in ('dawn','night','beam','desk','unlit','lit'):
        bench(s,view)
        root = lamp(m, variant, settings)
        if variant in DIAGNOSTICS:
            compare_method(s,root,variant)
        if view == 'socket':
            # Inspection only. The original drawing orders the two lower
            # beads before the socket trim. No glass or socket parts move.
            if root is None:
                for name in ('Shade','Enamel lining','Turned bead','Turned bead.001'):
                    s.objects[name].hide_render = True
            else:
                for obj in root.children_recursive:
                    if obj.get('partId') in {'shade','shade.chasing'}:
                        obj.hide_render = True
    else:
        room_build.bloom(s)
        time, switch = ('06:15', 'off') if view in ('dawn','unlit') else ('00:00', 'on')
        if view == 'desk':
            time = '19:45'
        cmd = "const m=require('./scenes/model.js');console.log(JSON.stringify(m.resolve(m.create(...process.argv.slice(1))).rig))"
        rig = json.loads(subprocess.check_output(['node','-e',cmd,time,switch]))
        instrument.build(m)
        with w.section('03 · Writing table'):
            reading.table(m)
            reading.optics(m)
            reading.cup(m)
            root = lamp(m, variant, settings)
        with w.section('04 · Atlas'):
            reading.atlas(m)
        room.build(m)
        bpy.context.view_layer.update()
        lighting.build(m, dict(rig=rig,width=width))
        if view in ('beam','desk') and root:
            from .study import aim_light
            aim_light(root, s.objects['Reading lamp'])
    bpy.context.view_layer.update()
    return s


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('jobs',nargs='+',help='e.g. profile-atlas pivot-raised dawn-original, or all')
    parser.add_argument('--width',type=int)
    parser.add_argument('--samples',type=int)
    parser.add_argument('--threads',type=int,default=2,choices=range(1,5))
    parser.add_argument('--settings',type=Path,help='Render one custom settings JSON in place of atlas')
    parser.add_argument('--plates',action='store_true',help='also encode the named WebPs under local evidence/')
    parser.add_argument('--checkpoint',action='store_true',help='Rebuild the pre-roll geometry in scratch only.')
    args = parser.parse_args()
    SCRATCH.mkdir(exist_ok=True, parents=True)
    if args.plates and (args.settings or args.width or args.samples or args.checkpoint):
        parser.error('Only store the full size, standard sample plates')
    settings_by_job = examples()
    jobs = list(settings_by_job) if args.jobs == ['all'] else args.jobs
    for job in jobs:
        if job not in settings_by_job:
            parser.error('Unknown plate '+job)
        view, variant = job.split('-')
        start = monotonic()
        width = args.width or SIZES[view]
        samples = args.samples or SAMPLES[view]
        settings = settings_by_job[job]
        if args.settings:
            if variant != 'atlas' or view in ('dawn','night'):
                parser.error('Use a detail or beam view with the atlas suffix for custom settings')
            settings = json.loads(args.settings.read_text(encoding='utf-8-sig'))
            job = view+'-custom'
        if args.checkpoint:
            if variant=='original' or variant in DIAGNOSTICS:
                parser.error('Choose an adjustable example for the checkpoint')
            variant,job = 'checkpoint','checkpoint-'+job
        s = setup(view,variant,settings,width,samples,args.threads)
        out = SCRATCH / (job+'.png')
        s.render.filepath = str(out)
        bpy.ops.render.render(write_still=True)
        if args.plates:
            (HERE/'evidence').mkdir(exist_ok=True)
            script = """const sharp = require('node:module').createRequire(require.resolve('./composer/package.json'))('sharp');
            sharp(process.argv[1]).removeAlpha().webp({quality:93, effort:6, smartSubsample:true}).toFile(process.argv[2]).catch(e=>{console.error(e);process.exitCode=1;});"""
            subprocess.run(['node','-e',script,str(out),str(HERE/'evidence'/(job+'.webp'))],check=True)
        print(f'{job} · {width}px · {samples} samples · {monotonic()-start:.1f} s', flush=True)


if __name__ == '__main__':
    main()
