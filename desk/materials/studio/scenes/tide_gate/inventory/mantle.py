"""Verify the optional enclosed mantle in the actual reader frame. No rendering."""
from argparse import ArgumentParser
from hashlib import sha256
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path

import bpy
from mathutils.bvhtree import BVHTree

from cycles_device import configure
from .. import frame, paint, wick
from ..joinery import collection
from . import lamp_test, module, reader

EARLY = "a034014b22a5e994b65959660940c972e049588ce47a5df589eb8fff9bc2baca"


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def xyz(p):
    return [round(1000*c,4) for c in p]


def test(scene, info):
    """Compare the real solids in one local frame, including the supports."""
    opal = scene.objects["T0 · Oil reader"]
    core = scene.objects["T0 · Fired mantle"]
    shell, metal, identity = lamp_test.parts(opal.data)
    centre = opal.matrix_world @ reader.P
    wick_centre = core.matrix_world @ reader.P
    points = [opal.matrix_world.inverted() @ (core.matrix_world @ p.co) for p in core.data.vertices]
    mantle = BVHTree.FromPolygons(points, [tuple(p.vertices) for p in core.data.polygons])
    gaps=[]
    for p in points:
        ray=p-reader.P
        if ray.length<1.e-7:
            continue
        surface,_,_,_=shell.ray_cast(reader.P,ray.normalized(),.1)
        assert surface is not None
        gaps.append((surface-reader.P).length-ray.length)
    near = min(shell.find_nearest(v)[3] for v in points)
    # Verify the material on the mesh, independently of the return record.
    source = core.data.materials["T0 · Warm ceramic mantle"]
    shader = next(n for n in source.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    power = shader.inputs["Emission Strength"].default_value
    target = info["controlStrength"]*info["controlArea"]
    assert abs(info["mantleArea"]*power-target)<1.e-6
    assert (power>0)==info["lit"]==bool(scene["tidePilot"] and scene["tideMood"]!="day")
    assert core.lightgroup==opal.lightgroup=="Pilot"
    return dict(mood=scene["tideMood"],pilot=bool(scene["tidePilot"]),lit=info["lit"],
                strength=round(power,5),areaStrength=round(power*info["mantleArea"],7),
                opal=identity,centreMm=xyz(centre),mantleOriginMm=xyz(wick_centre),
                offsetMm=round(1000*(centre-wick_centre).length,4),
                vertices=len(points),footBelowMm=round(1000*(reader.P.z-min(p.z for p in points)),4),
                outside=sum(g<0 for g in gaps),
                closestVertexMm=round(1000*near,4),minRadialGapMm=round(1000*min(gaps),4),
                opalCrossings=len(shell.overlap(mantle)),guardCrossings=len(metal.overlap(mantle)))


def bench(builder, mood, pilot, fitted):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine="CYCLES"
    device=configure(s,"CPU")
    assert device["backend"]=="CPU"
    s.render.threads_mode,s.render.threads="FIXED",1
    s["tideMood"],s["tidePilot"]=mood,pilot
    s.view_layers[0].lightgroups.add(name="Pilot")
    mats=paint.palette()
    frame.reading_lamp(s,collection(s,"Signal light"),mats)
    s.objects["T0 · Oil reader"].lightgroup="Pilot"
    if fitted:
        module.build(s,"field",only=["reader"])
    bpy.context.view_layer.update()
    record=builder.build(s,mats)
    bpy.context.view_layer.update()
    result=test(s,record)
    result["fitted"]=fitted
    print(mood,pilot,fitted,"offset",result["offsetMm"],"outside",result["outside"],
          "crossings",result["opalCrossings"],result["guardCrossings"],flush=True)
    return result


def inlet(spec):
    """Apply the shared trial's options to the current source, at dawn."""
    from argparse import Namespace
    from .. import expose
    from . import check
    reference=json.loads(spec.read_text(encoding="utf-8"))
    assert reference["view"]=="inlet" and "wick" in reference["craft"]
    opt=Namespace(view="inlet",width=reference["size"][0],seed=reference["seed"],
                  samples=reference["samples"],bounces=reference["volumeBounces"],
                  ev=reference["exposure"],lamps=["all"],groups=True,without=[],control=[],
                  craft=reference["craft"],fit=list(reference["fit"].values()),fittings=reference["fittings"])
    s,record=expose.assemble(opt,"dawn",pinned={"backend":"CPU","device":"CPU"})
    s.render.threads_mode,s.render.threads="FIXED",1
    bpy.context.view_layer.update()
    assert record["parts"]["inventory"]["carriers"]==json.loads(
        Path(__file__).with_name("measurements.json").read_text(encoding="utf-8"))["carriers"]
    item=test(s,record["parts"]["wick"])
    assert item["lit"] and item["offsetMm"]<.001 and not item["outside"]
    assert item["opalCrossings"]==item["guardCrossings"]==0
    assert record["objects"]==reference["objects"]
    assert json.loads(json.dumps(record["camera"]))==reference["camera"]
    seen=check.compare_paths(s,record)
    print("Inlet",len(s.objects),"objects,",len(seen["targets"]),"paths,",
          seen["sun"]["open"],"open, mantle offset",item["offsetMm"],flush=True)
    return dict(optionsFrom=digest(spec),mood="dawn",camera=record["camera"],objects=record["objects"],
                craft=record["craft"],fit=record["fit"],fittings=record["fittings"],
                source=record["source"],lamp=item,paths=seen)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("dest",type=Path)
    parser.add_argument("--early",type=Path,help="Frozen model-6 wick.py for the regression example")
    parser.add_argument("--inlet",type=Path,help="Use the trial's options for a fresh local geometry check")
    args=parser.parse_args()
    if args.dest.exists():
        raise FileExistsError("Choose a fresh destination")
    result=dict(source=digest(wick.__file__),reader=digest(reader.__file__),device="CPU")
    if args.early:
        if digest(args.early)!=EARLY:
            raise ValueError("The supplied source is not the early trial")
        spec=spec_from_file_location("scenes.tide_gate._first_mantle",args.early)
        earlier=module_from_spec(spec)
        spec.loader.exec_module(earlier)
        result["previousSource"]=EARLY
        result["before"]=bench(earlier,"dawn",True,True)
        assert result["before"]["offsetMm"]>900
    cases=[(mood,pilot,fitted) for fitted in (True,False)
           for mood,pilot in (("dawn",True),("night",True),("night",False),("day",True))]
    result["after"]=checks=[bench(wick,*case) for case in cases]
    for row in checks:
        assert row["offsetMm"]<.001 and row["outside"]==0 and row["opalCrossings"]==0
        assert not row["guardCrossings"]
    if args.inlet:
        result["inlet"]=inlet(args.inlet)
    args.dest.write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")


if __name__=="__main__":
    main()
