"""Measure two silhouette clearances in the inlet projection. No render."""
from argparse import ArgumentParser
from importlib import import_module
from pathlib import Path
import bpy
import cycles_device
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from . import cone,next_host
from .fixture import load, HERE, SURVEY, read, sha, write

# Top left in 1024 x 576. Targets are isolated by their actual BVH.
BOXES = {"arm":(766,72,791,101),"needle":(911,62,929,84),"orb":(901,84,940,114)}


def silhouettes(package,nested):
    port = import_module(package+".port")
    limb = import_module(package+".transit") if nested else port
    hull = import_module(package+".joinery").Hull
    h = hull(None,{},"Arm")
    limb.rings(h)
    arm = BVHTree.FromPolygons(h.pts,h.faces)
    h = hull(None,{},"Pier")
    if nested:
        port.pier(h,30.8,True)
    else:
        port.pier(h,30.8)
    pier = BVHTree.FromPolygons(h.pts,h.faces)
    eye = Vector(cone.EYE)
    result = {}
    for key,(l,t,r,b) in BOXES.items():
        bvh = arm if key=="arm" else pier
        def crosses(x,y):
            u,v = (x-512)*1.125/1024,(288-y)*1.125/1024
            d = Vector((u*(1+.012**2)**.5,1-.012*v,.012+v)).normalized()
            return bvh.ray_cast(eye,d,100)[0] is not None
        points = []
        for y in range(t,b):
            for x in range(l,r):
                occupied = sum(crosses(x+.5+i/3,y+.5+j/3) for i in (-1,0,1) for j in (-1,0,1))
                if occupied>=5:
                    points.append((x,y))
        assert points,key
        if key=="arm":
            end = max(p[0] for p in points)
            assert end<r-1
            points = [p for p in points if p[0]>=end-4]
        result[key] = points
    return result


def distance(image,points,level):
    # Return the minimum centre-to-centre distance capped at 40 pixels.
    # A zero means the cloud would lie directly behind at least one sample.
    x,y = np.array(points).T
    l,t = int(x.min())-40,int(y.min())-40
    cy,cx = np.where(image[t:y.max()+41,l:x.max()+41]>=level)
    if not len(cx):
        return 40.
    dx,dy = (cx+l)-x[:,None],(cy+t)-y[:,None]
    return float(min(40,np.sqrt((dx*dx+dy*dy).min())))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("analysis",type=Path)
    folder = parser.parse_args().analysis
    path = folder/"spacing.json"
    if path.exists():
        raise FileExistsError(path)
    host,_ = load()
    candidate,_ = next_host.load(geometry=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    device = cycles_device.configure(scene)
    metadata = read(folder/"opacity.json")
    assert metadata["reference"]==SURVEY
    record = dict(reference=SURVEY,model5=next_host.CAPTURE["sun"],configured=device,boxes=BOXES,
                  source={p.name:sha(p) for p in (Path(__file__),Path(next_host.__file__),
                          Path(cone.__file__),HERE/"fixture.py")},opacity=sha(folder/"opacity.json"),masks={})
    for name,mod,flag in (("original",host,False),("nested",candidate,True)):
        pixels = silhouettes(mod.__package__,flag)
        for part,points in pixels.items():
            row = record["masks"].setdefault(name,{})[part] = dict(pixels=points,cases={})
            x,y = np.array(points).T
            for bank,stamp in metadata["variants"].items():
                file = folder/(bank+".f32")
                assert sha(file)==stamp["sha"]
                img = np.fromfile(file,"<f4").reshape(288,1024)
                row["cases"][bank] = dict(mean=float(img[y,x].mean()),peak=float(img[y,x].max()),
                              toTenth=distance(img,points,.1),toHalf=distance(img,points,.5))
            print(name,part,len(points),row["cases"]["spire"],row["cases"]["ledge"],flush=True)
    write(path,record)


if __name__=="__main__":
    main()
