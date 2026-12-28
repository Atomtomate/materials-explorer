"""Measure streaks and intervening dark water in raw inlet Natural passes."""
import json
from math import ceil, floor, isfinite
from pathlib import Path
from statistics import median
import struct
import sys

from scenes.tide_gate.bench.cabin import compare


def sample(stem):
    doc = json.loads(stem.with_suffix(".json").read_text(encoding="utf-8"))
    if doc["view"]!="inlet":
        raise ValueError("The fixed wake bands require the original inlet camera")
    width,height = doc.get("fullSize",doc["size"])
    l,t,r,b = doc.get("clip",(0,0,width,height))
    sx,sy = width/1024,height/576
    field = {}
    with stem.with_name(stem.name+"-Natural.exr").open("rb") as f:
        w,h,top,channels = compare._header(f)
        assert [w,h]==doc["size"] and [r-l,b-t]==[w,h]
        offsets = struct.unpack(f"<{h}Q",f.read(8*h))
        pos = [channels.index(c)*w*4 for c in "RGB"]
        for j in range(max(t,floor(374*sy)),min(b,ceil(451*sy))):
            f.seek(offsets[j-t])
            scan,size = struct.unpack("<iI",f.read(8))
            if scan!=top+j-t or size!=w*len(channels)*4:
                raise ValueError("Unexpected EXR scanline")
            buf = f.read(size)
            rgb = zip(*(struct.unpack_from(f"<{w}f",buf,start) for start in pos))
            field[j] = [sum(k*v for k,v in zip(compare.Y,color)) for color in rgb]
    # The centres follow the turn in the 1024-wide inlet. Use equal bands
    # for both treatments. Avoid the spring pool, foils and foreground steps.
    def near(x):
        return 404.4-.134*(x-376)+.00031*(x-376)**2
    def far(x):
        return 388.7-.061*(x-376)+.000081*(x-376)**2
    def outer(x):
        return 392.8+.188*(625-x)

    def row(x,centre,start,end):
        return [median(field[j][x-l-halo:x-l+halo+1])
                for j in range(ceil((centre+start)*sy-.5),ceil((centre+end)*sy-.5))]
    halo = max(1,round(sx))
    def band(part,curve,last):
        columns = []
        for i in range(max(l+halo,ceil(379*sx)),min(r-halo,floor(last*sx))):
            x = (i+.5)/sx
            y = curve(x)
            if part=="outer":
                # Sample the unbroken sea on the two sides of the pulse.
                sample = row(i,y,-5,5)
                background = row(i,y,-9,-6)+row(i,y,6,9)
            else:
                sample = row(i,y,-4.25,4.25)
                background = row(i,.5*(near(x)+far(x)),-1.35,1.35)
            base = median(background)
            if not base>0 or not all(isfinite(v) for v in sample):
                continue
            peak = max(sample)
            bright = [v>1.8*base for v in sample]
            lengths = [len(k) for k in "".join("x" if v else " " for v in bright).split()]
            columns.append((peak/base,max(lengths,default=0)/sy,base))
        if not columns:
            return None
        ratios,runs,water = zip(*columns)
        return dict(columns_px=round(len(columns)/sx,2),waterY=round(median(water),6),
                    peakToWater=round(median(ratios),3),
                    brightColumnPercent=round(sum(v>0 for v in runs)/len(runs)*100,1),
                    p95Thickness_px=round(sorted(runs)[round((len(runs)-1)*.95)],2))

    try:
        metrics = {k:band(k,curve,last) for k,curve,last in
                   (("near",near,495),("far",far,495),("outer",outer,569))}
    except KeyError as err:
        raise ValueError("Supply the full inlet gate or a crop spanning all sampled rows") from err
    return dict(name=str(stem),mood=doc["mood"],gate=[width,height],clip=[l,t,r,b],
                samples=doc["samples"],seed=doc["seed"],bands=metrics)


if __name__=="__main__":
    for raw in sys.argv[1:]:
        print(json.dumps(sample(Path(raw).with_suffix("")),allow_nan=False))
