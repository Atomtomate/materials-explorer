"""Isolated Cycles tests. Run via cycles_device from the Studio root."""
import argparse
import hashlib
import json
from math import cos, radians, sin
from pathlib import Path
import time

import bpy
import cycles_device
from mathutils import Vector
from concepts.transport.bench.run import prepare, compositor
from . import module as water
from . import optics

DEST = Path("D:/Constellate-render-cache/TideGate/water")
CASE = ('control','pure','mouth','loss','still','field','drift','quiet','spring',
        'paths','focus')


def camera(s, at, aim, width=None):
    lens = bpy.data.cameras.new("Isolated camera")
    lens.clip_start, lens.clip_end = .01, 600
    lens.lens, lens.sensor_width, lens.sensor_fit = 32, 36, "HORIZONTAL"
    if width:
        lens.type, lens.ortho_scale = "ORTHO", width
    cam = bpy.data.objects.new(lens.name, lens)
    s.collection.objects.link(cam)
    cam.location = at
    cam.rotation_euler = (Vector(aim)-Vector(at)).to_track_quat('-Z','Y').to_euler()
    s.camera = cam


def sun(s, az=25., elevation=8.2, rgb=(1.,.68,.385), energy=4.8):
    data = bpy.data.lights.new("Test sun", "SUN")
    data.angle, data.energy, data.color = radians(.65), energy, rgb
    lamp = bpy.data.objects.new(data.name, data)
    s.collection.objects.link(lamp)
    a, e = radians(az), radians(elevation)
    lamp.location = (sin(a)*cos(e), cos(a)*cos(e), sin(e))
    lamp.rotation_euler = (-lamp.location).to_track_quat('-Z','Y').to_euler()
    return data


def harbour(s, tag, width):
    r = s.render
    camera(s, (0,-3.4,1.64), (0,15,1.8608))
    s.world.color = (.17,.30,.56)
    s.world.use_nodes = True
    world = s.world.node_tree
    world.nodes.clear()
    bg = world.nodes.new('ShaderNodeBackground')
    bg.inputs['Color'].default_value = (.17,.30,.56,1.)
    bg.inputs['Strength'].default_value = 1.
    world.links.new(bg.outputs[0],world.nodes.new('ShaderNodeOutputWorld').inputs['Surface'])
    sun(s)
    r.use_border = r.use_crop_to_border = True
    if tag in ('quiet','spring'):
        r.resolution_x, r.resolution_y = 5*width, 5*width*9//16
        r.border_min_x, r.border_max_x = .285, .485
        r.border_min_y, r.border_max_y = .28, .44
        # A non-emitting striped witness, one solid crossing the surface.
        # Kept to the right of the spring, outside the two photometric windows.
        from concepts.transport.bench import table
        dark = water._stone("Bench · blue", (.018,.054,.14))
        ivory = water._stone("Bench · bone", (.83,.74,.5))
        for i in range(10):
            table.box(ivory if i%2 else dark,(-735,13300,-425+i*150),(111,111,150))
    else:
        r.resolution_x, r.resolution_y = 2*width, 2*width*9//16
        r.border_min_x, r.border_max_x = .5, 1
        r.border_min_y, r.border_max_y = 0, .4
    s["tideMood"] = "dawn"
    if tag == 'control':
        return water.build(s, 'control')
    if tag in ('field','drift','spring','quiet'):
        s['tideWaterTime'] = .47 if tag=='drift' else 0.
        info = water.build(s)
        if tag == 'quiet':
            for obj in s.objects:
                if obj.name.startswith(water.PREFIX+'Spring '):
                    obj.hide_render = True
            info['plumeHidden'] = True
        return info
    a, b = {
        'pure': (optics.PURE_A, optics.PURE_B),
        'mouth': (optics.MOUTH_A, optics.PURE_B),
        'loss': (tuple(i+j for i,j in zip(water.INLET_A,water.INLET_B)), optics.ZERO),
        'still': (water.INLET_A, water.INLET_B),
    }[tag]
    return water._assemble(s, tag, moving=False, absorption=a, scatter=b,
                           g=0 if tag in ('pure','mouth') else water.G,
                           spring=tag in ('loss','still'))


def paths(s, width):
    """Matched beams with no interface, no scattering, no returning light."""
    from concepts.transport.bench import table
    camera(s, (0,0,1), (0,0,-1), 4.)
    s.world = None
    m, new, link, out = water._mat("Bench · neutral radiance")
    disk = new("ShaderNodeEmission")
    disk.inputs["Color"].default_value = (1,1,1,1)
    disk.inputs["Strength"].default_value = 1.
    link(disk.outputs[0], out.inputs["Surface"])
    lengths = (.14, .93, 3., 5.)
    rows = (optics.ZERO, optics.PURE_A, optics.MOUTH_A, water.INLET_A)
    for j, a in enumerate(rows):
        liquid, new, link, out = water._mat("Bench · "+str(j))
        water._volume(new, link, out, a, optics.ZERO, 0)
        y = (1.5-j)*562.5
        for i, d in enumerate(lengths):
            x = (i-1.5)*1000
            if j:
                table.box(liquid, (x,y,-d*500), (900,530,d*1000))
            # At least 10 mm of air between the target and the volume.
            table.box(m, (x,y,-d*1000-12), (784,394,4))
    return dict(columns_m=lengths, rows_m_inv=rows, scattering=0, ior=1,
                reference="Top row, guard between patches")


def focus(s, width):
    """Three isolated strips of water under one overhead sun. No bulk volume."""
    camera(s, (0,0,-.08), (0,0,-.7), 1.4)
    s.world = None
    sun(s, 0.,90., (1,1,1), 2.8).cycles.is_caustics_light = True
    s.cycles.caustics_refractive = True
    glass = water._water(0,False,optics.ZERO,optics.ZERO,0,False)
    matte, new, link, out = water._mat("Bench · matte")
    diff = new("ShaderNodeBsdfDiffuse")
    diff.inputs["Color"].default_value = (.77,.77,.77,1)
    link(diff.outputs[0],out.inputs["Surface"])
    f = water._object(s.collection, "Bench · receiver", [(-2,-2,-.7),(2,-2,-.7),
                     (2,2,-.7),(-2,2,-.7)], [(0,1,2,3)], [matte])
    f.cycles.is_caustics_receiver = True
    for j, shift in enumerate((0., 0., .0875)):
        verts, faces = [], []
        y0, y1 = (.13125, -.13125, -1)[j], (1, .13125, -.13125)[j]
        for i in range(513):
            x = (i-256)*2.8/512
            z = .012*cos(2*3.141592653589793*(x-shift)/.35) if j else 0
            verts.extend(((x,y0,z),(x,y1,z)))
            if i:
                a = 2*i
                faces.append((a-2,a,a+1,a-1))
        obj = water._object(s.collection,"Bench · wave "+str(j), verts, faces, [glass])
        obj.data.polygons.foreach_set('use_smooth', [True]*len(faces))
        obj.cycles.is_caustics_caster = True
    return dict(shift_m=.0875, wavelength_m=.35, amplitude_m=.012, depth_m=.70,
                width_m=1.4, ior=water.IOR, sunAngle_deg=.65, rows=["flat","crest","shift"])


def make(dest, tag, width, samples, pin, seed):
    s = prepare(width, samples)
    device = cycles_device.configure(s, pin['backend'] if pin else None)
    if pin and device != pin:
        raise RuntimeError("Device changed within the series")
    s.cycles.seed = seed
    s.cycles.max_bounces, s.cycles.volume_bounces = 10, 3
    s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
    s.render.threads = 4
    if tag in ('paths','focus'):
        params = (paths if tag=='paths' else focus)(s,width)
    else:
        params = harbour(s, tag, width)
        params['treadProbes'] = optics.probes(water.STAIRS,water.SKEW,
            params['absorption_m_inv'],params['scattering_m_inv'])
        params['plumeUV'] = optics.sight(*water.MOUTH)['uv']
    source = {p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in
              [Path(f) for f in (__file__,water.__file__,optics.__file__)]}
    compositor(s, dest, tag)
    png, raw = dest/(tag+'.png'), dest/(tag+'.exr')
    s.render.filepath = str(png)
    start = time.monotonic()
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError('Render cancelled')
    recorded = dict(tag=tag, parameters=params, device=device,
        version=bpy.app.version_string, width=width, seed=s.cycles.seed, samples=samples,
        volumeBounces=s.cycles.volume_bounces, seconds=round(time.monotonic()-start,3),
        source=source,
        files={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (png,raw)})
    (dest/(tag+'.json')).write_text(json.dumps(recorded,indent=2)+'\n', encoding='utf-8')
    print("Printed",tag,recorded["seconds"],"s incl. queue",flush=True)
    return device


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tags', nargs='+', choices=CASE)
    parser.add_argument('--dest', type=Path, default=DEST)
    parser.add_argument('--width', type=int, default=640)
    parser.add_argument('--samples', type=int, default=32)
    parser.add_argument('--seed', type=int, default=173)
    args = parser.parse_args()
    assert args.width % 80 == 0 and args.samples > 0
    args.dest.mkdir(exist_ok=True, parents=True)
    pin = None
    for tag in args.tags:
        pin = make(args.dest,tag,args.width,args.samples,pin,args.seed)


if __name__ == '__main__':
    main()
