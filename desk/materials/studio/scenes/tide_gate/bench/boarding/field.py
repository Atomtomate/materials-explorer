"""Report the cabin witnesses plus the chine immediately below the hull."""
import json
from math import ceil, floor
from pathlib import Path
import struct
import sys
from unittest.mock import patch

from scenes.tide_gate.bench.cabin import compare

# This rectangle surrounds the fittings seen in model-9. It extends below
# the earlier blueHull witness, which omits much of the lower casting.
CHINE = (588,363,639,372)


def bright_runs(path):
    """Measure rows of raw orange spill over a fixed diagnostic threshold."""
    meta = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
    width,height = meta.get("fullSize",meta["size"])
    l,t,*_ = meta.get("clip",[0,0])
    a,b,c,d = CHINE
    left = floor(a*width/1024)-l
    top = floor(b*height/576)-t
    right = ceil(c*width/1024)-l
    bottom = ceil(d*height/576)-t
    threshold = .20
    longest = total = 0
    with path.with_name(path.name+"-Cabin.exr").open("rb") as f:
        w,h,origin,names = compare._header(f)
        offsets = struct.unpack(f"<{h}Q",f.read(8*h))
        pos = [names.index(c)*w*4+left*4 for c in "RGB"]
        for y in range(top,bottom):
            f.seek(offsets[y])
            scan,size = struct.unpack("<iI",f.read(8))
            if scan!=origin+y or size!=w*len(names)*4:
                raise ValueError("Unexpected EXR scanline")
            buf = f.read(size)
            run = 0
            for rgb in zip(*(struct.unpack_from(f"<{right-left}f",buf,j) for j in pos)):
                lit = sum(k*v for k,v in zip(compare.Y,rgb))>threshold
                run = run+1 if lit else 0
                total += lit
                longest = max(longest,run)
    return dict(thresholdY=threshold,brightPixels=total,totalPixels=(right-left)*(bottom-top),
                longestRowPx=longest,lengthAt1024=round(longest*1024/width,2))


def measure(frame):
    with patch.dict(compare.BOXES,{"chine":CHINE}):
        trial = compare.measure(frame)
    print(json.dumps(dict(frame=trial["frame"],case=trial["cabinTrial"],
                          size=trial["held"]["fullSize"],seed=trial["held"]["seed"],
                          samples=trial["held"]["samples"],
                          chineRuns=bright_runs(frame.with_suffix("")) if "chine" in trial["witnesses"] else None,
                          witnesses={k:dict(meanY=round(v["cabin"]["meanY"],7),
                                            p95Y=round(v["cabin"]["p95Y"],7),
                                            naturalY=round(v["naturalY"],7))
                                     for k,v in trial["witnesses"].items()})))


if __name__=="__main__":
    for stem in sys.argv[1:]:
        measure(Path(stem))
