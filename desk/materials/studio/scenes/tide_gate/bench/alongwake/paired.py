"""Compare the two raw or printed inlet EXRs at a fixed camera and placement."""
import json
from pathlib import Path
import sys
from field import masks,meter,read


def paired(scratch,before,after):
    mask = json.loads((scratch/"mask.json").read_text())
    rows = masks(mask)
    a,b = [meter(rows,read(path,mask["region"])) for path in (before,after)]
    def change(u,v):
        return f"{100*(v/u-1):+6.1f}" if abs(u)>1.e-6 else "    --"
    print("contact          area     before     after    dY%  dp50%  dp90%  dp98%    dR%    dB%")
    for key in ("all","aftNear","aftFar","bowNear","bowFar","fan","lip","trace","drop",
                "outside","channel",*sorted(k for k in a if "." in k)):
        x,y = a[key],b[key]
        ratios = [change(x[k],y[k]) for k in ("mean","median","p90","p98")]
        ratios += [change(x["rgb"][i],y["rgb"][i]) for i in (0,2)]
        print(f'{key:<15s} {x["px"]:6.2f} {x["mean"]:9.5f} {y["mean"]:9.5f}',*ratios)


if __name__=="__main__":
    paired(*(Path(arg) for arg in sys.argv[1:]))
