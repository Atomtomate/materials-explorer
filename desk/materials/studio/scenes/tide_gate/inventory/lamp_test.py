"""Light-independent visibility of the work lamp in three directions."""
from hashlib import sha256
from math import cos, sin, tau, radians
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from ..joinery import axes
from . import module, reader
from .valve import CENTRE


def parts(mesh):
    index = mesh.materials.find(reader.GLOBE)
    assert index>=0
    mantle = [(tuple(f.vertices),f.use_smooth) for f in mesh.polygons if f.material_index==index]
    metal = [tuple(f.vertices) for f in mesh.polygons if f.material_index!=index]
    points = [v.co.copy() for v in mesh.vertices]
    coords = [(tuple(tuple(points[i]) for i in loop),smooth) for loop,smooth in mantle]
    shell = BVHTree.FromPolygons(points,[poly for poly,smooth in mantle])
    cage = BVHTree.FromPolygons(points,metal)
    return shell,cage,dict(faces=len(mantle),sha256=sha256(repr(coords).encode()).hexdigest())


def visible(eye, shell, cage):
    # Project a fixed grid onto the spherical source. Only guard occlusion is
    # tested. A visible fraction is not a flux, exposure or radiance measure.
    u,v,w = axes(reader.P-eye)
    exposed=total=0
    for j in range(-40,41):
        for i in range(-40,41):
            target = reader.P+.00145*(i*u+j*v)
            ray = (target-eye).normalized()
            point,_,_,distance = shell.ray_cast(eye,ray)
            if point is None:
                continue
            total += 1
            if cage.ray_cast(eye,ray,distance)[0] is None:
                exposed += 1
    assert total>1500
    return dict(visible=exposed, samples=total, percent=round(100*exposed/total,2))


def measure(scene):
    item = scene.objects["T0 · Oil reader"]
    first,last = item[module.ORIGINAL], item.data
    original,study = parts(first),parts(last)
    assert original[2]==study[2] and original[2]["faces"]>0
    lamp = first.materials[reader.GLOBE]
    assert item.lightgroup=="Pilot" and lamp==last.materials[reader.GLOBE]
    watt = next(n for n in lamp.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    power = watt.inputs["Emission Strength"].default_value
    assert (power>0)==bool(scene["tidePilot"])
    eye = item.matrix_world.inverted() @ scene.camera.matrix_world.translation
    directions = dict(camera=eye, valve=CENTRE, gauge=Vector((.157,-.281,1.386)))
    measurements = {}
    for label,(shell,cage,_) in (("original",original),("study",study)):
        found = {name:visible(pt,shell,cage) for name,pt in directions.items()}
        measurements[label]=dict(directions=found,surfaceCrossings=len(shell.overlap(cage)))
    # Inspect the parallel at 22.5 degrees from the bottom. This row
    # actually exists on the original 48 by 24 sphere.
    level = radians(22.5)
    ring = [reader.P + .054*Vector((sin(level)*cos(t),sin(level)*sin(t),-cos(level)))
            for i in range(48) for t in (tau*i/48,)]
    centres = [study[1].find_nearest(p)[3]*1000 for p in ring]
    measurements['study']['seatRangeMm']=[round(min(centres),4),round(max(centres),4)]
    info = dict(opal=study[2], circuit=item.lightgroup, strength=round(power,3), **measurements)
    print("Opal",measurements["study"]["surfaceCrossings"],"crossings, exposed",
          [n["percent"] for n in measurements["study"]["directions"].values()],flush=True)
    return info


def sweep():
    """Trial seat heights and stock on the isolated geometry, without rendering."""
    from argparse import ArgumentParser
    from pathlib import Path
    import json
    from .metal import Casting, stock
    from . import proof
    from .. import expose
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("dest",type=Path)
    target=parser.parse_args().dest
    s,_,_=proof.bench("reader","dawn",320,8)
    expose.camera(s,"inlet")
    s.view_layers[0].lightgroups.add(name="Pilot")
    obj=s.objects["T0 · Oil reader"]
    obj.lightgroup="Pilot"
    obj[module.ORIGINAL]=obj.data
    bpy.context.view_layer.update()
    record={}
    heights=[(0,3.1,2.15),(5.5,2.45,1.75),(6.5,2.25,1.7),
             (7,2.65,1.55),(7.5,2.35,1.6),(8,2.25,1.5)]
    tests=[(*h,0,1.) for h in heights]
    tests.extend((*h,t,c) for h in (heights[2],heights[4])
                 for c in (1.,.86,.75) for t in (-10,-5,0,5))
    for drop,rib,hoop,angle,crown in dict.fromkeys(tests):
        fitting=Casting(stock(),"Oil reader")
        reader.reader(fitting,(drop*.001,rib*.001,hoop*.001,angle,crown))
        obj.data=fitting.commit()
        info=measure(s)
        test=info.pop("study")
        test.update(dropMm=drop,rodRadiusMm=rib,hoopRadiusMm=hoop,angleDeg=angle,capScale=crown)
        record.setdefault("variants",[]).append(test)
        record.update(info)
    target.write_text(json.dumps(record,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    sweep()
