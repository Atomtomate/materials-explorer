"""Audit an existing lighting-session build. Run as a script, outside its package.

The code, receipt and images must come from the same frozen scene. The script
does not edit its input, start Cycles or change the current working tree.
"""
from argparse import ArgumentParser, Namespace
from hashlib import sha256
import json
from pathlib import Path
import sys


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("receipt",type=Path)
    parser.add_argument("dest",type=Path)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--pick",action="store_true")
    mode.add_argument("--check-fit",action="store_true")
    mode.add_argument("--check-landing",action="store_true",
                      help="Check a later trial with the original work lamp")
    args = parser.parse_args()
    if args.dest.exists():
        raise FileExistsError("Use a fresh survey destination")
    code = (args.receipt.parent/"code").resolve(strict=True)
    root = code/"scenes"/"tide_gate"
    ref = json.loads(args.receipt.read_text(encoding="utf-8"))
    assert ref["view"]=="inlet" and ref["fittings"] and ref["parts"]["inventory"]["state"]=="field"
    for name,digest in ref["source"].items():
        p = (root/name).resolve(strict=True)
        assert root in p.parents and sha256(p.read_bytes()).hexdigest()==digest, name
    # Use the frozen build even while the next set of studies is under way.
    sys.path.insert(0,str(code))
    from scenes.tide_gate import expose
    if Path(expose.__file__).resolve().parent!=root:
        raise ImportError("Start this script with the frozen code first on the module path")
    if "bench/photons.py" in ref["source"]:
        # Its CLI installs a wave spectrum option even when focusing is off.
        from scenes.tide_gate.bench import photons
        assert Path(photons.__file__).resolve()==root/"bench"/"photons.py"
    opt = Namespace(view="inlet",width=ref["size"][0],seed=ref["seed"],samples=ref["samples"],
                    bounces=ref["volumeBounces"],ev=ref["exposure"],lamps=["all"],
                    groups=bool(ref["lightgroups"]),without=[],control=[],
                    fit=list(ref["fit"].values()),fittings=ref["fittings"],craft=ref.get("craft",[]))
    scene,actual = expose.assemble(opt,ref["mood"],pinned={"backend":"CPU","device":"CPU"})
    scene.render.threads_mode, scene.render.threads = "FIXED", 1
    for field in ("version","camera","objects","faces","vertices","fit","fittings","lights"):
        assert ref[field]==json.loads(json.dumps(actual[field])), (field,ref[field],actual[field])
    assert ref["parts"]["inventory"]==actual["parts"]["inventory"]
    changed = [k for k,v in ref["source"].items() if actual["source"].get(k)!=v]
    assert not changed, changed
    from scenes.tide_gate.inventory import survey
    data = {n:ref[n] for n in ("mood","version","camera","fit","fittings","source")}
    data["receipt"] = sha256(args.receipt.read_bytes()).hexdigest()
    data["parts"] = survey.parts(scene)
    data["paths"] = survey.sightlines(scene,actual)
    data["fitted"] = ref["parts"]["inventory"]["carriers"]
    if args.pick:
        data["map"] = survey.pick_map(scene,data["parts"])
    if args.check_fit or args.check_landing:
        import bpy
        from scenes.tide_gate.inventory import check, module
        original=check.fixed(scene)
        for part in data["fitted"].values():
            check.consistency(scene.objects[part["object"]].data)
        if args.check_landing:
            # The frozen workshop's complete check includes a later lamp.
            # Only inspect the landing and the unchanged paths in this build.
            assert "cleat" in data["fitted"] and "reader" not in data["fitted"]
            for field in ("craft","natural"):
                assert json.loads(json.dumps(actual[field]))==ref[field], (field,actual[field],ref[field])
            data["craft"]=list(ref["craft"])
            data["light"]=ref["natural"]
            data["observed"]={"cleat":check.room_for_line(scene.objects)}
        else:
            data["observed"]=check.physical(scene)
        data["activeObjects"]=len(data.pop("parts"))
        data["testSources"]={k:sha256((root/"inventory"/k).read_bytes()).hexdigest()
                             for k in ("survey.py","check.py","contacts.py")}
        module.build(scene,"control",only=ref["fittings"])
        bpy.context.view_layer.update()
        assert check.fixed(scene)==original
        assert data["paths"]==check.compare_paths(scene,actual)
        assert module.build(scene,"field",only=ref["fittings"])==ref["parts"]["inventory"]
        bpy.context.view_layer.update()
        assert check.fixed(scene)==original
        assert data["paths"]==check.compare_paths(scene,actual)
        if args.check_landing:
            assert data["observed"]["cleat"]==check.room_for_line(scene.objects)
        data["restored"]=True
        data["samples"]=ref["samples"]
    args.dest.write_text(json.dumps(data,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Verified",len(scene.objects),"objects and",len(data["fitted"]),"active changes")


if __name__=="__main__":
    main()

