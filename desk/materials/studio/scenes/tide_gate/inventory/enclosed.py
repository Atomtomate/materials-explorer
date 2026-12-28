"""One small proof against the existing lamp frame. Run directly from Studio."""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent


def read(name):
    return json.loads((HERE/name).read_text(encoding="utf-8"))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("dest",type=Path)
    parser.add_argument("archives",type=Path,nargs="+",help="Scene snapshots containing scenes/tide_gate")
    a=parser.parse_args()
    base=read("plates/records.json")["reader-dawn"]
    guard=read("mantle.json")
    assert base["size"]==[320,240] and base["samples"]==10
    assert digest(HERE/"plates/reader-dawn-field.webp")==base["images"]["plates/reader-dawn-field.webp"]["sha256"]
    folder=a.dest.resolve()
    folder.mkdir(exist_ok=False,parents=True)
    root=folder/"code"/"scenes"/"tide_gate"
    # The original close view was taken between two lighting builds. Use
    # only exact digest matches, including for the installed environment.
    candidates=[d.resolve()/"scenes"/"tide_gate" for d in a.archives]+[HERE.parent]
    extra={"wick.py":guard["source"],"inventory/mantle.py":digest(HERE/"mantle.py"),
           "inventory/lamp_test.py":guard["inlet"]["source"]["inventory/lamp_test.py"]}
    for name,expected in {**base["source"],**extra}.items():
        target=(root/name).resolve()
        assert root in target.parents and target.suffix==".py"
        original=next((d/name for d in candidates if (d/name).is_file()
                       and digest(d/name)==expected),None)
        if not original:
            raise ValueError(f"No matching snapshot for {name}")
        target.parent.mkdir(exist_ok=True,parents=True)
        target.write_bytes(original.read_bytes())
    sys.path.insert(0,str(folder/"code"))
    import bpy
    from scenes.tide_gate.inventory import proof, module, metal, reader, mantle
    from scenes.tide_gate import wick
    s,keys,record=proof.bench("reader","dawn",320,10)
    for k,v in record.items():
        assert base[k]==json.loads(json.dumps(v)),(k,v,base[k])
    fit=module.build(s,"field",keys)
    assert fit==base["states"]["field"]["fit"]
    bpy.context.view_layer.update()
    saved=metal.stock()
    saved["mantle"]=bpy.data.materials[reader.GLOBE]
    s.view_layers[0].lightgroups.add(name="Pilot")
    s.objects["T0 · Oil reader"].lightgroup="Pilot"
    settings=wick.build(s,saved)
    bpy.context.view_layer.update()
    checked=mantle.test(s,settings)
    assert checked==guard["inlet"]["lamp"]
    used={Path(m.__file__).resolve() for m in list(sys.modules.values())
          if getattr(m,"__file__",None) and m.__name__.startswith("scenes.tide_gate.")}
    assert all(root in p.parents for p in used)
    assert all((root/name) in used for name in base["source"])
    c=s.cycles
    assert c.device=="CPU" and s.render.threads==1 and not c.denoising_use_gpu
    file=folder/"reader-source.png"
    record.update(matched="reader-dawn",fit=fit,emitter=settings,observed=checked,
                  source=base["source"],added=extra,control=base["states"]["field"]["sha256"])
    s.render.filepath=str(file)
    start=time.monotonic()
    if "FINISHED" not in bpy.ops.render.render(write_still=True):
        raise RuntimeError("Proof interrupted")
    record.update(file=file.name,sha256=digest(file),seconds=round(time.monotonic()-start,2))
    (folder/"reader-source.json").write_text(json.dumps(record,ensure_ascii=False,indent=2)+"\n",
                                           encoding="utf-8")
    print("Saved one proof with the enclosed source. The emitting-globe image was reused.")


if __name__=="__main__":
    main()
