"""A positive control. Add one lobe with no new coincident face on the original bank."""
from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter
import bpy
from .. import module as base, tight
from . import render
from .fixture import HERE, SURVEY, load, setup, sha


def inputs():
    return {**render.SOURCE,"tight.py":sha(HERE.parent/"tight.py"),"slot.py":sha(Path(__file__))}


def check(vertices,faces):
    # Every old face is axis-aligned. Only an axial face of this new hull
    # could be coplanar. The coordinates and transforms are binary fractions.
    pos = render.PLUG
    world = [tuple(c+x*r for x,r,c in zip(p,pos[3:],pos)) for p in vertices]
    axial = 0
    for face in faces:
        pts = [world[i] for i in face]
        l,r = tuple(map(min,zip(*pts))),tuple(map(max,zip(*pts)))
        for k in range(3):
            if l[k]!=r[k]:
                continue
            axial += 1
            for box in base.BANK:
                if abs(l[k]-box[k])==box[k+3]:
                    assert any(l[j]>box[j]+box[j+3] or r[j]<box[j]-box[j+3] for j in range(3)),box
    assert axial==6


def bank(scene):
    info = base.build(scene)
    group = scene.collection.children["sky • Broken bank"]
    original = group.objects[0].data
    vertices,faces = tight.mesh_data()
    check(vertices,faces)
    mesh = bpy.data.meshes.new("sky • Boundary for one added test cloud")
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    mesh.materials.append(original.materials[0])
    added = base._billow(group,mesh,"Over the slot",render.PLUG)
    assert tuple(added.location)+tuple(added.scale)==render.PLUG
    assert all(o.data==original and tuple(o.location)+tuple(o.scale)==box
               for o,box in zip(group.objects,base.BANK))
    info.update(plug=render.PLUG,plugBoundary=len(faces),newFacePairs=0,volumes=len(group.objects))
    return info


def frame(host,folder,tag,pinned):
    panel,variant,mood,limit,seed = tag.split("-")
    assert variant=="plug" and mood=="dawn"
    contents,rect,spp = render.PANELS[panel]
    s,rec = setup(host,mood,contents=contents,width=1024,samples=spp,
                  seed=int(seed),limit=int(limit),pinned=pinned)
    held = host.signatures(s),len(bpy.data.lights)
    start = perf_counter()
    meta = bank(s)
    elapsed = round(1000*(perf_counter()-start),2)
    assert held==(host.signatures(s),len(bpy.data.lights)) and not meta["emitters"]
    render.crop(s,rect)
    rec.update(panel=panel,crop=rect,field=meta,buildMs=elapsed,
               survey=SURVEY,studySource=inputs(),biased=s.cycles.volume_biased)
    render.print_frame(host,s,folder,tag,rec,panel=="ripple")
    return rec["device"]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest",type=Path)
    parser.add_argument("tags",nargs="+",help="panel-plug-dawn-limit-seed")
    args = parser.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    host,_ = load()
    pinned = None
    for tag in args.tags:
        pinned = frame(host,args.dest.resolve(),tag,pinned)


if __name__=="__main__":
    main()
