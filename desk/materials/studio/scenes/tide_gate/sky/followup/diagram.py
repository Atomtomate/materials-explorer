"""Plot measured geometric masks. No photography, lighting or display transform."""
from argparse import ArgumentParser
from pathlib import Path
import numpy as np
from .fixture import HERE, read, sha, write


def evaluate(folder):
    record = read(folder/"disc.json")
    assert record["masks"]==sha(folder/"disc.npz")
    data = np.load(folder/"disc.npz")
    masks = {}
    n = record["grid"]
    for key in ("camera","water","mirror"):
        mask = np.zeros((n,n),dtype=bool)
        mask[data["keep"]] = data["direct"] & data[key]
        assert int(mask.sum())==record["paths"][key]["directClear"]
        masks[key] = mask
    assert int(data["direct"].sum())==record["direct"]
    result = dict(size=n,physical=record["direct"],mask=record["masks"],
                  clear={k:int(v.sum()) for k,v in masks.items()},
                  overlap={a+"-"+b:int(np.count_nonzero(masks[a] & masks[b]))
                           for a,b in (("camera","water"),("camera","mirror"),("water","mirror"))})
    return result,masks


def runs(mask):
    paths = []
    for y,row in enumerate(mask):
        ends = np.flatnonzero(np.diff(np.r_[False,row,False]))
        for x,right in ends.reshape(-1,2):
            paths.append(f"M{x} {y}h{right-x}v1H{x}z")
    return "".join(paths)


def draw(record,masks):
    count = record["physical"]
    n = record["size"]
    colour = dict(camera="#ffcf83",water="#65e8de",mirror="#ff8d8a")
    # Equal-area solar coordinates, x towards increasing bearing, y down.
    radius = 187.5
    scale = radius*2.2/n
    cx,cy = 235,271
    l,t,w,h = -.345,.598,.862,.398
    x,y = cx+radius*l,cy+radius*t
    width,height = radius*w,radius*h
    inset_x,inset_y,expanded_width = 518,117,512
    zoom = expanded_width/width
    expanded_height = height*zoom
    layers = "".join(f'<path fill="{colour[key]}" d="{runs(mask)}"/>' for key,mask in masks.items())
    labels = []
    for pos,(key,label) in enumerate((("camera","Camera"),("water","Fixed water point"),("mirror","Flat mirror"))):
        y0 = 392+pos*32
        a = record["clear"][key]
        labels.append(f'<circle cx="527" cy="{y0-6}" r="6" fill="{colour[key]}"/>'
                      f'<text x="546" y="{y0}">{label}</text>'
                      f'<text x="903" y="{y0}" text-anchor="end">{a:,} rays</text>'
                      f'<text x="1030" y="{y0}" fill="{colour[key]}" text-anchor="end">{100*a/count:.3f}%</text>')
    shared = record["overlap"]["water-mirror"]
    assert sum(record["overlap"].values())==0, "Overlapping samples need a separate colour"
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="542" viewBox="0 0 1080 542" role="img" aria-labelledby="title description">
<title id="title">Which part of the dawn sun clears the gate?</title>
<desc id="description">Gold directions clear the gate for the camera. Teal rays reach a fixed sea-level point. Coral rays can reach the eye in an ideal flat reflection. The three sampled sets are disjoint.</desc>
<defs>
 <clipPath id="window"><rect x="{inset_x}" y="{inset_y}" width="{expanded_width}" height="{expanded_height}"/></clipPath>
 <g id="disc">
  <circle cx="{cx}" cy="{cy}" r="{radius}" fill="#243f52" stroke="#7193a5" stroke-width="1"/>
  <g transform="translate({cx-n*scale/2} {cy-n*scale/2}) scale({scale})" shape-rendering="crispEdges">{layers}</g>
  <path d="M{cx-6} {cy}h12 M{cx} {cy-6}v12" fill="none" stroke="#aac7cf"/>
 </g>
</defs>
<rect width="1080" height="542" fill="#0b1821"/>
<g fill="#f3efe3" font-family="Segoe UI, Arial, sans-serif" font-size="18">
 <text x="42" y="46" font-family="Georgia, serif" font-size="30">Which part of the dawn sun clears the gate?</text>
 <text x="1030" y="43" fill="#d2a566" text-anchor="end" font-size="15" letter-spacing="2">TIDE GATE   /   T2</text>
 <use href="#disc"/>
 <text x="518" y="94" fill="#b9cfda" font-size="16">Lower rim enlarged · {zoom:.2f}×</text>
 <path d="M{x+width} {y}H421L{inset_x} {inset_y}M{x+width} {y+height}H438L{inset_x} {inset_y+expanded_height}" stroke="#587585" stroke-width="1" fill="none"/>
 <rect x="{x}" y="{y}" width="{width}" height="{height}" fill="none" stroke="#bac8ce"/>
 <g clip-path="url(#window)">
  <rect x="{inset_x}" y="{inset_y}" width="{expanded_width}" height="{expanded_height}" fill="#071119"/>
  <use href="#disc" transform="translate({inset_x} {inset_y}) scale({zoom}) translate({-x} {-y})"/>
 </g>
 <rect x="{inset_x}" y="{inset_y}" width="{expanded_width}" height="{expanded_height}" fill="none" stroke="#7894a2"/>
 {''.join(labels)}
 <text x="{cx}" y="487" text-anchor="middle" fill="#b9cfda" font-size="15">0.65° disc · {count:,} equal-area samples</text>
 <text x="518" y="488" fill="#b9cfda" font-size="15">Shared directions for the two water paths · {shared}</text>
 <text x="42" y="522" fill="#a4bdc8" font-size="15">22.5° bearing · 8.2° altitude · Dark blue rays hit the gate. This geometry check excludes cloud, mist and ripples.</text>
</g>
</svg>'''


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path,help="Directory containing disc.npz and disc.json")
    parser.add_argument("--archive",action="store_true")
    args = parser.parse_args()
    result,masks = evaluate(args.folder)
    svg = draw(result,masks)
    path = (HERE if args.archive else args.folder)/"sightlines.svg"
    path.write_text(svg+"\n",encoding="utf-8")
    result["figure"] = sha(path)
    write(args.folder/"intersections.json",result)
    print(result)


if __name__=="__main__":
    main()
