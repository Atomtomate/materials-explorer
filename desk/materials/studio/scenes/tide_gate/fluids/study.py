"""Isolated Cycles tests. From studio run python -B -u -m cycles_device -m scenes.tide_gate.fluids.study DEST CASE ..."""
import argparse
from hashlib import sha256
import json
from math import cos, radians, sin
from pathlib import Path
from time import monotonic

import bpy
import cycles_device
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

from concepts.transport.bench.run import prepare, compositor
from . import module as m
from . import chart

HERE = Path(__file__).parent
VIEWS = ("field", "control", "off", "day", "night", "angle", "flat", "solid",
         "native", "native-day", "native-night")
CHARTS = ("square", "slant")


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


SOURCE = {p.name:digest(p) for p in (Path(m.__file__), Path(__file__), Path(chart.__file__))}
SOURCE['../../../concepts/transport/bench/run.py'] = digest(Path(prepare.__code__.co_filename))


def camera(scene, eye, aim):
    data = bpy.data.cameras.new("Study")
    cam = bpy.data.objects.new("Camera", data)
    scene.collection.objects.link(cam)
    scene.camera = cam
    cam.location = eye
    cam.rotation_euler = (Vector(aim)-Vector(eye)).to_track_quat('-Z', 'Y').to_euler()
    data.lens, data.sensor_width, data.sensor_fit = 32, 36, 'HORIZONTAL'
    bpy.context.view_layer.update()
    return cam


def key(scene, mood):
    az, el, power, rgb, sky = {
        'dawn': (25, 8.2, 4.8, (1, .68, .385), (.17, .30, .56)),
        'day': (55, 53, 6, (1, .94, .84), (.48, .63, .93)),
        'night': (115, 36, .34, (.50, .68, 1), (.018, .036, .088))
    }[mood]
    sky_fill(scene, sky)
    src = bpy.data.lights.new("Key", "SUN")
    src.energy, src.color, src.angle = power, rgb, radians(.65)
    a, e = radians(az), radians(el)
    sun = bpy.data.objects.new("Key", src)
    scene.collection.objects.link(sun)
    sun.rotation_euler = Vector((sin(a)*cos(e), cos(a)*cos(e), sin(e))).to_track_quat('Z','Y').to_euler()


def sky_fill(scene, rgb):
    scene.world.use_nodes = True
    tree = scene.world.node_tree
    tree.nodes.clear()
    bg = tree.nodes.new('ShaderNodeBackground')
    bg.inputs['Color'].default_value = (*rgb, 1)
    bg.inputs['Strength'].default_value = 1
    tree.links.new(bg.outputs[0], tree.nodes.new('ShaderNodeOutputWorld').inputs['Surface'])


def point(x, v, h):
    return m.FRAME @ Vector((x*.001, v*.001, h*.001))


def gauge(scene, case, scale):
    mood = case.split('-')[-1] if case.endswith(('day','night')) else 'dawn'
    scene["tideMood"], scene["tidePilot"] = mood, case!='off'
    key(scene, mood)
    parts = m._Parts(scene, "Isolated stand")
    parts.plaque("Pedestal", (175,-197,1380), (525,38,580),
                 m._finish("Pedestal blue", (.009,.037,.14),.29), 6, 40)
    parts.plaque("Sill", (175,-300,1197), (525,500,24),
                 m._finish("Dark sill", (.085,.04,.019),.41), 3)
    parts.turn("Connection", (-90,-260,1264), [(9,0),(9,143)],
               m._finish("Feed copper", (.74,.235,.084),.28,.9), "u")
    state = 'control' if case=='control' else 'field'
    rec = m._assemble(scene, state, rise=case!='flat', bubbles=case!='solid')
    target = point(178,-275,1385)
    cam = (camera(scene, point(-1422,-3046,1770), target) if case=='angle'
           else camera(scene, (0,-3.4,1.64), (0,15,1.8608)))
    def uv(p):
        return world_to_camera_view(scene, cam, p)[:2]
    r = scene.render
    factor = 1 if case.startswith("native") else scale
    r.resolution_x, r.resolution_y = 1600*factor, 900*factor
    u, v = uv(target)
    left, bottom = round(u*1600)-75, round(v*900)-95
    r.use_border = r.use_crop_to_border = True
    r.border_min_x, r.border_max_x = (left+.01)/1600, (left+150+.01)/1600
    r.border_min_y, r.border_max_y = (bottom+.01)/900, (bottom+190+.01)/900
    def pixel(x,v,z):
        a,b = uv(point(x,v,z))
        return [round((a*1600-left)*factor,3), round((bottom+190-b*900)*factor,3)]
    rec['roi'] = {k:pixel(*p) for k,p in {
        'oil': (247,-310,1386), 'aqua': (161,-304,1327), 'jewel': (102,-274,1321),
        'pilot': (102,-290,1400), 'scale': (198,-293,1407),
        'oilTop': (247,-290,1421), 'aquaTop': (161,-287,1358),
        'bubble': (256,-293,1341)
    }.items()}
    return [150*factor,190*factor], rec


def render(folder, case, scale, samples, seed, pinned):
    scene = prepare(1600, samples)
    dev = cycles_device.configure(scene, pinned['backend'] if pinned else None)
    if pinned and pinned != dev:
        raise RuntimeError("Device changed")
    scene.cycles.seed = seed
    scene.cycles.volume_bounces = 0
    scene.cycles.caustics_reflective = scene.cycles.caustics_refractive = False
    if case in CHARTS:
        size, rec = chart.chart(scene, case, scale)
    else:
        size, rec = gauge(scene, case, scale)
    compositor(scene, folder, case)
    scene.render.filepath = str(folder/(case+'.png'))
    t0 = monotonic()
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError("Cancelled")
    seconds = round(monotonic()-t0, 2)
    record = dict(case=case, parameters=rec, size=size, samples=samples, seed=seed, device=dev,
                  blender=bpy.app.version_string, secondsIncludingQueue=seconds,
                  source=SOURCE,
                  raw=digest(folder/(case+'.exr')), png=digest(folder/(case+'.png')))
    (folder/(case+'.json')).write_text(json.dumps(record, indent=2)+'\n', encoding='utf8')
    print(case, seconds, rec)
    return dev


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    parser.add_argument("cases", nargs="+", choices=VIEWS+CHARTS+("all",))
    parser.add_argument("--scale", type=int, choices=range(1,7), default=4)
    parser.add_argument("--samples", type=int, default=48)
    parser.add_argument("--seed", type=int, default=173)
    args = parser.parse_args()
    folder = args.dest.resolve()
    folder.mkdir(exist_ok=True, parents=True)
    pinned = None
    for case in (VIEWS+CHARTS if args.cases==['all'] else args.cases):
        pinned = render(folder, case, args.scale, args.samples, args.seed, pinned)


if __name__ == "__main__":
    main()
