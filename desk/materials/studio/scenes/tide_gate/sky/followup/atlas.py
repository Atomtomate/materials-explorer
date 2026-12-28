"""Plot and verify the shared solar directions in the model-5 transfer."""
from argparse import ArgumentParser
from pathlib import Path
import numpy as np
from .diagram import runs
from .fixture import HERE, read, sha, write


def check(folder):
    data = read(folder/"transfer.json")
    assert data["masks"]==sha(folder/"transfer.npz")
    z = np.load(folder/"transfer.npz")
    rows = {}
    for grid in ("spiral","grid181","grid361"):
        rec = data[grid]
        cap = z[grid+"_cap"]
        assert len(cap)==rec["directions"] and int(cap.sum())==rec["physical"]
        for scene in ("originalArm","nestedArm","assembly"):
            obj = rec[scene]
            sample = lambda name:z[f"{grid}_{scene}_{name}"]
            masks = {k:sample(k)&cap for k in obj["clear"]}
            assert {k:int(v.sum()) for k,v in masks.items()}==obj["clear"]
            assert np.array_equal(sample("mirror"),sample("incoming")&sample("return"))
            fixed,moving = masks["water"],masks["mirror"]
            shared = fixed&moving
            groups = {"waterOnly":fixed&~moving,"mirrorOnly":moving&~fixed,
                      "both":shared,"neither":cap&~(fixed|moving)}
            assert {k:int(v.sum()) for k,v in groups.items()}==obj["intersection"]
            assert int((shared&masks["camera"]).sum())==obj["allThree"]
            if grid=="grid361":
                keep = z[grid+"_keep"]
                assert keep.shape==(361,361)
                rows[scene] = {}
                for key in ("camera","water","mirror","both"):
                    mask = np.zeros_like(keep)
                    mask[keep] = shared if key=="both" else masks[key]
                    rows[scene][key] = mask
    return data,rows


def draw(data,rows):
    n = 361
    physical = data["grid361"]["physical"]
    radius,cy = 115,226
    scale = 2.2*radius/n
    labels = [("camera","Direct eye","#ffcf83"),("water","Fixed point","#66e9db"),
              ("mirror","Flat mirror","#ff988c"),("both","Both water paths","#eaf6ff")]
    panels = []
    for i,(k,label,ink) in enumerate(labels):
        x = 278+241*i
        mask = rows["assembly"][k]
        count = int(mask.sum())
        text = []
        for j,key in enumerate(("originalArm","nestedArm","assembly")):
            rays = int(rows[key][k].sum())
            text.append(f'<text x="{x}" y="{426+j*31}" fill="{ink if j==2 else "#b1c9d6"}">{rays:,}</text>')
        if k=="both":
            layers = "".join(f'<path fill="{colour}" d="{runs(rows["assembly"][name])}"/>'
                             for name,_,colour in labels[1:])
        else:
            layers = f'<path fill="{ink}" d="{runs(mask)}"/>'
        panels.append(f'''
<g text-anchor="middle">
  <text x="{x}" y="91" fill="{ink}" font-size="19">{label}</text>
  <circle cx="{x}" cy="{cy}" r="{radius}" fill="#243f52"/>
  <g transform="translate({x-n*scale/2} {cy-n*scale/2}) scale({scale})" shape-rendering="crispEdges">{layers}</g>
  <circle cx="{x}" cy="{cy}" r="{radius}" stroke="#7296a8" fill="none"/>
  <path d="M{x-5} {cy}h10 M{x} {cy-5}v10" stroke="#648395" stroke-width="1.5"/>
  <text x="{x}" y="375" fill="{ink}" font-size="24">{100*count/physical:.3f}%</text>
  {''.join(text)}
</g>''')
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1180" height="590" viewBox="0 0 1180 590" role="img" aria-labelledby="title description">
<title id="title">Which rays get through the nested arm?</title>
<desc id="description">The three main masks show the camera, fixed water point and flat mirror in the complete assembly. The last shows fixed-only directions in teal, mirror-only in coral, and shared directions in white.</desc>
<rect width="1180" height="590" fill="#0b1821"/>
<g fill="#f3efe3" font-family="Segoe UI, Arial, sans-serif" font-size="17">
 <text x="32" y="46" font-family="Georgia, serif" font-size="30">Which rays get through the nested arm?</text>
 <text x="1140" y="44" text-anchor="end" fill="#d2a566" font-size="15" letter-spacing="2">TIDE GATE   /   T2</text>
 <g fill="#afc7d5" font-size="15">
  <text x="32" y="192">MODEL 5</text>
  <text x="32" y="221">Full assembly</text>
  <text x="32" y="242">22.5° bearing</text>
  <text x="32" y="263">8.2° altitude</text>
  <text x="32" y="374">Open fraction</text>
 </g>
 {''.join(panels)}
 <path d="M32 396H1140 M32 501H1140" stroke="#385767"/>
 <text x="32" y="426">Original arm only</text>
 <text x="32" y="457">Nested arm only</text>
 <text x="32" y="488">Full assembly</text>
 <text x="32" y="532" fill="#c8dce6" font-size="16">Same {physical:,} directions per case · 0.65° sun · At right, teal reaches the fixed point only, coral the mirror only and white both.</text>
 <text x="32" y="565" fill="#a4bdc8" font-size="15">The mirror includes the path back to the eye. These are geometric counts, before wave slopes, Fresnel losses, mist or scattering.</text>
</g></svg>'''


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("folder",type=Path)
    parser.add_argument("--archive",action="store_true")
    args = parser.parse_args()
    data,rows = check(args.folder)
    diagram = (HERE if args.archive else args.folder)/"transfer.svg"
    diagram.write_text(draw(data,rows)+"\n",encoding="utf-8")
    print_record = dict(masks=data["masks"],figure=sha(diagram),script=sha(Path(__file__)))
    write(args.folder/"atlas.json",print_record)
    print("PASS geometric masks and three arm comparisons",print_record)


if __name__=="__main__":
    main()
