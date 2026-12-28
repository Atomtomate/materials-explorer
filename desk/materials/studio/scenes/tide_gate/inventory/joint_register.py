"""Link the six- and eight-mesh trials without replacing the original register."""
from argparse import ArgumentParser
from collections import Counter
import csv
import io
import json
from pathlib import Path
import re

from register import HERE, compact, dump, read, table, write_or_check

STAGES = {"joint": ("model-4", "TideJoint"), "fitted": ("model-6b", "TideFitted")}


def owner(name, original):
    if name in original:
        return original[name]
    if re.fullmatch(r"sky • Cumulus \d\d", name):
        return "clouds"
    if re.fullmatch(r"Fluids · Division(?:\.\d{3})?", name):
        return "scale"
    if re.fullmatch(r"Fluids · (?:Oil|Aqua) (?:arc|edge|spine)(?:\.\d{3})?",name):
        return "rails"
    for key, names in (
        ("reader", ["T0 · Fired mantle"]),
        ("suspension", ["T0 · Rose sockets"]),
        ("planks", ["T0 · Salt spray on the landing"]),
        ("foam", ["T0 · Spring lace"]),
        ("terraces", ["T0 · Thrift at the spring"]),
        ("arch", ["T0 · Water worn abutment"]),
        ("drift", ["T1 · Curl behind sail"]),
        ("sea-smoke", ["T1 · Freshwater lee","T1 · Spill drift","T1 · Pier wash"]),
        ("channel-air", ["T1 · "+x for x in ("Inshore tongue","Outer tongue","Windward hook",
                         "Gate beam patch","Western shelf","Eastern shelf","Last shoal")]),
        ("mosaic", ["Water · Dark edge"]),
        ("eelgrass", ["Water · Long eelgrass"])):
        if name in names:
            return key
    raise ValueError("No matching entry for "+name)


def freeze(path, edition, spec=None):
    from hashlib import sha256
    data = read(path.resolve())
    baseline = read("manifest.json")
    first = read("measurements.json" if edition=="fitted" else "instrument.json")
    assert data["camera"]==baseline["camera"]
    assert data["fitted"]==first["carriers"]
    expected = first["study"].copy()
    if edition=="fitted":
        # The lighting session's frozen daylight specification and the survey
        # describe one assembly even if its first photograph is at dawn.
        assert spec and data["receipt"]==sha256(spec.read_bytes()).hexdigest()
        ref=read(spec.resolve())
        assert all(data[k]==ref[k] for k in ("mood","version","camera","fit","fittings","source"))
        assert ref["parts"]["inventory"]["carriers"]==data["fitted"]
        assert ref["objects"]==len(data["parts"]) and ref["craft"].count("wick")==1
        data["craft"]=ref["craft"]
        mantle=read("mantle.json")
        assert data["source"]["wick.py"]==mantle["source"]
        expected["mantle.py"]=read("plates/records.json")["reader-source"]["added"]["inventory/mantle.py"]
        data["seat"]=ref["parts"]["wick"]["seat"]
        assert data["seat"]==dict(mantle["inlet"]["lamp"],mood="day",pilot=False,lit=False,
                                   strength=0.0,areaStrength=0.0)
    assert all(v==expected[k[10:]] for k,v in data["source"].items() if k.startswith("inventory/"))
    assert not any(t["blocker"] for t in data["paths"]["targets"].values())
    lookup = {p["Blender name"]:p["ID"] for p in table(HERE/"parts.csv")}
    parts,pick = data.pop("parts"),data.pop("map")
    assert len({q["name"] for q in parts})==len(parts)
    assert all(q["name"] in lookup or owner(q["name"],lookup) for q in parts)
    f = io.StringIO()
    out = csv.writer(f,quoting=csv.QUOTE_ALL,lineterminator="\n")
    out.writerow(table(HERE/"parts.csv")[0].keys())
    for p in parts:
        out.writerow([p["name"],owner(p["name"],lookup),p["group"],p["kind"],p["data"],
                      p["vertices"],p["faces"],p["circuit"]," | ".join(p["materials"]),p["samples"]])
    meshes={p["data"]:p for p in parts if p["kind"]=="MESH"}
    names={q["name"] for q in parts}
    data["active"]=dict(objects=len(parts),distinctMeshes=len(meshes),
                        meshFaces=sum(x["faces"] for x in meshes.values()),
                        meshVertices=sum(x["vertices"] for x in meshes.values()),
                        keptNames=len(names & lookup.keys()), addedNames=len(names-lookup.keys()),
                        retiredNames=len(lookup.keys()-names))
    data["assembly"]=STAGES[edition][0]
    (HERE/edition).mkdir(exist_ok=True)
    write_or_check(edition+"/manifest.json",dump(data),False)
    write_or_check(edition+"/parts.csv",f.getvalue(),False)
    write_or_check(edition+"/pick.json",compact(pick)+"\n",False)


def main():
    parser=ArgumentParser(description=__doc__)
    parser.add_argument("--survey",type=Path)
    parser.add_argument("--spec",type=Path,help="Frozen daylight receipt used by the fitted survey")
    parser.add_argument("--edition",choices=STAGES,default="joint",help="Destination of an imported survey")
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    if args.survey:
        if args.check:
            parser.error("Choose --check or --survey")
        freeze(args.survey,args.edition,args.spec)
    for edition in STAGES:
        generate(args,edition)


def generate(args,edition):
    base=table(HERE/"parts.csv")
    objects=table(HERE/"objects.csv")
    parts=table(HERE/edition/"parts.csv")
    info=read(edition+"/manifest.json")
    assert info["assembly"]==STAGES[edition][0]
    pick=read(edition+"/pick.json")
    mapping=read(edition+"/entries.json")
    names={p["Blender name"]:p["ID"] for p in base}
    owners=Counter(p["ID"] for p in parts)
    assert owners.keys()==set(names.values())
    assert len(parts)==len({p["Blender name"] for p in parts})==info["active"]["objects"]
    assert all(owner(p["Blender name"],names)==p["ID"] for p in parts)
    assert set(mapping)<={o["ID"] for o in objects}
    for ownerID in owners:
        if owners[ownerID]!=list(names.values()).count(ownerID):
            assert ownerID in mapping,ownerID
    for series in ("runs","covers"):
        counts=Counter()
        for k,n in zip(pick[series][::2],pick[series][1::2],strict=True):
            assert 0<=k<=len(parts) and n>0
            counts[k]+=n
        assert sum(counts.values())==pick["width"]*pick["height"]
        if series=="runs":
            assert all(int(p["Pick samples"])==counts[i+1] for i,p in enumerate(parts))
        else:
            assert {parts[k-1]["ID"] for k in counts if k}=={"crown","jackets","sea"}
    # Keep shared geometry and design rows separate. Scores always refer to
    # the reference, even when a mesh is present in this collective trial.
    reviews=read("reviews.json")
    rows=[]
    for base in objects:
        row=base.copy()
        key=row["ID"]
        update=mapping.get(key,{})
        row["Native objects"]=str(owners[key])
        row["Quantity"]=update.get("quantity",row["Quantity"])
        row["Object"]=update.get("name",row["Object"])
        row["Assembly"]=info["assembly"]
        work=reviews["items"].get(key,{})
        fitted=work.get("study") in info["fittings"]
        row["Joint change"]=update.get("change") or (work["change"] if fitted else "")
        row["Fitted here"]="yes" if fitted else "no"
        rows.append(row)
    buffer=io.StringIO()
    out=csv.DictWriter(buffer,fieldnames=rows[0],quoting=csv.QUOTE_ALL,lineterminator="\n")
    out.writeheader()
    out.writerows(rows)
    write_or_check(edition+"/objects.csv",buffer.getvalue(),args.check)
    ledger=read("plates/records.json")
    frames={}
    for k in ("dawn","day","night"):
        record=ledger.get(edition+"-"+k)
        if not record:
            continue
        assert record["source"]==info["source"] and record["objects"]==len(parts)
        assert record["fittings"]==info["fittings"] and record["fit"]==info["fit"]
        assert all(record[f]==ledger[k][f] for f in
                   ("camera","size","device","lights","seed","samples","exposure"))
        file,=record["images"]
        assert reviews["images"][file]==record["images"][file]["sha256"]
        if edition=="fitted":
            assert info["craft"]==record["craft"] and info["fitted"]==read("measurements.json")["carriers"]
            seat=info["seat"] if k=="day" else dict(read("mantle.json")["inlet"]["lamp"],mood=k)
            assert record["wick"]["seat"]==seat
            note=f"Fitted harbour · {k.title()} · {len(parts)} objects. All eight meshes, including the work lamp with its enclosed mantle. The air, sky and other assemblies also changed."
        else:
            assert record["light"]==ledger[k]["light"]
            note=f"Joint study · {k.title()} · {len(parts)} objects. The frame, valve, stand, staff and buoys are fitted. The landing and work lamp are original. Other lighting studies also changed."
        frames[k]=dict(title=k.title(),file=file,note=note)
    assert frames or args.survey, "Collect at least one matched plate"
    data=dict(objects=rows,parts=parts,pick=pick,frames=frames,active=info["active"],fittings=info["fittings"])
    if edition=="joint":
        data.update(later_trials(ledger,reviews,rows))
    title=STAGES[edition][1]
    write_or_check(edition+"/data.js","/* Generated by joint_register.py */\nglobalThis."+title+"="+compact(data)+";\n",args.check)
    print(info["assembly"],info["active"],"frames",list(frames))


def later_trials(ledger,reviews,rows):
    observations=read("joint/observations.json")
    assert set(observations)<={o["ID"] for o in rows}
    later={}
    for k in ("dawn","day","night"):
        record=ledger.get("later-"+k)
        if not record:
            continue
        check=read("joint/landing.json")
        assert check["fitted"]==read("landing.json")["carriers"]
        assert check["restored"] and check["activeObjects"]==record["objects"]
        assert all(record[f]==check[f] for f in ("camera","source","fit","fittings","craft"))
        assert all(record[f]==ledger[k][f] for f in ("camera","size","seed","samples","lights","exposure"))
        file,=record["images"]
        assert reviews["images"][file]==record["images"][file]["sha256"]
        later[k]=dict(title=k.title(),file=file,objects=record["objects"])
    return dict(later=later, observations=observations)


if __name__=="__main__":
    main()
