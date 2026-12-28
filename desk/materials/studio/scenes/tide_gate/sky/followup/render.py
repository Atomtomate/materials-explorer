"""Tight Cycles panels for the frozen harbour. Every image takes a separate FIFO turn."""
from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter

import bpy
from .. import module as baseline
from .fixture import HERE, SURVEY, load, setup, sha, write

# 1024 × 576 inlet, top-left inclusive and bottom-right exclusive. Preserve ray slopes.
PANELS = {
    # name       contents   crop                       samples per pixel
    "depth":    ("sky",    (720, 24, 944, 216),         96),
    "sketch":   ("sky",    (448,  0,1024, 216),         28),
    "harbour":  ("inlet",  (384,  0,1024, 252),         36),
    "west":     ("inlet",  (  0,  0, 448, 144),         32),
    "ripple":   ("inlet",  (700,344, 984, 468),         64),
}
# Positive occlusion control, used only in the comparison rig.
PLUG = (165, 398, 63, 23, 21, 17)
SOURCE = {p.name:sha(p) for p in (Path(__file__), HERE/"fixture.py", HERE.parent/"module.py")}


def bank(scene, variant):
    if variant in ("base","clear","plug"):
        info = baseline.build(scene, "control" if variant=="clear" else "field")
        if variant == "plug":
            c = bpy.data.collections["sky • Broken bank"]
            baseline._billow(c, c.objects[0].data, "Over the slot", PLUG)
            info.update(plug=PLUG, volumes=len(c.objects))
        return info
    from .. import cumulus
    return cumulus.build(scene, "field", treatment=variant)


def crop(scene, rect):
    r = scene.render
    width, height = r.resolution_x, r.resolution_y
    left, top, right, bottom = rect
    assert 0 <= left < right <= width and 0 <= top < bottom <= height
    r.use_border = r.use_crop_to_border = True
    # Snap to integer pixel boundaries even when the fraction is not exact.
    r.border_min_x, r.border_max_x = left/width, right/width
    r.border_min_y, r.border_max_y = (height-bottom)/height, (height-top)/height


def outputs(host, scene, folder, tag, glossy):
    layer = scene.view_layers[0]
    if glossy:
        layer.use_pass_glossy_color = True
        layer.use_pass_glossy_direct = True
        layer.use_pass_glossy_indirect = True
    host.compositor(scene, folder, tag, (), False)
    paths = [folder/(tag+s) for s in (".exr", ".png")]
    if glossy:
        graph = scene.compositing_node_group
        src = next(n for n in graph.nodes if n.bl_idname=="CompositorNodeRLayers")
        for suffix in ("Direct","Indirect","Color"):
            name = tag + "-" + suffix
            dest = graph.nodes.new("CompositorNodeOutputFile")
            dest.directory,dest.file_name = str(folder),name
            dest.format.file_format = "OPEN_EXR_MULTILAYER"
            dest.format.color_depth,dest.format.exr_codec = "32","NONE"
            dest.file_output_items.new("RGBA","Linear")
            link = src.outputs["Glossy "+suffix]
            assert link.enabled
            graph.links.new(link,dest.inputs["Linear"])
            paths.append(folder/(name+".exr"))
    return paths


def print_frame(host, scene, folder, tag, record, glossy=False):
    png = folder/(tag+".png")
    if any(folder.glob(tag+".*")):
        raise FileExistsError(f"Existing {tag} in {folder}. Use fresh scratch.")
    files = outputs(host,scene,folder,tag,glossy)
    scene.render.filepath = str(png)
    marks = []
    def mark(*_):
        marks.append(perf_counter())
    handlers = bpy.app.handlers
    # The per-frame GPU queue was installed by configure() before our clock.
    handlers.render_pre.append(mark)
    handlers.render_post.append(mark)
    start = perf_counter()
    try:
        if "FINISHED" not in bpy.ops.render.render(write_still=True):
            raise RuntimeError("Render cancelled")
    finally:
        handlers.render_pre.remove(mark)
        handlers.render_post.remove(mark)
    assert len(marks)==2
    record.update(tag=tag, startDelay=round(marks[0]-start,3),
                  renderSeconds=round(marks[1]-marks[0],3),
                  files={f.name:sha(f) for f in files})
    write(folder/(tag+".json"),record)
    print("DONE",tag,record["renderSeconds"],"s excluding queue",flush=True)


def frame(host, folder, tag, pinned):
    panel, variant, mood, limit, seed = tag.split("-")
    contents, rect, spp = PANELS[panel]
    s, rec = setup(host,mood,contents=contents,width=1024,samples=spp,
                   seed=int(seed),limit=int(limit),pinned=pinned)
    sources = SOURCE.copy()
    if variant not in ("base","clear","plug"):
        sources["cumulus.py"] = sha(HERE.parent/"cumulus.py")
    lights = len(bpy.data.lights)
    before = host.signatures(s)
    t = perf_counter()
    info = bank(s,variant)
    build_ms = round(1000*(perf_counter()-t),2)
    assert host.signatures(s)==before and len(bpy.data.lights)==lights
    assert not info["emitters"]
    crop(s,rect)
    rec.update(panel=panel, crop=rect, field=info, buildMs=build_ms,
               survey=SURVEY, studySource=sources, biased=s.cycles.volume_biased)
    print_frame(host,s,folder,tag,rec,panel=="ripple")
    return rec["device"]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    parser.add_argument("tags", nargs="+", help="panel-variant-mood-limit-seed")
    args = parser.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    host,_ = load()
    pinned = None
    for tag in args.tags:
        pinned = frame(host,args.dest.resolve(),tag,pinned)


if __name__=="__main__":
    main()
