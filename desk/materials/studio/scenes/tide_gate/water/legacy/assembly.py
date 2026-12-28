"""Private tight borders in the coordinator's frozen, unmodified hatch-3 scene.

Run by path through -m cycles_device. No scene changes on import.
"""
import argparse
import hashlib
import json
from pathlib import Path
import sys
import time
from types import SimpleNamespace

import bpy

HERE = Path(__file__).resolve().parent
JOINT = Path("D:/Constellate-render-cache/TideGate/joint")
DEFAULT = JOINT/"hatch-3"/"code"
DEST = Path("D:/Constellate-render-cache/TideGate/water/assembly")
VIEWS = {"day":"inlet", "dawn":"inlet", "shelf":"shelf"}


def hashfile(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def passes(scene):
    layer = scene.view_layers[0]
    for key in ("glossy", "transmission"):
        for channel in ("color", "direct", "indirect"):
            setattr(layer, "use_pass_"+key+"_"+channel, True)
    layer.update_render_passes()


def outputs(scene,dest,tag):
    group = scene.compositing_node_group
    render = next(x for x in group.nodes if x.bl_idname=="CompositorNodeRLayers")
    files = []
    for label in ("Glossy Direct","Glossy Indirect","Glossy Color",
                  "Transmission Direct","Transmission Indirect","Transmission Color"):
        key = label[:5]+label.split()[1][:3]
        src = render.outputs[label]
        assert src.enabled, key
        p = group.nodes.new("CompositorNodeOutputFile")
        p.directory, p.file_name = str(dest), tag+"-"+key
        p.format.file_format = "OPEN_EXR_MULTILAYER"
        p.format.color_depth, p.format.exr_codec = "32","NONE"
        p.file_output_items.new("RGBA","Linear")
        group.links.new(src,p.inputs["Linear"])
        files.append(dest/(p.file_name+".exr"))
    return files


def make(expose, mod, tag, dest, pinned, args):
    kind,mode = tag.split("-")
    view = VIEWS[kind]
    mood = 'dawn' if kind=='dawn' else 'day'
    width = 576 if view=='shelf' else 1024
    spec = SimpleNamespace(view=view,width=width,samples=args.samples,seed=1827,bounces=5,
                           ev=0.,lamps=['all'],groups=False,control=[],without=[])
    # The frozen coordinator calls configure immediately after every factory reset.
    s,record = expose.assemble(spec,mood,pinned)
    frozen = args.frozen.resolve()/"scenes"/"tide_gate"
    ref = json.loads((args.reference).read_text(encoding="utf-8"))
    assert record["source"]==ref["source"], "The frozen snapshot differs from model-3/day"
    assert record["device"]==ref["device"]
    before = expose.signatures(s)
    if mode=='base':
        changes = {}
    elif mode=='clear':
        # No change in boundary, spring, seabed or objects. Remove inlet volume only.
        mat = s.objects[record['parts']['water']['surface']].data.materials[0]
        out = next(n for n in mat.node_tree.nodes if n.type=="OUTPUT_MATERIAL")
        mat.node_tree.links.remove(out.inputs["Volume"].links[0])
        changes = dict(inletVolume=False)
    else:
        changes = mod.apply(s,mode)
        if changes['changedLayout']:
            # Private, in-memory fixture only. In a release import layout constants
            # from water.shoal in gardens.soundings instead. No source patches.
            for name in ("Tally marks under the tide","Eelgrass and river stones"):
                mesh=s.objects['T0 · '+name].data
                stride,rem = divmod(len(mesh.vertices),4)
                assert not rem
                for v in mesh.vertices:
                    j=v.index//stride
                    v.co.y += mod.offset(j,v.co.x)
                mesh.update()
    assert expose.signatures(s)==before
    if mood=="day":
        assert not any(record["lights"].values())
        assert not any(o.data.energy for o in s.objects if o.type=='LIGHT'
                       and o.name!=record['natural']['source'])
    r=s.render
    # Pixel rectangle from the upper left. Keep the whole staff foot and shoreline.
    rect = (0,0,576,324) if view=="shelf" else (544,396,1024,576)
    left,top,right,bottom = rect
    h = r.resolution_y
    r.use_border = r.use_crop_to_border = True
    r.border_min_x,r.border_max_x = left/width,right/width
    r.border_min_y,r.border_max_y = (h-bottom)/h,(h-top)/h
    s.render.threads = 4
    split = mode=="base" and view=="inlet"
    if split:
        passes(s)
    expose.compositor(s,dest,tag,(),False)
    extras = outputs(s,dest,tag) if split else []
    record.update(tag=tag,frozen=str(frozen),variant=changes,clip=rect,
                  runner=hashfile(Path(__file__)),variantSource=hashfile(Path(mod.__file__)) if mod else None)
    if args.check:
        print("Prepared",tag,rect,record['variant'])
        return record['device']
    png,raw = dest/(tag+'.png'),dest/(tag+'.exr')
    s.render.filepath = str(png)
    start = time.monotonic()
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError("Render cancelled")
    record.update(wallIncludingQueue=round(time.monotonic()-start,3),
                  files={p.name:hashfile(p) for p in (png,raw,*extras)})
    (dest/(tag+'.json')).write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print("Printed",tag,record["wallIncludingQueue"],flush=True)
    return record["device"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('tags',nargs='+')
    parser.add_argument('--dest',type=Path,default=DEST)
    parser.add_argument('--frozen',type=Path,default=DEFAULT)
    parser.add_argument('--reference',type=Path,default=JOINT/'model-3'/'day.json')
    parser.add_argument('--samples',type=int,default=24)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    sys.path.insert(0,str(args.frozen))
    from scenes.tide_gate import expose
    from scenes.tide_gate.water import module
    assert Path(expose.__file__).resolve().is_relative_to(args.frozen.resolve())
    assert Path(module.__file__).resolve().is_relative_to(args.frozen.resolve())
    assert hashfile(HERE/'module.py') == hashfile(Path(module.__file__))
    mod = None
    if any(t.split('-')[1] not in ('base','clear') for t in args.tags):
        from scenes.tide_gate import water
        water.__path__.append(str(HERE))
        from scenes.tide_gate.water import shoal as mod
        assert Path(mod.__file__).resolve().parent == HERE
    pinned = None
    for tag in args.tags:
        pinned = make(expose,mod,tag,args.dest,pinned,args)


if __name__ == '__main__':
    main()
