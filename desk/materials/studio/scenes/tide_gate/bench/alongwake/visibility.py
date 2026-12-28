"""Separate missing coverage, occlusion and illumination at the original inlet."""
from collections import Counter,defaultdict
import json
from pathlib import Path
import sys
import reach as c
from reach import Vector, F, DOCS, PARTS, NAMES

OUT = Path(sys.argv[2]) if len(sys.argv)>2 else None
A = 4
ANGLE = (.985,.955,.91)


def measure():
    s,wave,pose = c.build()
    eye,project,ray = c.camera(s)
    for name,p in zip(NAMES,pose["roots_m"]):
        print(name,project(Vector(p)))
    boat = [o for o in s.objects if o.type=="MESH" and not o.hide_render
            and o.name.startswith(F._PREFIX) and o.name not in PARTS.values()]
    gate = [o for o in s.objects if o.type=="MESH" and not o.hide_render
            and o.name.startswith("T0 · ") and o.display_type!="WIRE"]
    active = {k:s.objects[v] for k,v in PARTS.items()}
    roots = [Vector(r["rootLocal_m"]) for r in pose["fans"]]
    groups = {k:c.tree([o])[0] for k,o in active.items()}
    solids = [("body",c.tree(boat)[0]),("sea",c.tree([wave])[0])]
    bank = c.tree(gate)[0]
    inverse = active["fan"].matrix_world.inverted()
    directions = {k:Vector(r["natural"]["direction"]) for k,r in DOCS.items()}
    cells = defaultdict(Counter)
    illum = defaultdict(Counter)
    per = defaultdict(Counter)
    half = defaultdict(Counter)
    masks = defaultdict(Counter)
    records = []

    def hit(centre,d,key=None):
        for label,tree in solids:
            if tree.ray_cast(centre,d,30.)[0] is not None:
                return label
        for label,tree in groups.items():
            if tree.ray_cast(centre,d,14.)[0] is not None:
                return label
        if bank.ray_cast(centre,d,240.)[0] is not None:
            return "gate"
        return "clear"

    def kind(part,idx,p):
        if part=="fan":
            return next(k for k,r in zip(NAMES,pose["fans"]) if idx<r["startFace"]+r["faces"])
        local = inverse @ p
        i = min(range(4),key=lambda j:(roots[j]-local).length)
        if (roots[i]-local).length>1.05:
            return "outside"
        return NAMES[i]

    x0,y0,x1,y1 = c.REGION
    for j in range(A*y0,A*y1):
        for i in range(A*x0,A*x1):
            x,y = (i+.5)/A,(j+.5)/A
            view = ray(x,y)
            cross = []
            for part,tree in groups.items():
                p,n,f,z = tree.ray_cast(eye,view)
                if p is not None:
                    cross.append((z,part,p,n,f))
            if not cross:
                continue
            for key,tree in solids:
                p,n,f,z = tree.ray_cast(eye,view)
                if p is not None:
                    cross.append((z,key,p,n,f))
            cross.sort(key=lambda t:t[0])
            first = cross[0][1]
            for z,k,p,n,f in cross:
                if k not in groups:
                    continue
                r = kind(k,f,p)
                cells[k,r]["clear" if first==k else first] += 1
            if first not in groups:
                continue
            _,k,p,n,f = cross[0]
            r = kind(k,f,p)
            n = -n if n.dot(view)>0 else n
            obj = active[k]
            face = obj.data.polygons[f]
            label = obj.data.materials[face.material_index].name.removeprefix(F._PREFIX)
            category = k if len(face.vertices)==4 else "drop"
            per[category,r][label] += 1
            masks[str(j//A)+","+str(i//A)][category+"."+r] += 1
            if r=="outside":
                continue
            paths = {}
            for m,d in directions.items():
                path = hit(p+d*.00005,d)
                paths[m] = path
                tag = category,m
                illum[tag][path] += 1
                if path=="clear":
                    src = n.dot(d)
                    half[tag]["front" if src>=0 else "back"] += 1
                    half[tag]["incidence"] += abs(src)
                    q = n.dot((d-view).normalized())
                    for lim in ANGLE:
                        half[tag][str(lim)] += q>lim and src>0
                    illum[r,m]["clear"] += 1
                illum[r,m]["total"] += 1
            records.append([i,j,k,r,f,label,category,list(n),list(-view),paths])
    for key,row in cells.items():
        print(key,"coverage",{k:round(v/A**2,3) for k,v in row.items()})
    for key,row in per.items():
        print(key,"material",{k:round(v/A**2,3) for k,v in row.items()})
    for tag,row in illum.items():
        count = row.get("total",sum(row.values()))
        print(tag,"path%",{k:round(100*v/count,2) for k,v in row.items() if k!="total"},
              "lit%",{k:round(100*v/max(1,row["clear"]),2) for k,v in half[tag].items()})
    if OUT:
        (OUT/"mask.json").write_text(json.dumps(dict(n=A,region=c.REGION,pixels=masks)))
        (OUT/"facets.json").write_text(json.dumps(records))


if __name__=="__main__":
    measure()
