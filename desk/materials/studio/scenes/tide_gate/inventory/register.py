"""Freeze a geometry survey, then build the inventory offline. Python standard library."""
import argparse
from collections import Counter
import csv
import hashlib
import io
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
OBJECTS = HERE/"objects.csv"
PARTS = HERE/"parts.csv"


def dump(obj):
    return json.dumps(obj, ensure_ascii=False, indent=2)+"\n"


def compact(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",",":"))


def read(path):
    return json.loads((HERE/path).read_text(encoding="utf-8"))


def table(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def write_or_check(path, content, check):
    path = HERE/path
    if check:
        if path.read_text(encoding="utf-8") != content:
            raise ValueError(f"{path.name} is stale")
    else:
        path.write_text(content, encoding="utf-8", newline="\n")


def freeze(path, additions):
    """Match by exact Blender name. Fail on a new, renamed or lost part."""
    data = read(path.resolve())
    lookup = {p["Blender name"]:p["ID"] for p in table(PARTS)}
    lookup.update(additions)
    parts, pick = data.pop("parts"), data.pop("map")
    names = {p["name"] for p in parts}
    if names != set(lookup) or len(names) != len(parts):
        raise ValueError("Review native identities " + repr(names ^ set(lookup)))
    f = io.StringIO()
    out = csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator="\n")
    out.writerow(["Blender name", "ID", "Collection", "Type", "Data", "Mesh vertices",
                  "Mesh faces", "Light group", "Materials", "Pick samples"])
    for p in parts:
        out.writerow([p["name"], lookup[p["name"]], p["group"], p["kind"], p["data"],
                      p["vertices"], p["faces"], p["circuit"], " | ".join(p["materials"]),
                      p["samples"]])
    counts = Counter(lookup.values())
    rows = table(OBJECTS)
    assert counts == Counter({o["ID"]:int(o["Native objects"]) for o in rows})
    unique = {p['data']:p for p in parts if p['kind']=="MESH"}
    data["original"] = dict(objects=len(parts), distinctMeshes=len(unique),
                            meshFaces=sum(p["faces"] for p in unique.values()),
                            meshVertices=sum(p["vertices"] for p in unique.values()))
    data["picker"] = "480 × 270 straight rays. First surface and through the water, crown and two tube jackets. Volumes omitted."
    write_or_check("parts.csv", f.getvalue(), False)
    write_or_check("manifest.json", dump(data), False)
    write_or_check("picking.js", "window.TidePick="+compact(pick)+";\n", False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--survey", type=Path)
    parser.add_argument("--owners", type=Path, help="JSON object of new Blender name to row ID")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.survey:
        if args.check:
            parser.error("Choose --check or --survey")
        freeze(args.survey, read(args.owners.resolve()) if args.owners else {})
    data = read("manifest.json")
    rows, parts = table(OBJECTS), table(PARTS)
    ids = {o["ID"] for o in rows}
    assert len(rows)==len(ids) and all(ids)
    assert len(parts)==len({p["Blender name"] for p in parts})==data["original"]["objects"]
    assert {p["ID"] for p in parts} <= ids
    owners = Counter(o["ID"] for o in parts)
    js = (HERE/"picking.js").read_text(encoding="utf-8")
    pick = json.loads(js.removeprefix("window.TidePick=").strip().removesuffix(";"))
    samples = Counter()
    for i, count in zip(pick["runs"][::2], pick["runs"][1::2], strict=True):
        assert 0<=i<=len(parts) and count>0
        samples[i] += count
    assert sum(samples.values())==pick["width"]*pick["height"]
    assert all(samples[k+1]==int(p["Pick samples"]) for k,p in enumerate(parts))
    if "covers" in pick:
        covers = pick["covers"]
        assert sum(covers[1::2])==pick["width"]*pick["height"]
        assert all(n>0 for n in covers[1::2])
        assert {k for k in covers[::2] if k}=={
            j+1 for j,p in enumerate(parts) if p["ID"] in ("crown","sea","jackets")}
    groups = list(dict.fromkeys(o["Group"] for o in rows))
    reviews = read("reviews.json")
    assert set(reviews["items"]) <= ids
    methods = reviews["studies"]
    for row in rows:
        key = row["ID"]
        assert owners[key]==int(row["Native objects"]), key
        shared = row["Shared with"]
        assert (owners[key]>0 and not shared) or (not owners[key] and
               (shared=="World" or owners[shared]>0 or shared=="planet")), key
        for field in ("Importance", "Original detail", "Verified detail", "Target"):
            assert int(row[field]) in range(1,6), key
        assert row["Original detail"]==row["Verified detail"] or (
            row["Review"]=="Accepted" and reviews["items"][key].get("acceptedBy")), key
        assert row["Review"] in ("Hold", "Open", "Study", "Accepted", "Revise")
        if row["Draft detail /5"]:
            assert row["Review"] in ("Study", "Revise") and key in reviews["items"], key
            assert int(row["Draft detail /5"]) in range(1,6), key
        if row["Review"]=="Study":
            assert reviews["items"][key]["study"] in methods
        for field in ("User visual /10", "Independent visual /10"):
            assert not row[field] or 0<=float(row[field])<=10
        x,y,w,h = map(int,row["Region (x y w h)"].split())
        assert 0<=x<896 and 0<=y<504 and 0<w<=896 and 0<h<=504
        file, method = row["Source"].split("#")
        assert "def "+method+"(" in (HERE.parent/file).read_text(encoding="utf-8"), row["Source"]
        assert (HERE.parent/row["Evidence"]).is_file(), row["Evidence"]
    for name, study in methods.items():
        assert name in ids and study["views"]
        for v in study["views"]:
            for f in ("control","field"):
                assert (HERE/v[f]).is_file(), v[f]
    for name, hexdigest in reviews["images"].items():
        assert hashlib.sha256((HERE/name).read_bytes()).hexdigest()==hexdigest, name
    # Other sessions supplied these images. Keep them separate from a
    # matched physical comparison, even if they show the same object.
    sources = read("sources.json")
    related = set()
    for ref in sources.values():
        members = ref["items"]
        assert members and len(members)==len(set(members))
        assert set(members) <= ids and related.isdisjoint(members)
        assert set(reviews["items"]).isdisjoint(members)
        related.update(members)
        image = HERE/ref["file"]
        assert hashlib.sha256(image.read_bytes()).hexdigest()==ref["sha256"], image
        assert (HERE/ref["notes"]).is_file(), ref["notes"]
    report = read("sections.json")
    first = read("sections_early.json")
    assert report["blend"]==read("measurements.json")["copy"]["sha256"]
    assert first["blend"]==read("workshop.json")["copy"]["sha256"]
    assert set(report["observed"])<=reviews["items"].keys()
    report["observed"]["feed"]["earlier"]=first["observed"]["feed"]["fitted"]
    # The workshop keeps the emitting globe. Only the separate Mantle
    # comparison and the fitted harbour use the enclosed ceramic source.
    burner=read("mantle.json")
    assert burner["reader"]==read("measurements.json")["study"]["reader.py"]
    assert burner["inlet"]["source"]["wick.py"]==burner["source"]
    report["observed"]["reader"]=dict(before=burner["before"],after=burner["inlet"]["lamp"],
                                      objects=burner["inlet"]["objects"])
    body = dict(objects=rows, parts=parts, reviews=reviews, sources=sources,
                sections=report["observed"], original=data["original"])
    write_or_check("data.js", "/* Generated by register.py */\n"
                   "globalThis.TideInventory="+compact(body)+";\n", args.check)
    write_or_check("TABLE.md", markdown(rows, groups, parts, reviews, sources), args.check)
    print(f"{len(rows)} entries in {len(groups)} groups • {len(parts)} native objects • "
          f"{len(ids-set(owners))} on shared surfaces or the world • {len(methods)} studies")


def markdown(rows, groups, parts, reviews, sources):
    links = "[Inspect the harbour](index.html) · [Important gaps](index.html#item=valve&filter=priority&view=table) · [Current studies](index.html#item=valve&filter=study&view=table) · [Reading the scores](README.md) · [Object CSV](objects.csv) · [Every Blender object](parts.csv) · [Stage](manifest.json) · [Fitted harbour](fitted/README.md)"
    lines = ["# The Tide Gate · Object table", "", links, "",
             f"The original inlet contains **{len(rows)} entries** in **{len(groups)} groups**. The parts list assigns each of the **{len(parts)} named objects** once. Shared details count towards their parent. A dash in a visual column means no rating.", "",
             "Importance, original, verified and draft detail and target use the [observatory scale](../../inventory/README.md#reading-the-scores) from 1 to 5. Draft reflects the available close views. Gaps use verified detail until a review in the assembled harbour.", "",
             "## Review queue", "", "| Group | Entries | Named objects | Below target | Importance 4–5 below target |",
             "| --- | ---: | ---: | ---: | ---: |"]
    for g in groups+["Total"]:
        items = [o for o in rows if g=="Total" or o["Group"]==g]
        gap = [o for o in items if int(o["Verified detail"])<int(o["Target"])]
        label = f"[{g}](#{g.lower().replace(' ','-')})" if g!="Total" else "**Total**"
        lines.append(f"| {label} | {len(items)} | {sum(int(o['Native objects']) for o in items)} | {len(gap)} | {sum(int(o['Importance'])>=4 for o in gap)} |")
    links = {item: ref for ref in sources.values() for item in ref["items"]}
    for g in groups:
        lines += ["", "## "+g, "",
                  "| Object | Quantity | Importance | Original | Verified | Draft | Target | User /10 | Independent /10 | Review | Check |",
                  "| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- |"]
        for o in rows:
            if o["Group"]!=g:
                continue
            k = o["ID"]
            status = o["Review"]
            if k in reviews["items"]:
                hour = "dawn" if k in {"reader","reader-base","buoys","lanterns"} else "day"
                status = (f"[{status}](index.html#item={k}&view=compare)"
                          f" · [In place](index.html#item={k}&edition=fitted&mood={hour}&view=crops)")
            if k in ("cups","bonnet","ticks","gear","equator","feed","reader"):
                status += f" · [Measure](index.html#item={k}&view=measure)"
            if k in links:
                status += f" · [Reference](index.html#item={k}&view=source)"
            cols = [f"[{o['Object']}](index.html#item={k})", o["Quantity"], o["Importance"],
                    o["Original detail"], o["Verified detail"], o["Draft detail /5"] or "—", o["Target"],
                    o["User visual /10"] or "—",
                    o["Independent visual /10"] or "—", status, o["Next check"]]
            lines.append("| "+" | ".join(cols)+" |")
    lines += ["", "## Shared views", "",
              "Each view comes from an earlier construction check or an independent lighting experiment. Source views help locate a detail. The paired workshop studies above measure changes to the fittings.", "",
              "| Reference | Session | What to look for | Limits |", "| --- | --- | --- | --- |"]
    for ref in sources.values():
        item = ref["items"][0]
        lines.append(f"| [{ref['title']}](index.html#item={item}&view=source) | "
                     f"[{ref['label']}]({ref['file']}) · [Notes]({ref['notes']}) | "
                     f"{ref['look']} | {ref['limits']} |")
    return "\n".join(lines)+"\n"


if __name__ == "__main__":
    main()
