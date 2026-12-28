"""Audit coincident cube faces near the original controls after the crest test."""
from argparse import ArgumentParser
from itertools import product
from math import cos, radians, sin
from pathlib import Path
import bpy
import cycles_device
import numpy as np
from .. import module as base
from . import boundary, cone
from .fixture import HERE, load, sha, write, SURVEY
from .render import PLUG


def rectangles(bank):
    cubes = np.array(bank)
    lo,hi = cubes[:,:3]-cubes[:,3:],cubes[:,:3]+cubes[:,3:]
    out = []
    for i,box in enumerate(bank):
        for j in range(i+1,len(bank)):
            l,r = np.maximum(lo[i],lo[j]),np.minimum(hi[i],hi[j])
            if (l>r).any():
                continue
            for k,side,other in product(range(3),(lo,hi),(lo,hi)):
                if side[i,k]!=other[j,k]:
                    continue
                a,b = l.copy(),r.copy()
                a[k] = b[k] = side[i,k]
                corners = np.unique(list(product(*zip(a,b))),axis=0)
                assert len(corners)==4
                out.append((i,j,corners))
    assert len(out)==boundary.coincidences(bank)["cube"]["facePairs"]
    return out


def projection(corners):
    """A positive-depth perspective rectangle projects inside its corner bounds."""
    x,y,z = (corners-cone.EYE).T
    xp = 512+1024/1.125*x*np.hypot(1,.012)/(y+.012*z)
    yp = 288-1024/1.125*(z-.012*y)/(y+.012*z)
    return [float(xp.min()),float(yp.min()),float(xp.max()),float(yp.max())]


def distance(corners,origins,az):
    axis,x,y = cone.frame(az)
    phi = np.arange(720)*np.pi/360
    radius = radians(.35)
    n = sin(radius)*axis + cos(radius)*(np.cos(phi[:,None])*x + np.sin(phi[:,None])*y)
    lower = np.min(origins@n.T,axis=0)-np.max(corners@n.T,axis=0)
    return float(lower.max())


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("analysis",type=Path)
    folder = parser.parse_args().analysis
    folder.mkdir(exist_ok=True,parents=True)
    file = folder/"faces.json"
    if file.exists():
        raise FileExistsError(file)
    load()
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    device = cycles_device.configure(s)
    src = [HERE/name for name in ("fixture.py","cone.py","render.py","boundary.py","faces.py")]
    src += [HERE.parent/"module.py",HERE.parent/"tight.py"]
    windows = dict(baseCore=(799,134,829,166),aperture=(883,152,894,163),gap=(861,139,877,156))
    record = dict(reference=SURVEY,source={p.name:sha(p) for p in src},configured=device,
                  radiusDegrees=.35,windows=windows,faces=[])
    square = list(product((-.25,.25),(-.25,.25),(0.,)))
    def origins(az):
        return np.vstack([cone.protected(az),np.array(square)+[-1.,-.5,1.02],
                          np.array(square)+[13/3,43/6,0.]])
    for i,j,corners in rectangles((*base.BANK,PLUG)):
        bounds = projection(corners)
        l,t,r,b = bounds
        # Expand by two pixels to allow for antialias filtering.
        possible = [k for k,(x,y,u,v) in windows.items()
                    if l-2<u and r+2>x and t-2<v and b+2>y]
        margins = {str(az):distance(corners,origins(az),az) for az in (22.5,25.)}
        assert min(margins.values())>0
        row = dict(objects=[i,j],addedWithPlug=j==len(base.BANK),corners=corners.tolist(),
                   projected=bounds,possibleWindows=possible,minimumMargins=margins)
        record["faces"].append(row)
        print(i,j,bounds,possible,margins,flush=True)
    write(file,record)


if __name__=="__main__":
    main()
