"""Independent fixed glass/mount masks for the 21 degree crop, before reading pixels."""
from pathlib import Path
import numpy as np
import bpy
import cycles_device

from .prepare import LAB, digest, dump, read
from .paths import Host, Camera, RING
from .crop import BORDER


def main():
    cycles_device.configure(bpy.context.scene)
    host = Host("dawn")
    cam = Camera(host.g)
    x0,y0,x1,y1 = BORDER
    shape = (y1-y0, x1-x0)
    y,x = np.indices(shape)
    directions = cam.ray(np.stack((x+x0+.5,y+y0+.5), axis=-1))
    glass = np.zeros(shape,bool)
    east = np.zeros(shape,bool)
    for (j,i),ray in np.ndenumerate(directions[...,0]):
        hit = host.shell.first(cam.eye,directions[j,i])
        if hit is None:
            continue
        p,face = hit
        if host.along([cam.eye,p], RING):
            continue
        glass[j,i] = True
        east[j,i] = face in host.shell.east
    def dilate(mask, n):
        w = np.lib.stride_tricks.sliding_window_view(np.pad(mask, n), (1+2*n,)*2)
        return w.any(axis=(-2,-1))
    # No hardware in the adjacent comparison. Keep one pixel clear around the facet.
    rim = dilate(east,4) & ~dilate(east,1) & glass
    def coordinates(m):
        return np.stack((x[m]+x0,y[m]+y0),axis=-1).tolist()
    samples = dict(returnPixels=coordinates(east), neighbours=coordinates(rim),
                   frame=list(BORDER), dawn=digest(LAB/"dawn.json"), script=digest(__file__))
    assert len(samples["returnPixels"]) == 11 and len(samples["neighbours"]) > 40
    dump(LAB/"regions.json",samples)
    print("Verified current return and adjacent clear glass centres",east.sum(),rim.sum())


if __name__ == "__main__":
    main()
