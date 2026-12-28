"""Read the archived or fresh raw Cabin and Natural passes. Standard library only."""
import argparse
import json
from math import floor, ceil, isfinite
from pathlib import Path
import struct
from statistics import fmean, median

# Bounds in the original 1024 x 576 gate. Right and bottom are exclusive.
BOXES = {"windows":(576,339,655,348), "blueHull":(581,354,646,367),
         "channel":(590,397,633,440), "wideChannel":(570,391,653,457)}
Y = (.2126,.7152,.0722)


def _string(f):
    b = bytearray()
    while True:
        new = f.read(1)
        if not new:
            raise EOFError("Incomplete EXR header")
        if new == b"\0":
            return b.decode("ascii")
        b.extend(new)


def _header(f):
    magic, version = struct.unpack("<II",f.read(8))
    if magic != 20000630 or version & (0x200 | 0x800 | 0x1000):
        raise ValueError("Expected a single, flat scanline OpenEXR")
    attrs = {}
    while key := _string(f):
        _string(f)
        length, = struct.unpack("<I",f.read(4))
        attrs[key] = f.read(length)
    if attrs["compression"] != b"\0":
        raise ValueError("Select the uncompressed linear EXR from the Studio worker")
    channels, pos, blob = [], 0, attrs["channels"]
    while blob[pos]:
        end = blob.index(0,pos)
        channels.append(blob[pos:end].decode("ascii").split(".")[-1])
        typ, _, xs, ys = struct.unpack_from("<4I",blob,end+1)
        if (typ,xs,ys)!=(2,1,1):
            raise ValueError("Expected full resolution 32-bit float channels")
        pos = end+17
    x0,y0,x1,y1 = struct.unpack("<4i",attrs["dataWindow"])
    return x1-x0+1, y1-y0+1, y0, channels


def _stats(rgb):
    luma = sorted(sum(v*k for v,k in zip(t,Y)) for t in rgb)
    if not all(map(isfinite,luma)):
        raise ValueError("Nonfinite radiance in the witness")
    return dict(pixels=len(luma), meanY=fmean(luma), medianY=median(luma),
                p95Y=luma[round((len(luma)-1)*.95)],p99Y=luma[round((len(luma)-1)*.99)],
                meanRGB=[fmean(channel) for channel in zip(*rgb)])


def read(path, record):
    full = record.get("fullSize",record["size"])
    clip = record.get("clip",(0,0,*full))
    boxes = {}
    for key,(a,b,c,d) in BOXES.items():
        x0,y0 = floor(a*full[0]/1024)-clip[0], floor(b*full[1]/576)-clip[1]
        x1,y1 = ceil(c*full[0]/1024)-clip[0], ceil(d*full[1]/576)-clip[1]
        if x0>=0 and y0>=0 and x1<=clip[2]-clip[0] and y1<=clip[3]-clip[1]:
            boxes[key] = (x0,y0,x1,y1)
    if not boxes:
        raise ValueError("No complete witness in this crop")
    rows = {k:[] for k in boxes}
    with path.open("rb") as f:
        w,h,top,names = _header(f)
        if [w,h] != record["size"]:
            raise ValueError(f"{path.name} disagrees with the host record")
        offsets = struct.unpack(f"<{h}Q",f.read(8*h))
        pos = [names.index(c)*w*4 for c in "RGB"]
        for y in range(min(b[1] for b in boxes.values()),max(b[3] for b in boxes.values())):
            f.seek(offsets[y])
            scan, size = struct.unpack("<iI",f.read(8))
            if scan != top+y or size != w*len(names)*4:
                raise ValueError("Unexpected EXR scanline")
            buf = f.read(size)
            for key,(a,b,c,d) in boxes.items():
                if b<=y<d:
                    rows[key].extend(zip(*(struct.unpack_from(f"<{c-a}f",buf,j+a*4) for j in pos)))
    return {k:_stats(values) for k,values in rows.items()}


def measure(path):
    if path.suffix in (".json",".png",".exr"):
        path = path.with_suffix("")
    record = json.loads(path.with_suffix(".json").read_text(encoding="utf-8"))
    if record["view"] != "inlet":
        raise ValueError("The fixed windows and water witnesses require the inlet gate")
    groups = {name:read(path.with_name(path.name+"-"+name+".exr"), record)
              for name in ("Cabin","Natural")}
    rows = {}
    for key,source in groups["Cabin"].items():
        natural = groups["Natural"][key]
        rows[key] = dict(cabin=source,naturalY=natural["meanY"],
                         cabinToNatural=source["meanY"]/natural["meanY"] if natural["meanY"] else None)
    held = {k:record.get(k) for k in ("mood","camera","fit","seed","samples","lights",
                                      "exposure","volumeBounces","clampIndirect")}
    held["fullSize"] = record.get("fullSize",record["size"])
    source = record.get("parts",{}).get("ferry",{}).get("cabin",{})
    return dict(frame=str(path),held=held,witnesses=rows,cabinTrial=source.get("state","original"),
                budgetY=source.get("totalAreaY"))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("frames",nargs="+",type=Path,help="Frame stem or JSON. Supply reference first.")
    results = [measure(path) for path in parser.parse_args().frames]
    reference = results[0]
    for trial in results[1:]:
        trial["differentSettings"] = [key for key,v in trial["held"].items()
                                      if v != reference["held"].get(key)]
        for key,row in trial["witnesses"].items():
            if key in reference["witnesses"]:
                value = reference["witnesses"][key]["cabin"]["meanY"]
                row["gainAgainstFirst"] = row["cabin"]["meanY"]/value if value else None
    print(json.dumps(results,indent=2,allow_nan=False))


if __name__=="__main__":
    main()
