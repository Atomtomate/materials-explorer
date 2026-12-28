"""Meter original and optional paired group EXRs with the same physical masks."""
from collections import defaultdict
import json
from pathlib import Path
import struct
import sys


def _text(f):
    b = bytearray()
    while part:=f.read(1):
        if part==b"\0":
            return b.decode("ascii")
        b.extend(part)
    raise EOFError("Incomplete header")


def read(path,area):
    """Read the host's raw, uncompressed scanline RGB floats in the inlet ROI."""
    with open(path,"rb") as f:
        assert struct.unpack("<I",f.read(4))[0]==20000630
        f.read(4)
        attrs = {}
        while key:=_text(f):
            _text(f)
            size = struct.unpack("<I",f.read(4))[0]
            attrs[key] = f.read(size)
        assert attrs["compression"]==b"\0"
        channels,raw,p = [],attrs["channels"],0
        while raw[p]:
            end = raw.index(0,p)
            channels.append(raw[p:end].decode("ascii").split(".")[-1])
            typ,_,sx,sy = struct.unpack_from("<4I",raw,end+1)
            assert (typ,sx,sy)==(2,1,1)
            p = end+17
        x,y,a,b = struct.unpack("<4i",attrs["dataWindow"])
        width,height = a-x+1,b-y+1
        assert (width,height) in ((1024,576),(area[2]-area[0],area[3]-area[1]))
        ox,oy = (0,0) if (width,height)==(1024,576) else area[:2]
        offsets = struct.unpack(f"<{height}Q",f.read(height*8))
        planes = [channels.index(k)*width*4 for k in "RGB"]
        result = {}
        for j in range(area[1],area[3]):
            f.seek(offsets[j-oy]+8)
            row = f.read(width*4*len(channels))
            for i in range(area[0],area[2]):
                result[i,j] = tuple(struct.unpack_from("<f",row,pos+(i-ox)*4)[0] for pos in planes)
    return result


def masks(doc):
    size = doc["n"]**2
    rows = defaultdict(dict)
    for cell,entries in doc["pixels"].items():
        y,x = map(int,cell.split(","))
        counts = defaultdict(int)
        for tag,n in entries.items():
            label,root = tag.split(".")
            if root=="outside":
                counts["outside"] += n
                continue
            for key in ("all",root,label,tag):
                counts[key] += n
        for key,count in counts.items():
            rows[key][x,y] = count/size
    for y in range(365,384):
        for x in range(523,674):
            if (x,y) not in rows["all"] and (x,y) not in rows["outside"]:
                if 379<=y<=382 and 600<=x<=627:
                    rows["channel"][x,y] = 1.
    return rows


def meter(rows,image):
    Y = lambda rgb:sum(k*v for k,v in zip((.2126,.7152,.0722),rgb))
    stats = {}
    for key,weights in rows.items():
        total = sum(weights.values())
        values = sorted((Y(image[p]),w) for p,w in weights.items())
        acc = 0.
        q = {}
        for value,w in values:
            acc += w
            for f in (50,90,98):
                if acc*100>=f*total and f not in q:
                    q[f] = value
        rgb = [sum(w*image[p][j] for p,w in weights.items())/total for j in range(3)]
        stats[key] = dict(px=round(total,3),mean=round(Y(rgb),6),
                          median=round(q[50],6),p90=round(q[90],6),p98=round(q[98],6),
                          rgb=[round(v,5) for v in rgb])
    return stats


def main():
    directory = Path(sys.argv[1])
    doc = json.loads((Path(sys.argv[2])/"mask.json").read_text())
    rows = masks(doc)
    for tag in sys.argv[3:] or ("night","dawn","day"):
        for suffix in ("-Natural","-Cabin",""):
            path = directory/(tag+suffix+".exr")
            if not path.exists():
                continue
            stats = meter(rows,read(path,doc["region"]))
            print(json.dumps(dict(tag=tag+suffix,measure=stats)))


if __name__=="__main__":
    main()
