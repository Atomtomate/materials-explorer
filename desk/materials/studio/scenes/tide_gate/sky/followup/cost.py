"""Clip empty corners. Compare both lit crests and a camera transmission witness."""
from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter
import bpy
import cycles_device
from .. import tight, spire
from . import boundary, crests, opacity, render
from .contract import tree_signature
from .fixture import HERE, SURVEY, load, setup, sha, write


def inputs():
    files = {**crests.sources("spire"),"cost.py":sha(Path(__file__))}
    for p in (HERE.parent/"tight.py",HERE/"boundary.py",HERE/"opacity.py",HERE/"contract.py",
              HERE/"cone.py"):
        files[p.name] = sha(p)
    return files


def geometry(folder):
    record = dict(reference=SURVEY,source=inputs(),crops={})
    record["coincidences"] = boundary.coincidences(spire.BANK)
    assert record["coincidences"]["tight"]["facePairs"]==0
    record["ledge"] = boundary.coincidences(tight.ledge(spire.BANK))
    assert record["ledge"]["tight"]["facePairs"]==0
    sphere = opacity.rays(1024).reshape(288,1024,3)
    for panel in ("harbour","depth"):
        l,t,r,b = render.PANELS[panel][1]
        d = sphere[t:b,l:r].reshape(-1,3)
        record["crops"][panel] = boundary.coverage(spire.BANK,d)
    for mood in ("dawn","day","night"):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = bpy.context.scene
        s.render.engine = "CYCLES"
        record["device"] = cycles_device.configure(s)
        s["tideMood"] = mood
        assert tight.build(s,"control")["volumes"]==0 and not s.objects
        meta = tight.build(s)
        assert meta["emitters"]==0 and meta["boundaryFaces"]==50
        mesh = s.objects[0].data
        assert len(mesh.vertices)==96 and len(mesh.polygons)==50 and len(mesh.edges)==144
        assert len(s.objects)==len(spire.BANK)
        for obj,row in zip(s.objects,spire.BANK):
            assert obj.data==mesh and tuple(obj.location)+tuple(obj.scale)==row
        assert all(face.normal.dot(face.center)>=1-2e-6 for face in mesh.polygons)
        ones = tree_signature(mesh.materials[0].node_tree)
        spire.build(s)
        reference, = [m for m in bpy.data.meshes if m!=mesh]
        assert ones==tree_signature(reference.materials[0].node_tree)
        before = set(s.collection.children)
        extra = tight.build(s,treatment="ledge")
        group, = set(s.collection.children)-before
        assert extra["treatment"]=="ledge" and extra["emitters"]==0
        assert ones==tree_signature(group.objects[0].data.materials[0].node_tree)
        for obj,row in zip(group.objects,tight.ledge(spire.BANK)):
            assert tuple(obj.location)+tuple(obj.scale)==row
    write(folder/"boundary.json",record)
    print("PASS · closed hull, unchanged geometry transforms and density",record["crops"],flush=True)


def transmission(scene,rec):
    # Keep the actual scatter material. A white primary miss is worth one.
    # All scattered paths terminate in black, with zero incident lighting.
    assert len(bpy.data.lights)==1
    bpy.data.lights[0].energy = 0.
    scene.cycles.max_bounces = 0
    tree = scene.world.node_tree
    tree.nodes.clear()
    bg = tree.nodes.new("ShaderNodeBackground")
    bg.inputs["Color"].default_value = (1,1,1,1)
    paths = tree.nodes.new("ShaderNodeLightPath")
    visible = tree.nodes.new("ShaderNodeMath")
    visible.operation,visible.use_clamp = "SUBTRACT",True
    tree.links.new(paths.outputs["Is Camera Ray"],visible.inputs[0])
    tree.links.new(paths.outputs["Is Shadow Ray"],visible.inputs[1])
    tree.links.new(visible.outputs[0],bg.inputs["Strength"])
    tree.links.new(bg.outputs[0],tree.nodes.new("ShaderNodeOutputWorld").inputs["Surface"])
    rec["natural"].update(energy=0,environment="white camera miss only")
    rec.update(maxBounces=0,backdrop="unscattered paths only")


def frame(host,folder,tag,pinned):
    panel,variant,mood,limit,seed = tag.split("-")
    if panel=="chord":
        assert variant in ("spire","tight") and mood=="day" and limit=="0"
        contents,rect,spp = "sky",(848,8,944,72),384
    else:
        assert variant in ("tight","ledge")
        contents,rect,spp = render.PANELS[panel]
    s,rec = setup(host,mood,contents=contents,width=1024,samples=spp,
                  seed=int(seed),limit=int(limit),pinned=pinned)
    if panel=="chord":
        transmission(s,rec)
    held = host.signatures(s),len(bpy.data.lights)
    start = perf_counter()
    if variant=="spire":
        meta = spire.build(s)
    else:
        meta = tight.build(s,treatment="ledge" if variant=="ledge" else "spire")
    elapsed = round(1000*(perf_counter()-start),2)
    assert held==(host.signatures(s),len(bpy.data.lights))
    render.crop(s,rect)
    rec.update(panel=panel,crop=rect,field=meta,buildMs=elapsed,
               survey=SURVEY,studySource=inputs(),biased=s.cycles.volume_biased)
    render.print_frame(host,s,folder,tag,rec,panel=="ripple")
    return rec["device"]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest",type=Path)
    parser.add_argument("tags",nargs="*")
    args = parser.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    host,_ = load()
    if not args.tags:
        geometry(args.dest)
        return
    pinned = None
    for tag in args.tags:
        pinned = frame(host,args.dest.resolve(),tag,pinned)


if __name__=="__main__":
    main()
