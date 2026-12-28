"""Separate gate masking from the cloud test. No wave, shader or light changes."""
from argparse import ArgumentParser
from collections import Counter
from importlib import import_module
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from . import cone
from .fixture import setup, load, sha, write, SURVEY
from .optics import spiral


def mechanism(paths,meshes):
    """Find pixels on the brass mechanism and neighbouring empty ground.

    The windows are fixed in the inlet projection. A 3 by 3 geometric raster
    keeps antialiased boundary pixels out of the comparison. Sampling the
    same geometry in all three moods avoids selecting by rendered brightness.
    """
    gate = [m for m in meshes if m[0].endswith("Celestial gate")]
    assert len(gate)==1
    eye = Vector(cone.EYE)
    occupied = {}
    def gate_pixel(x,y):
        hits = 0
        for i in (-1,0,1):
            for j in (-1,0,1):
                u = (x+.5+i/3-512)*1.125/1024
                v = (288-y-.5-j/3)*1.125/1024
                d = Vector((u*(1+.012**2)**.5,1-.012*v,.012+v)).normalized()
                hits += int(paths.trace(gate,eye,d)[0] is not None)
        return hits
    for y in range(129,215):
        for x in range(741,863):
            occupied[x,y] = gate_pixel(x,y)
    metal, ground = set(),set()
    for (x,y),hits in occupied.items():
        if hits!=9 or not (747<=x<857 and 135<=y<209):
            continue
        for u,v in ((x+4,y),(x-4,y),(x,y+4),(x,y-4)):
            if all(occupied[u+i,v+j]==0 for i in (-1,0,1) for j in (-1,0,1)):
                metal.add((x,y))
                ground.add((u,v))
    assert metal and ground
    return dict(metal=sorted(metal),sky=sorted(ground))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest",type=Path)
    folder = parser.parse_args().dest
    folder.mkdir(exist_ok=True,parents=True)
    file = folder/"visibility.json"
    if file.exists():
        raise FileExistsError(file)
    host,_ = load()
    paths = import_module("_t2_frozen.bench.paths")
    s,rec = setup(host,"dawn",contents="survey",width=1440,samples=1,seed=1827,limit=5)
    all_meshes = list(paths.visible_shells(s, bpy.context.evaluated_depsgraph_get()))
    other = [b for b in all_meshes if b[0]!="Water · Open tide"]
    assert len(other)+1 == len(all_meshes)
    eye = Vector(cone.EYE)
    spot = Vector(cone.glint())
    # Remove the moving sea boundary for the two *flat* reference tests.
    def hit(p,d,bank):
        return paths.trace(bank,p,d)[0] or "clear"
    record = dict(reference=SURVEY,source=rec["source"],deviceConfigured=rec["device"],
                  probe=sha(Path(__file__)),rows=[])
    for n in (197,4096):
        dirs = spiral(n)
        cam,receiver,mirror = Counter(), Counter(), Counter()
        for d in dirs:
            v = Vector(d)
            cam[hit(eye,v,all_meshes)] += 1
            receiver[hit(spot,v,other)] += 1
            at = Vector(cone.MIRROR-cone.MIRROR[2]/d[2]*d)
            delta = at-eye
            first = paths.trace(other,eye,delta.normalized(),delta.length)[0]
            mirror[("near "+first) if first else hit(at,v,other)] += 1
        row = dict(n=n,camera=cam,water=receiver,mirror=mirror)
        record["rows"].append(row)
        print(row,flush=True)
    record["mechanism"] = mechanism(paths,all_meshes)
    write(file,record)


if __name__=="__main__":
    main()
