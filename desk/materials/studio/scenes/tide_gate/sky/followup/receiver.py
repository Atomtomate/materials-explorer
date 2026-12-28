"""Direct solar test at 22.5°. Matte sea-level plane and a raised patch by the louvre."""
from argparse import ArgumentParser
from pathlib import Path
import bpy
from .fixture import HERE, load, setup, sha, SURVEY
from .render import print_frame
from . import crests


def patch(scene, material, name, x, y, z, w, h):
    mesh = bpy.data.meshes.new(name)
    mesh.from_pydata([(x-w,y-h,z),(x+w,y-h,z),(x+w,y+h,z),(x-w,y+h,z)],[],[(0,1,2,3)])
    mesh.update()
    mesh.materials.append(material)
    scene.collection.objects.link(bpy.data.objects.new(name,mesh))


def frame(host, dest, variant, pinned):
    s,record = setup(host,"dawn",contents="sky",width=384,samples=128,seed=1827,limit=0,pinned=pinned)
    s.cycles.max_bounces = 0
    s.render.resolution_y = 192
    s.camera.data.type,s.camera.data.ortho_scale = "ORTHO",32
    s.camera.location,s.camera.rotation_euler = (0,5,6),(0,0,0)
    tree = s.world.node_tree
    tree.nodes.clear()
    bg = tree.nodes.new("ShaderNodeBackground")
    bg.inputs["Strength"].default_value = 0.
    tree.links.new(bg.outputs[0],tree.nodes.new("ShaderNodeOutputWorld").inputs["Surface"])
    matte = bpy.data.materials.new("T2 • receiver")
    g = matte.node_tree
    g.nodes.clear()
    diffuse = g.nodes.new("ShaderNodeBsdfDiffuse")
    diffuse.inputs["Color"].default_value = (1,1,1,1)
    diffuse.inputs["Roughness"].default_value = 0
    g.links.new(diffuse.outputs[0],g.nodes.new("ShaderNodeOutputMaterial").inputs["Surface"])
    patch(s,matte,"Sea level",0,5,0,17,9)
    patch(s,matte,"Hatch altitude",-1,-.5,1.02,.5,.5)
    if variant=="plug":
        from . import slot
        info = slot.bank(s)
        sources = slot.inputs()
    elif variant in ("tight","ledge"):
        from .. import tight
        info = tight.build(s,treatment="ledge" if variant=="ledge" else "spire")
        sources = {**crests.sources("spire"),"tight.py":sha(HERE.parent/"tight.py")}
    else:
        info = crests.bank(s,variant)
        sources = crests.sources(variant)
    sources["receiver.py"] = sha(Path(__file__))
    assert len(bpy.data.lights)==1
    record.update(view="overhead",camera=dict(at=[0,5,6],direction=[0,0,-1],span=32),
                  size=[384,192],crop=[0,0,384,192],panel="meter",field=info,
                  backdrop="black",maxBounces=0,survey=SURVEY,studySource=sources,
                  biased=s.cycles.volume_biased)
    print_frame(host,s,dest,"meter-"+variant,record)
    return record["device"]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest",type=Path)
    parser.add_argument("cases",nargs="+",choices=("base","clear","plug","crown","tight","ledge",*crests.VARIANTS))
    args = parser.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    host,_ = load()
    pinned = None
    for case in args.cases:
        pinned = frame(host,args.dest,case,pinned)


if __name__=="__main__":
    main()
