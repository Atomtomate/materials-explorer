"""Transfer only the geometric sun tests to model 5. No render or host edits."""
from argparse import ArgumentParser
from collections import Counter
from importlib import import_module
from math import cos, radians, sin
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from .. import spire, tight
from . import cone, disc, next_host
from .fixture import HERE, read, sha, write

RADIUS = radians(.35)
OPEN_TIDE = "Water · Open tide"
SLOP = .0001  # metres, expand the tested cone against rounded ray/mesh inputs


def fans():
    """Planes enclosing each path. The whole ideal return fan stops at z=0."""
    axis,x,y = cone.frame()
    phi = np.arange(16)*np.pi/8
    normals = sin(RADIUS)*axis + cos(RADIUS)*(np.cos(phi[:,None])*x + np.sin(phi[:,None])*y)
    out = {}
    for key,p in (("camera",cone.EYE),("water",cone.glint()),("incoming",cone.MIRROR),
                  ("return",cone.EYE)):
        n = normals if key!="return" else normals * [1,1,-1]
        # The mirror's forward leg uses the upward continuation of the
        # virtual-eye rays, restricted to the portion above sea level.
        out[key] = (np.vstack([n,[0,0,1]]),np.r_[n@p,0.])
    return out


def prune(scene,deps,shells):
    """Exclude a triangle only if a single plane separates ALL its vertices.

    Keep an entire object for exact BVH tracing if any triangle is unresolved.
    The return fan is tested independently of any obstruction to incident light.
    """
    axes = fans()
    result = {k:[] for k in axes}
    totals = {k:Counter() for k in axes}
    for entry in shells:
        name = entry[0]
        obj = scene.objects[name].evaluated_get(deps)
        mesh = obj.data
        mesh.calc_loop_triangles()
        coords = np.empty(len(mesh.vertices)*3,np.float32)
        mesh.vertices.foreach_get("co",coords)
        indices = np.empty(len(mesh.loop_triangles)*3,np.int32)
        mesh.loop_triangles.foreach_get("vertices",indices)
        indices = indices.reshape(-1,3)
        m = np.asarray([tuple(row) for row in obj.matrix_world])
        assert np.max(np.abs(m[3]-[0,0,0,1]))<1e-9
        world = coords.reshape(-1,3)@m[:3,:3].T + m[:3,3]
        for key,(n,h) in axes.items():
            if name==OPEN_TIDE and key!="camera":
                continue
            totals[key]["triangles"] += len(indices)
            totals[key]["objects"] += 1
            keep = indices
            for plane,offset in zip(n,h):
                inside = world@plane >= offset-SLOP
                if inside.all():
                    continue
                keep = keep[inside[keep].any(axis=1)]
                if not len(keep):
                    break
            if len(keep):
                result[key].append(entry)
                totals[key]["candidates"] += len(keep)
    audit = {k:dict(**v,retained=[o[0] for o in result[k]]) for k,v in totals.items()}
    return result,audit


def summarize(masks,cap,d,paint=None):
    a,b,c = masks["camera"],masks["water"],masks["mirror"]
    count = lambda m:int((m&cap).sum())
    groups = dict(waterOnly=count(b&~c),mirrorOnly=count(c&~b),both=count(b&c),neither=count(~(b|c)))
    assert sum(groups.values())==int(cap.sum())
    record = dict(clear={k:count(v) for k,v in masks.items()},intersection=groups,
                  cameraWater=count(a&b),cameraMirror=count(a&c),allThree=count(a&b&c),
                  rejectedOnReturn=count(masks["incoming"]&~masks["return"]),
                  horizontalWater=float(np.average(b,weights=cap*d[:,2])))
    if paint is not None:
        record["painted"] = {k:float(np.average(masks[k],weights=paint)) for k in ("camera","mirror")}
        record["centre"] = {k:bool(v[len(d)//2]) for k,v in masks.items()}
        record["fringeOpen"] = {k:int((v&~cap).sum()) for k,v in masks.items()}
    return record


def paths_for(sight,shells,arms,d,cap,arrays,key,paint=None,spiral=None):
    paths = {k:[] for k in ("camera","water","incoming","return")}
    eye,spot = Vector(cone.EYE),Vector(cone.glint())
    for i,ray in enumerate(d):
        if spiral:
            at,v = spiral["glint"][i]
        else:
            at = Vector(cone.MIRROR-cone.MIRROR[2]/ray[2]*ray)
            v = Vector(ray)
        delta = at-eye
        paths["camera"].append((eye,v,800.))
        paths["water"].append((spot,v,800.))
        paths["incoming"].append((at,v,800.))
        paths["return"].append((eye,delta.normalized(),delta.length))
    out = dict(directions=len(d),physical=int(cap.sum()))
    arrays[key+"_cap"] = cap
    for name in (*arms,"assembly"):
        masks,stops = {},{}
        for k,rays in paths.items():
            if name in arms:
                bvh = arms[name]
                mask = np.array([bvh.ray_cast(p,v,min(100.,length))[0] is None for p,v,length in rays])
            else:
                hits = [sight.trace(shells[k],p,v,limit)[0] for p,v,limit in rays]
                mask = np.array([v is None for v in hits])
                stops[k] = dict(Counter(v for v,inside in zip(hits,cap) if v and inside))
            masks[k] = mask
        masks["mirror"] = masks["incoming"] & masks["return"]
        out[name] = summarize(masks,cap,d,paint)
        if stops:
            out[name]["blocked"] = stops
        for k,v in masks.items():
            arrays[key+"_"+name+"_"+k] = v
    print(key,out["assembly"],flush=True)
    return out


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest",type=Path)
    folder = parser.parse_args().dest
    folder.mkdir(exist_ok=True,parents=True)
    file = folder/"transfer.json"
    masks = folder/"transfer.npz"
    if file.exists() or masks.exists():
        raise FileExistsError(folder)
    host,data = next_host.load(geometry=True)
    scene,rec = next_host.assemble(host,data,"dawn",geometry=True)
    sight = import_module("_t2_five.bench.sight")
    ref = data["sun"]
    assert np.linalg.norm(np.asarray(scene.camera.location)-cone.EYE)<1e-6
    deps = bpy.context.evaluated_depsgraph_get()
    bank = list(sight.visible_shells(scene,deps))
    assert sum(q[0]==OPEN_TIDE for q in bank)==1
    key = rec["natural"]
    assert (key["azimuth"],key["elevation"],key["angle"])==(22.5,8.2,.65)
    centre = sight.axis(22.5,8.2)
    directions = list(sight.disc(centre,.65,997))
    states = sight.beams(scene,bank,directions)
    arms = {"originalArm":None,"nestedArm":tuple(ref["trialArm"]["shape"])}
    for arm,k in zip(arms,("baselineArm","trialArm")):
        row = sight.test(states,arms[arm])
        row["shape"] = list(row["shape"]) if row["shape"] else None
        assert row==ref[k],row
    raw = sight.whole(scene,bank,states)
    assert raw["sun"]==ref["sun"] and raw["spots"]==ref["spots"]
    # Pinned support covers the admitted origins directly. Include the
    # actual moving water-plane footprint via its virtual-eye continuation.
    origins = np.unique(np.array([tuple(p) for p,d in states["lint"]]),axis=0)
    protected = np.vstack((cone.protected(),origins))
    supports = {}
    for name,rows in (("spire",spire.BANK),("ledge",tight.ledge(spire.BANK))):
        proof = cone.plane(rows,protected,22.5,RADIUS)
        assert proof[0]["lowerR"]>1
        supports[name] = dict(minR=proof[0]["lowerR"],closestPlaneMetres=min(r["marginMetres"] for r in proof))
    fast,audit = prune(scene,deps,bank)
    files = ("next_host.py","fixture.py","cone.py","disc.py","transfer.py")
    src = [HERE/name for name in files]+[HERE.parent/name for name in ("module.py","cumulus.py","spire.py","tight.py")]
    record = dict(reference=next_host.CAPTURE["sun"],sight=next_host.SIGHT,configured=rec["device"],
                  blender=rec["version"],source={p.name:sha(p) for p in src},natural=key,seed=1827,
                  replay=raw,arms={k:ref[k] for k in ("baselineArm","trialArm")},
                  eye=cone.EYE.tolist(),water=cone.glint().tolist(),admittedOrigins=len(origins),
                  coneDegrees=.35,slopMetres=SLOP,cloudClearance=supports,fans=audit)
    trees = {k:sight.gate(v) for k,v in arms.items()}
    arrays = {}
    d = np.asarray([tuple(v) for v in directions])
    first = record["spiral"] = paths_for(sight,fast,trees,d,np.ones(len(d),bool),arrays,"spiral",spiral=states)
    for k,target in (("originalArm",ref["baselineArm"]),("nestedArm",ref["trialArm"]),
                     ("assembly",{k:v["clear"] for k,v in ref["sun"].items()})):
        assert first[k]["clear"]["camera"]==target["eye"]
        assert first[k]["clear"]["incoming"]==target["glint"]
    # Independently confirm that culling preserves every sampled decision.
    dry = [e for e in bank if e[0]!=OPEN_TIDE]
    raw_shells = dict(camera=bank,water=dry,incoming=dry)
    raw_shells["return"] = dry
    check = {}
    paths_for(sight,raw_shells,{},d,np.ones(len(d),bool),check,"spiral",spiral=states)
    for k,v in check.items():
        assert np.array_equal(v,arrays[k]),k
    for n in (181,361):
        label = "grid"+str(n)
        keep,d,cap,paint = disc.grid(n)
        arrays[label+"_keep"] = keep
        record[label] = paths_for(sight,fast,trees,d,cap,arrays,label,paint)
    np.savez_compressed(masks,**arrays)
    record["masks"] = sha(masks)
    write(file,record)
    print("PASS model 5 transfer",audit,flush=True)


if __name__=="__main__":
    main()
