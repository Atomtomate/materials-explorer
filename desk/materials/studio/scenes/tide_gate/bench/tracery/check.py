"""Run the wake visibility and contact checks on a frozen inlet. No rendering."""
from collections import defaultdict
from importlib.util import module_from_spec,spec_from_file_location
import json
from pathlib import Path
from statistics import mean
import sys

import bpy
from mathutils import Vector

ARCHIVE = Path(sys.argv[1]).resolve()
HERE = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ARCHIVE/"code"))
from scenes.tide_gate import ferry as F, launch, spring, spindrift, cascade
from scenes.tide_gate.water import module as sea

# The original bench expects the local turnwake.py and archived surroundings.
# Refuse to mix a different revision of the turn with the frozen boat.
assert (HERE/"turnwake.py").read_bytes()==(ARCHIVE/"code/scenes/tide_gate/turnwake.py").read_bytes()
name = "scenes.tide_gate.turnwake"
spec = spec_from_file_location(name,HERE/"turnwake.py")
turnwake = module_from_spec(spec)
sys.modules[name] = turnwake
spec.loader.exec_module(turnwake)

from scenes.tide_gate.bench.turnwake import check as m
from scenes.tide_gate import tracery
import cycles_device

assert Path(tracery.__file__).resolve()==HERE/"tracery.py"
assert m.turnwake is turnwake and tracery.turnwake is turnwake
assert Path(cascade.__file__).resolve().is_relative_to(ARCHIVE/"code")


def pattern(obj,sea,solids,save=None):
    """Trace two-dimensional coverage at 4x4 samples on a narrow gate."""
    wake = m.tree([obj])[0]
    n = 4
    left,top,right,bottom = 350,368,690,449
    pixels = defaultdict(int)
    cols = defaultdict(list)
    for i in range(left*n,right*n):
        x = (i+.5)/n
        for j in range(top*n,bottom*n):
            y = (j+.5)/n
            ny = (288-y)/m.FOCAL
            d = m.ROT @ Vector(((x-512)/m.FOCAL,m.C-ny*m.S,m.S+ny*m.C))
            p,normal,face,r = wake.ray_cast(m.EYE,d,25.)
            if face is None:
                continue
            if (sea.ray_cast(m.EYE,d,r-.0002)[2] is not None or
                    solids.ray_cast(m.EYE,d,r-.0002)[2] is not None):
                continue
            cols[i].append(j)
            pixels[i//n,j//n]+=1
    if save:
        # A text map for comparing projected thickness and dark intervals.
        chars = " .:;=+#%@"
        with save.open("w",encoding="ascii") as f:
            for y in range(top,bottom):
                line = "".join(chars[round(8*pixels[x,y]/(n*n))]
                               for x in range(left,right))
                f.write(f"{y:3d} {line}\n")
    stats = {}
    for part,a,b in (("aft",365,505),("contacts",505,565),("bow",565,660),
                     ("pulse",375,625)):
        runs,fill,gaps = [],[],[]
        for i in range(a*n,b*n):
            x = (i+.5)/n
            # A sloping interval separates the pulse from the long wake.
            split = 393.+max(0.,570.-x)*.146
            ys = cols[i]
            rows = [j for j in ys if ((j+.5)/n>split)==(part=="pulse")]
            fill.append(len(rows)/n)
            run = 0
            prev = -2
            for y in rows:
                if y==prev+1:
                    run += 1
                else:
                    if run:
                        runs.append(run/n)
                    run = 1
                prev = y
            if run:
                runs.append(run/n)
            if part=="pulse" and rows:
                higher = [j for j in ys if j<rows[0]]
                if higher:
                    gaps.append((rows[0]-higher[-1]-1)/n)
        runs.sort()
        stats[part] = dict(covered=round(sum(v>0 for v in fill)/n,2),
                           width=b-a,meanFill=round(mean(fill),2),
                           p95Run=round(runs[int(len(runs)*.95)],2) if runs else 0,
                           maxRun=max(runs,default=0),
                           thickPx2=round(sum(v for v in runs if v>=4.)/n,2))
        if gaps:
            stats[part]["meanGap"] = round(mean(gaps),2)
    return stats


def check():
    record = json.loads((ARCHIVE/"dawn.json").read_text(encoding="utf-8"))
    water = record["parts"]["water"]
    sun = (m.ROT @ Vector(record["natural"]["direction"])).normalized()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    cycles_device.configure(s,"CPU")
    s.render.threads_mode = "FIXED"
    s.render.threads = 1
    sea = m.grid(s,water)
    s["tideMood"] = "dawn"
    F.build(s,"field",broken=True,water=water)
    car = launch.replace(s,water)
    old = s.objects[turnwake._BASE]
    original = old.data
    contacts = s.objects[F._PREFIX+"Runner crests"]
    solids = m.tree([o for o in s.objects if o.name.startswith(F._PREFIX) and o!=old])[0]
    turn = turnwake.build(s,water)
    obj = s.objects[turnwake._OBJ]
    s.view_layers[0].lightgroups.add(name="Cabin")
    obj.lightgroup = "Cabin"
    prior = obj.data
    def state():
        return (s.world,s.camera,s.view_settings.exposure,s.cycles.device,
                len(s.objects),len(bpy.data.meshes),len(bpy.data.materials),
                obj.lightgroup,obj["tideCircuit"],obj.hide_render,obj.hide_viewport)
    before = state()
    signatures = {}
    for trial in ("turn","tracery"):
        if trial=="tracery":
            receipt = tracery.build(s,water)
            assert receipt["roots_m"]==turn["roots_m"]
            assert obj.data!=prior and obj.lightgroup=="Cabin"
            assert not obj.data.validate()
            assert all(f.area>1e-10 for f in obj.data.polygons)
            assert len(obj.data.polygons)<len(prior.polygons)
            print(json.dumps(receipt),flush=True)
        regions = m.measure(obj,sea,solids,sun)
        print(trial,json.dumps(regions),flush=True)
        assert not regions["spring"]["px2"] and not regions["steps"]["px2"]
        if "--directions" in sys.argv:
            for mood in ("day","night"):
                full = json.loads((ARCHIVE/(mood+".json")).read_text(encoding="utf-8"))
                for key in ("seconds","moving","spring"):
                    assert full["parts"]["water"][key]==water[key]
                light = (m.ROT @ Vector(full["natural"]["direction"])).normalized()
                tests = m.measure(obj,sea,solids,light)
                print(mood,json.dumps({k:tests[k]["sunIndex"] for k in ("aft","bow","lower")}),
                      flush=True)
        if "--map" in sys.argv:
            target = Path(sys.argv[sys.argv.index("--map")+1])/(trial+".txt")
            signatures[trial] = pattern(obj,sea,solids,target)
            print(json.dumps(signatures[trial]),flush=True)
    if signatures:
        after = signatures["tracery"]
        before_map = signatures["turn"]
        for key in ("aft","bow","pulse"):
            assert after[key]["p95Run"]<before_map[key]["p95Run"]
            assert after[key]["covered"]>=before_map[key]["covered"]
        assert after["pulse"]["meanGap"]>before_map["pulse"]["meanGap"]
    wake = m.tree([obj])[0]
    panels = m.wet_panels(obj,wake,sea)
    assert panels==receipt["strips"]
    hits = m.tree([contacts])[0].overlap(wake)
    corners = {(contacts.data.polygons[i].center.x>0,contacts.data.polygons[i].center.y>0)
               for i,_ in hits}
    assert len(corners)==4
    offsets = [(Vector(root)-Vector(row["point_m"])).length*1e3
               for root,row in zip(receipt["roots_m"],car["contact"]["crossings"])]
    xy = [m.project(v.co) for v in obj.data.vertices]
    clear = [y for x,y in xy if 355<=x<=506]
    below = [y for x,y in xy if x>=554]
    print(json.dumps(dict(crossings=len(corners),wetPanels=panels,contactOffset_mm=offsets,
                          minSpringY=min(clear),maxShelfY=max(below),
                          yRange=[min(y for x,y in xy),max(y for x,y in xy)])),flush=True)
    assert min(clear)>374 and max(below)<454
    assert max(offsets)<3.
    assert tracery.restore(s) and not tracery.restore(s)
    assert state()==before and obj.data==prior
    assert turnwake.restore(s)
    assert old.data==original and not old.hide_render and not old.hide_viewport
    print("Both wake meshes restored.")


if __name__=="__main__":
    check()
