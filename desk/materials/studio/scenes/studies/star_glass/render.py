"""Local native plates. Run from Studio with -B -m scenes.studies.star_glass.render."""
import argparse
import json
from pathlib import Path
import subprocess

import bpy
from mathutils import Vector as V, Matrix
from PIL import Image
from studio import solid, mesh
from scenes.trial import instrument, workshop as w, lighting, build as room_build

HERE = Path(__file__).resolve().parent
SCRATCH = HERE.parents[2] / '.work/study-star_glass'
VIEWS = ('full', 'crown', 'vernier', 'room', 'seat', 'crystal', 'collet', 'dial', 'opal', 'knurl')


# Diagnostic variants are deliberately separate from production settings.
TRIALS = {
    'checkpoint': dict(fine=False,crown=False,opal=False,turned=False),
    'density': dict(crown=False,opal=False,turned=False),
    'refraction': dict(coated=False,opal=False,turned=False),
    'coating': dict(opal=False,turned=False),
    'opal': dict(turned=False),
    'metal': dict(crown=False,opal=False,feed=True),
    'combined': {},
    'fired': dict(finish_test='fired'),
    'rolled': dict(finish_test='rolled'),
    'glaze': dict(finish_test='glaze'),
    'finished': {},
}


def install(materials, settings, omit, trial, proof):
    from .study import build, _assemble
    with w.section('02 · Star glass'):
        if omit or trial or proof:
            setup = TRIALS[trial or 'checkpoint']
            _assemble(materials,settings,omit=omit,detail=trial in ('fired','rolled','glaze','finished'),**setup)
        else:
            build(materials,settings)


def bench(s, m, job, view):
    """Match the reading direction and light temperature across the component trials."""
    c = instrument.CENTER
    d = (w.EYE - c).normalized()
    target = c + V((-11,-12,0))
    span, distance = 425, 1450
    if view == 'crown':
        from .study import ARBOR
        # At the extra close view, look across the spindle to expose the thread.
        d = V((-.06 if job['proof'] else .185,.22,1)).normalized()
        target, span = c + ARBOR*165, 162
    elif view == 'vernier':
        from .study import AXIS, ZERO
        normal = Matrix.Rotation(.23, 3, AXIS) @ ZERO
        target, span = c + normal * 165 - AXIS*5, 100
        d = (normal + .096*AXIS).normalized()
    elif view == 'crystal':
        target, span, distance = c,330,680
    elif view == 'collet':
        from .study import ARBOR, FACE
        target = c + 153*ARBOR + 27*FACE + 3.2*w.UP
        d = V((.81,.101,.577)).normalized()
        span, distance = 54,170
    elif view == 'knurl':
        from .study import ARBOR, FACE
        target = V((-430.205,355.141,138.570))
        d = V((.530542,.248346,.810462)).normalized()
        span, distance = 7.8,170
    elif view == 'dial':
        from .study import AXIS, ZERO
        normal = Matrix.Rotation(.244346,3,AXIS) @ ZERO
        target = c + normal * 166 - AXIS*3.25
        d = (normal + .4*AXIS + .63*AXIS.cross(normal)).normalized()
        span, distance = 25,185
    elif view == 'opal':
        target = c + V((65,29,30))
        span, distance = 54,320
    elif view == 'seat':
        d = V((.36,.06,1)).normalized()
        target, span = c + V((-30,-119,11)), 166.5
    first = s.camera is None
    camera = room_build.camera(s) if first else s.camera
    camera.data.shift_y = 0
    camera.data.lens = 36 * distance / span
    camera.location = target + d*distance
    right = w.UP.cross(d).normalized()
    camera.rotation_euler = Matrix((right,d.cross(right),d)).transposed().to_euler()
    if not first:
        return
    # Broad velvet sweep, with the same warm strip and cool window at every setting.
    world = s.world = bpy.data.worlds.new("Workbench")
    world.use_nodes = True
    sky = world.node_tree.nodes["Background"].inputs
    sky['Color'].default_value = (.31,.43,.68,1)
    sky['Strength'].default_value = .35
    for p in job['rig']['panels']:
        if p['name'] in ('West window','Linen return','Edge','Strip','Desk sky','Ring light','Rim'):
            lighting.panel(**p)
    mat = solid('Slate',(.005,.009,.019),0,.87)
    mesh('Backdrop',[(-4000,-4000,-700),(4000,-4000,-700),(4000,4000,-700),(-4000,4000,-700)],
         [(0,1,2,3)],mat)
    lighting.panel('Pool',(-700,620,-394),(-460,375,-700),(445,660),195000,(.56,.74,1))
    lighting.panel('Warm cheek',(-430,-120,190),(-300,280,0),(540,190),178000,(1,.66,.37))


def register_crop(s, patch=False, joint=False):
    """18× view of (388,302,88,64) in the 1664 × 936 backplate plus a 32 px guard."""
    d = s.camera.data
    w,h = s.render.resolution_x,s.render.resolution_y
    assert (w,h)==(1664,936)
    x,y,a,b = 388,302,88,64
    scale,guard = 18,32
    if joint:
        # Keep the entire moving rule, the 30–60° arc and the upper light.
        x,y,a,b,scale = 332,188,222,194,5
    u,v = a*scale+guard*2,b*scale+guard*2
    d.shift_x = (x+a/2-w/2)*scale/u
    d.shift_y = (h/2-y-b/2 + d.shift_y*w)*scale/u
    d.sensor_width *= u/(w*scale)
    s.render.resolution_x,s.render.resolution_y = u,v
    if not joint:
        assert abs(d.shift_x+4.368932247)<.00001
        assert abs(d.shift_y+.387037247)<.00001
    if patch:
        # Keep the identical rays through the room, including the guard.
        x0,y0 = 362,18
        a,b = 896+2*guard,640+2*guard
        d.shift_x = (d.shift_x*u+x0+(a-u)/2)/a
        d.shift_y = (d.shift_y*u-y0+(v-b)/2)/a
        d.sensor_width *= a/u
        s.render.resolution_x,s.render.resolution_y = a,b


def test_strip():
    """Probe the enamel's mirror direction. Never present on the deployed instrument."""
    from .study import AXIS,ZERO,CENTER
    normal = Matrix.Rotation(.244346,3,AXIS) @ ZERO
    at = CENTER+166*normal+AXIS*2
    eye = (w.EYE-at).normalized()
    ray = (2*normal.dot(eye)*normal-eye).normalized()
    lighting.panel('Inspection strip',at+245*ray,at,(20,205),13200,(.77,.88,1))


def roughen():
    """Offset the two lobe widths only. Copy only materials on the named parts."""
    group = bpy.data.collections['02 · Star glass']
    for obj in group.objects:
        if obj.get('pieceId') not in ('equator.face','equator.wire','equator.recess','equator.top-wire',
                                     'vernier.carriage','vernier.foot'):
            continue
        mat = obj.data.materials[0] = obj.data.materials[0].copy()
        tree = mat.node_tree
        bs = tree.nodes['Principled BSDF']
        for field in ('Roughness','Coat Roughness'):
            port = bs.inputs[field]
            if not port.is_linked:
                continue
            add = tree.nodes.new('ShaderNodeMath')
            add.operation = 'ADD'
            add.use_clamp = True
            add.inputs[1].default_value = .125
            tree.links.new(port.links[0].from_socket,add.inputs[0])
            tree.links.new(add.outputs[0],port)


def use_cuda(s):
    """Select an installed device only in the lifetime of this local worker."""
    prefs = bpy.context.preferences.addons['cycles'].preferences
    prefs.compute_device_type = 'CUDA'
    found = prefs.get_devices_for_type('CUDA')
    devices = [d for d in found if d.type=='CUDA']
    if not devices:
        raise RuntimeError('No CUDA device available')
    for d in found:
        d.use = d==devices[0]
    s.cycles.device = 'GPU'
    s.cycles.denoiser = 'OPENIMAGEDENOISE'
    s.cycles.denoising_use_gpu = False
    print('Cycles CUDA',devices[0].name)


def render(name, view, width, samples, threads, plates, request=None, omit=None, detail=False, proof=False,
           trial=None, cache=None, register=False, cuda=False, surface=None, strip=False, raw=False,
           joint=False):
    original = name == 'original'
    settings = None if original else json.loads((request or HERE / 'examples' / (name+'.json')).read_text())
    js = "const M=require('./scenes/model'); console.log(JSON.stringify(M.resolve(M.create('06:15','off'))))"
    job = dict(json.loads(subprocess.check_output(['node','-e',js])), width=width, samples=samples, proof=proof)
    if view == 'room':
        s,m = room_build.prepare(job)
        if not original:
            # Remove only the local copy of the stock upper in this disposable Blender process.
            group = bpy.data.collections['02 · Star glass']
            bpy.data.batch_remove(ids=[*group.objects,group])
            if surface:
                from .study import _assemble
                with w.section('02 · Star glass'):
                    _assemble(m,settings,finish_test=surface)
                if surface=='rough':
                    roughen()
            else:
                install(m,settings,omit,trial,proof)
        lighting.build(m,job)
        if strip:
            test_strip()
        if register:
            register_crop(s, bool(surface), joint)
        if raw:
            s.cycles.use_denoising = False
        if detail:
            s.render.use_border = s.render.use_crop_to_border = True
            s.render.border_min_x,s.render.border_max_x = 0,.4125
            s.render.border_min_y,s.render.border_max_y = .40,1.
    elif cache:
        s,m = cache['bench']
        s.cycles.samples = samples
        s.render.resolution_x = width
        s.render.resolution_y = width if view=='full' else width*2//3
        bench(s,m,job,view)
    else:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = bpy.context.scene
        s.render.engine = 'CYCLES'
        s.cycles.seed = 23
        s.cycles.samples = samples
        s.cycles.max_bounces = 7
        s.cycles.transmission_bounces = 5
        s.cycles.glossy_bounces = 4
        s.cycles.sample_clamp_indirect = 7
        s.cycles.use_denoising = True
        s.cycles.use_adaptive_sampling = False
        s.view_settings.view_transform = 'AgX'
        s.view_settings.look = 'AgX - Medium High Contrast'
        s.view_settings.exposure = .65
        s.render.resolution_x = width
        s.render.resolution_y = width if view=='full' else width*2//3
        s.render.resolution_percentage = 100
        room_build.bloom(s)
        m = w.materials()
        with w.section('01 · Cobalt press'):
            instrument.casing(m)
            instrument.tape(m)
        if original:
            with w.section('02 · Star glass'):
                instrument.mount(m)
        else:
            install(m,settings,omit,trial,proof)
        bench(s,m,job,view)
        if cache is not None:
            cache['bench'] = (s,m)
            s.render.use_persistent_data = True
    if cuda:
        use_cuda(s)
    s.render.threads_mode = 'FIXED'
    s.render.threads = threads
    s.render.image_settings.file_format = 'PNG'
    s.render.image_settings.color_mode = 'RGB'
    SCRATCH.mkdir(parents=True,exist_ok=True)
    label = name if view=='full' else view
    if request:
        label='custom-'+view
    if detail:
        label='detail'
    if register:
        label='register5' if joint else 'register18'
    if surface:
        label = 'finish-'+surface+('-strip' if strip else '')+('-raw' if raw else '')
    if proof:
        label = 'method-'+label
    if omit:
        label += '-without-'+omit
    if trial:
        label = trial+'-'+label if trial in ('fired','glaze') else 'physics-'+label+'-'+trial
        bpy.context.view_layer.update()
        graph = bpy.context.evaluated_depsgraph_get()
        total = {}
        for obj in bpy.data.collections['02 · Star glass'].objects:
            if obj.type=='EMPTY':
                continue
            e = obj.evaluated_get(graph)
            mesh = e.to_mesh()
            total[obj['pieceId']] = len(mesh.loop_triangles)
            e.to_mesh_clear()
        print(label,len(total),'pieces',sum(total.values()),'evaluated triangles')
        (SCRATCH/(label+'.json')).write_text(json.dumps(total,indent=2,sort_keys=True))
    out = SCRATCH / (label+'.png')
    s.render.filepath = str(out)
    bpy.ops.render.render(write_still=True)
    print(out)
    if plates:
        folder = HERE / 'plates'
        folder.mkdir(exist_ok=True)
        with Image.open(out) as raw:
            image = raw.crop((32,32,raw.width-32,raw.height-32)) if register else raw
            image.save(folder / (label+'.webp'),quality=94,method=6)


if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('plate',nargs='+',choices=['original','transit','west','east','brass','prism','all',*VIEWS[1:]])
    p.add_argument('--settings',type=Path,help='One custom JSON file with transit or a detail view')
    p.add_argument('--width',type=int)
    p.add_argument('--omit',choices=['facets','chart','wear','quiet'],help='Remove one method for comparison')
    p.add_argument('--proof',action='store_true',help='Reproduce the early optics trials')
    p.add_argument('--trial',choices=list(TRIALS),help='Isolate geometry and physics at the default setting')
    p.add_argument('--detail',action='store_true',help='Render the left part of the room gate at native scale')
    p.add_argument('--register',action='store_true',help='18× registered room crop on the 40° division')
    p.add_argument('--joint',action='store_true',help='Use the 5× room gate with the upper opal')
    p.add_argument('--surface',choices=('fired','rough','rolled','glaze','pins','final'),help='Matched crop at 18×')
    p.add_argument('--strip',action='store_true',help='Add a diagnostic reflection strip')
    p.add_argument('--raw',action='store_true',help='Disable denoising on a diagnostic crop')
    p.add_argument('--samples',type=int)
    p.add_argument('--threads',type=int,choices=range(1,5),default=2)
    p.add_argument('--cuda',action='store_true',help='Use the installed CUDA backend for path tracing')
    p.add_argument('--plates',action='store_true',help='Write compact local WebPs into plates/')
    a = p.parse_args()
    if a.settings and (a.plates or len(a.plate)>1 or a.plate[0] not in ('transit',*VIEWS[1:])):
        p.error('Choose one transit or detail view, without --plates')
    if a.trial and (a.settings or a.proof or a.omit or any(v not in ('transit',*VIEWS[1:]) for v in a.plate)):
        p.error('Choose a view of Transit for physical trials')
    if a.joint:
        if a.surface or a.register:
            p.error('Choose one room scale')
        a.register = True
    if a.register and (a.plate!=['room'] or a.detail or a.proof or a.settings or a.width or a.samples):
        p.error('Use room --register at the fixed 18× inspection settings')
    if a.surface and (not a.register or a.trial or a.omit):
        p.error('Choose the 18× room crop for finishes')
    if (a.strip or a.raw) and not a.surface:
        p.error('Inspection options require a surface trial')
    if a.detail and (a.plate!=['room'] or (a.plates and not a.trial)):
        p.error('Use --detail with room only in scratch')
    if a.proof and (a.settings or a.width or a.samples or any(v not in ('transit','crown','room') for v in a.plate)):
        p.error('Matched proofs use transit, crown or room at fixed size and samples')
    if a.omit and any(v not in ('transit','crown','room') for v in a.plate):
        p.error('Use --omit with transit, crown or room')
    if 'all' in a.plate and len(a.plate)>1:
        p.error('Use all by itself')
    if (a.width is not None and a.width < 16) or (a.samples is not None and a.samples < 1):
        p.error('Expected at least 16 pixels and one sample')
    # Only reuse a dependency graph across camera-only changes on the bench.
    # This never carries geometry across a change of preset or room lighting.
    cache = {} if len(a.plate)>1 and set(a.plate)<={'transit',*VIEWS[1:]} and 'room' not in a.plate else None
    for item in (['original','transit','west','east','brass','prism',*VIEWS[1:]] if a.plate==['all'] else a.plate):
        view = item if item in VIEWS else 'full'
        name = item if view=='full' else 'transit'
        width, samples = {'room':(1664,16), 'full':(1152,18)}.get(view,(1152,16))
        if a.proof:
            width, samples = {'room':(960,9), 'full':(736,8), 'crown':(846,10)}[view]
        if a.register:
            width,samples = 1664,12
        if a.surface or a.joint:
            samples = 24
        render(name,view,a.width or width,a.samples or samples,a.threads,a.plates,
               a.settings,a.omit,a.detail or (a.proof and view=='room'),a.proof,a.trial,cache,a.register,a.cuda,
               a.surface,a.strip,a.raw,a.joint)
