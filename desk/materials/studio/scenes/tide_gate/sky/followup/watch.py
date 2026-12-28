"""Late acceptance only. Retain the full model-5 world, stars, fittings and gate."""
from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter
import bpy
from .. import tight
from . import next_host, render
from .fixture import HERE, sha

CROP = (748,0,1004,152)


def frame(host,data,dest,tag,pinned,dry):
    panel,variant,mood,limit,seed = tag.split("-")
    assert panel=="watch" and variant in ("clear","spire","tight","ledge") and mood in ("night","dawn")
    s,r = next_host.assemble(host,data,mood,pinned)
    assert int(seed)==r["seed"] and int(limit)==r["volumeBounces"]
    before = host.signatures(s),len(bpy.data.lights)
    group = s.collection.children["sky • Rising cloud"]
    meta = r["parts"]["sky"]
    start = perf_counter()
    if variant=="clear":
        group.hide_render = True
        meta = dict(state="control",mood=mood,volumes=0,emitters=0)
    elif variant!="spire":
        meta = tight.refit(group,meta,treatment="spire" if variant=="tight" else "ledge")
    elapsed = round(1000*(perf_counter()-start),2)
    assert before==(host.signatures(s),len(bpy.data.lights))
    assert len(group.objects[0].data.materials)==1
    render.crop(s,CROP)
    sources = {**render.SOURCE,"watch.py":sha(Path(__file__)),
               "next_host.py":sha(Path(next_host.__file__)),"tight.py":sha(HERE.parent/"tight.py")}
    r.update(panel=panel,field=meta,buildMs=elapsed,crop=CROP,biased=s.cycles.volume_biased,
             studySource=sources,survey=next_host.CAPTURE["sun"],reference=next_host.CAPTURE[mood])
    if not dry:
        render.print_frame(host,s,dest,tag,r)
    else:
        print("PASS held fixture",tag,meta,flush=True)
    return r["device"]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest",type=Path)
    parser.add_argument("tags",nargs="+")
    parser.add_argument("--check",action="store_true")
    args = parser.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    host,data = next_host.load()
    pinned = None
    for tag in args.tags:
        pinned = frame(host,data,args.dest.resolve(),tag,pinned,args.check)


if __name__=="__main__":
    main()
