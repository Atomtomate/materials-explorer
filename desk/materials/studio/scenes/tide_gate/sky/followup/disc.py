"""Cross the actual cloud chords and frozen geometry on the SAME disc grid."""
from argparse import ArgumentParser
from collections import Counter
from importlib import import_module
from math import exp, radians
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from .. import cumulus, spire, module as base
from . import cone, optics
from .fixture import HERE, SURVEY, load, read, setup, sha, write
from .render import PLUG


def grid(n):
    """Lambert equal-area projection. The visible rim uses chord distance."""
    axis, right, down = cone.frame()
    x = (np.arange(n)+.5-n/2)*2.2/n
    u,v = np.meshgrid(x,x)
    chord = cone.RHO*np.hypot(u,v)
    keep = chord<=1.07*cone.RHO
    c = chord[keep]
    dirs = (1-.5*c**2)[:,None]*axis
    dirs += cone.RHO*np.sqrt(1-.25*c**2)[:,None]*(u[keep,None]*right+v[keep,None]*down)
    assert np.max(abs(np.linalg.norm(dirs,axis=1)-1)) < 1e-10
    direct = c<=2*np.sin(.5*cone.RHO)
    # vault.sky calls paint.smooth(delta,1.07*rho,.85*rho).
    t = np.clip((1.07-c/cone.RHO)/.22,0,1)
    return keep,dirs,direct,t*t*(3-2*t)


def mask(paths, shells, mode, dirs, physical):
    camera = Vector(cone.EYE)
    spot = Vector(cone.glint())
    dry = [m for m in shells if m[0]!="Water · Open tide"]
    assert len(dry)+1==len(shells)
    def blocker(d):
        v = Vector(d)
        if mode=="camera":
            return paths.trace(shells,camera,v)[0]
        if mode=="water":
            return paths.trace(dry,spot,v)[0]
        at = Vector(cone.MIRROR-cone.MIRROR[2]/d[2]*d)
        delta = at-camera
        return paths.trace(dry,camera,delta.normalized(),delta.length)[0] or paths.trace(dry,at,v)[0]
    hits = [blocker(d) for d in dirs]
    direct = Counter(who or "clear" for who,cap in zip(hits,physical) if cap)
    outer = Counter(who or "clear" for who,cap in zip(hits,physical) if not cap)
    return np.array([hit is None for hit in hits]), dict(physical=direct,fringe=outer)


def all_rays(origins):
    """Uniform floor over ALL nominal-disc directions and an entire origin hull."""
    rows = []
    axis = cone.frame()[0]
    for b in cone.plane(base.BANK,origins):
        if b["lowerR"]>=1.:
            continue
        size = base.BANK[b["id"]][3:]
        speed = np.linalg.norm(axis/size)-cone.RHO/min(size)
        assert speed>0
        tau = float(cone.upper(b["lowerR"],speed,base.PEAK))
        rows.append(dict(id=b["id"],lowerR=b["lowerR"],maxTau=tau))
    return dict(minFloor=exp(-sum(row["maxTau"] for row in rows)),contributors=rows)


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("rays",type=Path)
    parser.add_argument("dest",type=Path)
    parser.add_argument("--size",type=int,default=181)
    args = parser.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    file = args.dest/"disc.json"
    if file.exists():
        raise FileExistsError(file)
    host,reference = load()
    paths = import_module("_t2_frozen.bench.paths")
    solar = import_module("_t2_frozen.bench.solar")
    s,rec = setup(host,"dawn",contents="survey",width=1440,samples=1,seed=1827,limit=5)
    assert rec["source"]==reference["source"]
    shells = list(paths.visible_shells(s,bpy.context.evaluated_depsgraph_get()))
    assert args.size%2
    keep,dirs,physical,visible = grid(args.size)
    out = dict(reference=SURVEY,blender=rec["version"],deviceConfigured=rec["device"],
               source={p.name:sha(p) for p in (Path(__file__),Path(optics.__file__),Path(cone.__file__),
                     HERE/"render.py",HERE/"fixture.py",Path(base.__file__),
                     Path(cumulus.__file__),Path(spire.__file__))},
               frozenProbes={p.name:sha(p) for p in (Path(paths.__file__),Path(solar.__file__))},
               grid=args.size,directions=len(dirs),direct=int(physical.sum()),paths={})
    assert sha(args.rays/"paths.npz")==read(args.rays/"paths.json")["checksum"]
    original = np.load(args.rays/"paths.npz")
    i,j = original["cells"].T
    origins = original["origins"][i]
    light = original["directions"][j]
    out["prism"] = all_rays(cone.prism())
    out["activeOrigins"] = all_rays(original["origins"][np.unique(i)])
    # Positive control. Only the added ellipsoid differs from the original rig.
    field = optics.Density()
    field.bounds = (PLUG,)
    plug = optics.integrate(field,origins,light/np.linalg.norm(light,axis=1)[:,None],128)
    out["hatchPlugFactor"] = dict(mean=float(plug.mean()),min=float(plug.min()),max=float(plug.max()))
    out["candidateWide"] = {}
    for label,bank in (("crown",cumulus.BANK),("spire",spire.BANK)):
        out["candidateWide"][label] = {}
        for az in (22.5,25.):
            planes = cone.plane(bank,cone.protected(az),az,radians(.35))
            assert planes[0]["lowerR"]>1 and 2*np.sin(radians(.35)/2)>1.07*cone.RHO
            out["candidateWide"][label][str(az)] = dict(minR=planes[0]["lowerR"],
                           closestPlaneMetres=min(v["marginMetres"] for v in planes))
    fields = dict(keep=keep,direct=physical,visible=visible)
    for name,p in (("camera",cone.EYE),("mirror",cone.MIRROR),("water",cone.glint())):
        allowed,contacts = mask(paths,shells,name,dirs,physical)
        print(name,contacts,flush=True)
        eye = np.broadcast_to(p,dirs.shape)
        field.bounds = base.BANK
        field.max_signed = None
        original_t = optics.integrate(field,eye,dirs,128)
        signed = field.max_signed
        field.bounds = (PLUG,)
        closed_t = original_t*optics.integrate(field,eye,dirs,128)
        fields[name] = allowed
        fields[name+"_base"] = original_t
        fields[name+"_plug"] = closed_t
        def row(w):
            avg = lambda v: float(np.average(v,weights=w))
            return dict(openGeometry=avg(allowed),
                        baseCloudOnly=avg(original_t),plugCloudOnly=avg(closed_t),
                        baseJoint=avg(original_t*allowed),plugJoint=avg(closed_t*allowed))
        a = dict(contacts=contacts,centralGeometry=bool(allowed[len(dirs)//2]),directClear=int((allowed&physical).sum()),
                 maxBeforeClamp=signed,minCloud=float(original_t.min()),uniform=row(physical))
        if name=="water":
            a["horizontal"] = row(physical*dirs[:,2])
        else:
            a["painted"] = row(visible)
        out["paths"][name] = a
        print(name,a,flush=True)
    matrix = args.dest/"disc.npz"
    np.savez_compressed(matrix,**fields)
    out["masks"] = sha(matrix)
    write(file,out)


if __name__=="__main__":
    main()
