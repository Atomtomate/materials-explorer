"""Count the real objects in a clean Tide Gate assembly. No render or scene save."""
from argparse import ArgumentParser, Namespace
from pathlib import Path
import json

from .. import expose
from ..bench import paths


def assemble(mood="dawn"):
    args = Namespace(view="inlet", width=1600, seed=1827, samples=1, bounces=4,
                     lamps=["all"], groups=True, without=[], control=[])
    scene, record = expose.assemble(args, mood)
    scene.render.threads_mode, scene.render.threads = "FIXED", 1
    return scene, record


def parts(scene):
    return [dict(name=o.name, kind=o.type, group=o.users_collection[0].name,
                 data=o.data.name if o.data else None,
                 materials=[s.name for s in o.material_slots], circuit=o.lightgroup,
                 vertices=len(o.data.vertices) if o.type == "MESH" else 0,
                 faces=len(o.data.polygons) if o.type == "MESH" else 0)
            for o in sorted(scene.objects, key=lambda x: x.name)]


COVERS = {"Glass · Hollow crown", "Water · Open tide", "Fluids · Aqua jacket",
          "Fluids · Oil jacket"}


def pick_map(scene, objects, width=480):
    """Cast before and after hiding four clear covers. Keep the outer hits as a mask."""
    front = trace(scene, objects, width, through=False)
    under = trace(scene, objects, width, through=True)
    mask = {i+1 for i, o in enumerate(objects) if o["name"] in COVERS}
    assert len(mask) == len(COVERS)
    skin = []
    for k,n in zip(front["runs"][::2],front["runs"][1::2]):
        key = k if k in mask else 0
        if skin and skin[-2] == key:
            skin[-1] += n
        else:
            skin.extend((key, n))
    assert set(skin[::2])==mask|{0}
    under["covers"] = skin
    return under


def trace(scene, objects, width, through):
    import bpy
    from mathutils import Vector
    height = width*9//16
    hidden = []
    try:
        for obj in scene.objects:
            if obj.type != "MESH" or obj.hide_viewport:
                continue
            if ((through and obj.name in COVERS) or
                    not any(paths.opaque(m) for m in obj.data.materials)):
                obj.hide_viewport = True
                hidden.append(obj)
        bpy.context.view_layer.update()
        deps = bpy.context.evaluated_depsgraph_get()
        camera = scene.camera
        orient, eye = camera.matrix_world.to_3x3(), camera.matrix_world.translation
        step = camera.data.sensor_width / (camera.data.lens * width)
        lookup = {o["name"]:i+1 for i,o in enumerate(objects)}
        counts = [0]*(len(objects)+1)
        runs = []
        for y in range(height):
            for x in range(width):
                ray = orient @ Vector(((x+.5-width/2)*step,(height/2-y-.5)*step,-1))
                hit = scene.ray_cast(deps, eye, ray.normalized(), distance=camera.data.clip_end)
                k = lookup[hit[4].name] if hit[0] else 0
                counts[k] += 1
                if runs and runs[-2] == k:
                    runs[-1] += 1
                else:
                    runs.extend((k, 1))
        for obj,count in zip(objects,counts[1:]):
            obj["samples"] = count
        assert not any(counts[lookup[o.name]] for o in hidden)
        return dict(width=width, height=height, runs=runs)
    finally:
        for o in hidden:
            o.hide_viewport = False
        bpy.context.view_layer.update()


def sightlines(scene, record):
    import bpy
    bpy.context.view_layer.update()
    bank = list(paths.visible_shells(scene, bpy.context.evaluated_depsgraph_get()))
    key = record["natural"]
    return dict(sun=paths.sun(scene, bank, key["azimuth"], key["elevation"]),
                targets=paths.channel(scene, bank))


def survey():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    parser.add_argument("--pick", action="store_true")
    args = parser.parse_args()
    scene, record = assemble()
    data = dict(mood=record["mood"], version=record["version"], source=record["source"],
                camera=record["camera"], parts=parts(scene), paths=sightlines(scene, record))
    if args.pick:
        data["map"] = pick_map(scene, data["parts"])
    args.dest.write_text(json.dumps(data, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
    print(len(data['parts']), "named objects.", data['paths']['sun'])


if __name__ == "__main__":
    survey()
