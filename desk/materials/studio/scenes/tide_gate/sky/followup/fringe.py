"""Is the short notch near x=951 y=58 a coincident boundary or the actual field?"""
from argparse import ArgumentParser
from pathlib import Path
import bpy
import cycles_device
import numpy as np
from .. import tight, spire, module as base
from . import boundary, cone, optics, relay, next_host
from .fixture import HERE, load, sha, write


def rays(n):
    v,u,j,i = np.meshgrid(np.arange(56,61),np.arange(951,958),np.arange(n),np.arange(n),indexing="ij")
    x = (u+(i+.5)/n-512)*1.125/1024
    y = (288-v-(j+.5)/n)*1.125/1024
    d = np.stack([x*np.sqrt(1+.012**2),1-.012*y,.012+y],axis=-1).reshape(-1,3)
    return d/np.linalg.norm(d,axis=1)[:,None]


def support(rows):
    """Conservative separation over the entire 7 by 5 perspective window.

    Every unnormalised ray is a convex combination of the four corner
    directions. In local coordinates we seek a unit normal with n·d >= 0
    at all four corners and n·eye > 1. Such a plane excludes the whole
    ellipsoid. Testing fewer possible normals can only weaken this proof.
    """
    x,y = np.array([951,958,958,951]),np.array([56,56,61,61])
    u,v = (x-512)*1.125/1024,(288-y)*1.125/1024
    corners = np.stack([u*np.sqrt(1+.012**2),1-.012*v,.012+v],axis=1)
    excluded,possible = [],[]
    for i,box in enumerate(rows):
        direction = corners/box[3:]
        origin = (cone.EYE-box[:3])/box[3:]
        forward = direction.mean(axis=0)
        forward /= np.linalg.norm(forward)
        witnesses = []
        for group in [(j,) for j in range(4)]+[(j,(j+1)%4) for j in range(4)]:
            edge = direction[list(group)].T
            n = origin-edge@np.linalg.lstsq(edge,origin,rcond=None)[0]
            n = n/np.linalg.norm(n)+1e-9*forward
            n /= np.linalg.norm(n)
            if (direction@n).min()>1e-13:
                # Extra slack on the reported lower bound.
                witnesses.append((float(origin@n)-1e-9,n.tolist()))
        if witnesses and max(witnesses)[0]>1:
            lower,normal = max(witnesses)
            excluded.append(dict(id=i,lowerR=lower,normal=normal))
        else:
            t,r,_ = cone.closest(cone.EYE,corners,box)
            possible.append(dict(id=i,cornerUpperR=float(r.max()),cornersHit=bool((t>0).all() and (r<1).all())))
    return dict(possible=possible,excluded=len(excluded),closestExcluded=min(excluded,key=lambda q:q["lowerR"]))


def audit(field,rows,n,steps):
    d = rays(n)
    eye = np.broadcast_to(cone.EYE,d.shape)
    limits = boundary.planes()[0]
    hits = {}
    tau = np.zeros(len(d))
    pixels = lambda v:v.reshape(5,7,n*n).mean(axis=-1)
    for i,box in enumerate(rows):
        ranges = list(boundary.clip(limits,cone.EYE,d,box))
        if not (ranges[0][1]>0).any():
            continue
        field.bounds = (box,)
        depth = -np.log(optics.integrate(field,eye,d,steps))
        tau += depth
        stats = dict(transform=box,minimumRadius=float(cone.closest(eye,d,box)[1].min()),
                     meanOpticalDepthByRow=pixels(depth).mean(axis=1).tolist(),
                     contributingSubrays=int((depth>0).sum()))
        for mode,(start,end) in zip(("cube","tight","ellipsoid"),ranges):
            stats[mode] = dict(touched=int((end>0).sum()),meanChordByRow=pixels(end-start).mean(axis=1).tolist())
        hits[str(i)] = stats
    field.bounds = rows
    a = pixels(1-np.exp(-tau))
    radial = pixels(1-cone.radial_floor(rows,eye,d,base.PEAK)[0])
    pairs = boundary.coincidences(rows)
    touched = {kind:[pair for pair in b["indices"] if all(str(i) in hits for i in pair)]
               for kind,b in pairs.items()}
    return dict(subrays=len(d),samplesAcrossPixel=n,stepsPerChord=steps,contacts=hits,
                possibleFacePairs=touched,opacity=a.tolist(),meanByRow=a.mean(axis=1).tolist(),
                filledRadialMean=radial.mean(axis=1).tolist())


def first_order(field,moon):
    """The same central direction and first-scatter estimator as the shadow test."""
    d = rays(1)
    light = cone.frame(*moon)[0]
    p,w = relay.first_scatter(field,d,.125)
    lit, _ = relay.to_light(field,p[w>0],light,128)
    shadow = np.zeros_like(w)
    shadow[w>0] = w[w>0]*lit
    g = base.PHASE
    phase = (1-g*g)/(4*np.pi*(1+g*g-2*g*(d@light))**1.5)
    row = lambda v:v.reshape(5,7).mean(axis=1)
    return dict(moon=moon,opacity=row(w.sum(axis=1)).tolist(),
                visibility=(row(shadow.sum(axis=1))/row(w.sum(axis=1))).tolist(),
                gainPerSr=row(phase*shadow.sum(axis=1)).tolist())


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("analysis",type=Path)
    folder = parser.parse_args().analysis
    folder.mkdir(exist_ok=True,parents=True)
    file = folder/"fringe.json"
    if file.exists():
        raise FileExistsError(file)
    load()
    host,_ = next_host.load()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    device = cycles_device.configure(scene)
    paths = [HERE/name for name in ("fixture.py","next_host.py","boundary.py","cone.py","optics.py",
                                    "opacity.py","relay.py","fringe.py")]
    paths += [HERE.parent/name for name in ("module.py","cumulus.py","spire.py","tight.py")]
    record = dict(reference=next_host.CAPTURE["night"],configured=device,box=(951,56,958,61),
                  source={p.name:sha(p) for p in paths},cases={})
    field = optics.Density("spire")
    for label,rows in (("spire",spire.BANK),("ledge",tight.ledge(spire.BANK))):
        case = record["cases"][label] = {}
        for n,steps in ((1,80),(1,512),(5,512)):
            case[f"{n}x{n}-{steps}"] = audit(field,rows,n,steps)
        case["single"] = first_order(field,host.vault.KEY["night"][:2])
        for k,r in case.items():
            print(label,k,r.get("meanByRow",r.get("gainPerSr")),flush=True)
        case["support"] = support(rows)
        print(label,"continuous support",case["support"],flush=True)
    # An additional control uses the same body positions with smoother edges.
    record["smooth"] = audit(optics.Density("towers"),tight.ledge(spire.BANK),1,512)
    print("smooth",record["smooth"]["meanByRow"],flush=True)
    write(file,record)


if __name__=="__main__":
    main()
