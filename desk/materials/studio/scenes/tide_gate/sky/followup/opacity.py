"""Measure the angular silhouette independent of the host's sky, lights and denoiser."""
from argparse import ArgumentParser
from pathlib import Path
import bpy
import cycles_device
import numpy as np
from . import cone, optics
from .. import tight, spire
from .fixture import load, sha, write, SURVEY, HERE

# Bounds in pixels of the 1024 × 576 inlet, from top left, end excluded.
BOXES = dict(crown=(792,0,980,130),mechanism=(756,147,862,207),rings=(616,14,772,81),
             pine=(480,59,585,160),west=(60,16,361,146),gap=(878,146,901,169))


def rays(w):
    # Centre samples from the same camera as expose.camera('inlet').
    scale = np.sqrt(1+.012**2)
    y = (w*9/32-np.arange(w*9//32)-.5)*1.125/w
    x = (np.arange(w)+.5-w/2)*1.125/w
    u,v = np.meshgrid(x,y)
    d = np.stack((u,(1-.012*v)/scale,(.012+v)/scale),axis=-1).reshape(-1,3)
    return d/np.linalg.norm(d,axis=1)[:,None]


def stats(opacity):
    result = {}
    for name,(x0,y0,x1,y1) in BOXES.items():
        area = opacity[y0:y1,x0:x1]
        result[name] = dict(mean=float(area.mean()),aboveHalf=float((area>=.5).mean()),
                            belowTenth=float((area<.1).mean()),maximum=float(area.max()))
    l,t,r,b = BOXES["crown"]
    cut = opacity[t:b,l:r] >= .5
    # Ignore solitary specks. Measure the first row with eight or more
    # optically substantial samples, plus the median crown height by column.
    rows = np.flatnonzero(cut.sum(axis=1)>=8)
    heights = np.where(cut.any(axis=0),b-cut.argmax(axis=0),0)
    result["crown"].update(firstRow=int(rows.min()) if rows.size else None,
                            medianHeight=float(np.median(heights)))
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest",type=Path)
    parser.add_argument("--steps",type=int,default=80)
    modes = ("base","layout","crown","towers","spire","ledge")
    parser.add_argument("--treatments",nargs="+",choices=modes,default=modes)
    args = parser.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    if (args.dest/"opacity.json").exists():
        raise FileExistsError(args.dest)
    load()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    device = cycles_device.configure(bpy.context.scene)
    out = dict(reference=SURVEY,method="Centre-ray extinction from Blender fields on CPU",
               size=[1024,288],configured=device,steps=args.steps,boxes=BOXES,variants={},
               source={p.name:sha(p) for p in (Path(__file__),Path(optics.__file__),Path(cone.__file__),
                                                HERE.parent/"module.py",HERE.parent/"cumulus.py",
                                                HERE.parent/"spire.py",HERE.parent/"tight.py")})
    d = rays(1024)
    for treatment in args.treatments:
        field = optics.Density("spire" if treatment=="ledge" else treatment)
        if treatment=="ledge":
            field.bounds = tight.ledge(spire.BANK)
        T = optics.integrate(field,np.broadcast_to(cone.EYE,d.shape),d,args.steps)
        opacity = (1-T).reshape(288,1024)
        stats_ = stats(opacity)
        image = args.dest/(treatment+".f32")
        opacity.astype("<f4").tofile(image)
        out["variants"][treatment] = dict(sha=sha(image),regions=stats_)
        print(treatment,stats_,flush=True)
    write(args.dest/"opacity.json",out)


if __name__=="__main__":
    main()
