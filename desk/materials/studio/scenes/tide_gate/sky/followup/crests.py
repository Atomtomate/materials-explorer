"""Extend the comparison to two raised crests. Reuse the original frame and meter rigs."""
from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter

import bpy
from .. import spire
from .fixture import HERE, SURVEY, load, setup, sha
from . import render

VARIANTS = ("towers","spire")


def sources(variant):
    files = {**render.SOURCE,"crests.py":sha(Path(__file__))}
    if variant in ("layout","crown",*VARIANTS):
        files["cumulus.py"] = sha(HERE.parent/"cumulus.py")
    if variant in VARIANTS:
        files["spire.py"] = sha(HERE.parent/"spire.py")
    return files


def bank(scene,variant):
    if variant in VARIANTS:
        return spire.build(scene,treatment=variant)
    return render.bank(scene,variant)


def frame(host,folder,tag,pinned):
    panel,variant,mood,limit,seed = tag.split("-")
    if variant not in VARIANTS:
        return render.frame(host,folder,tag,pinned)
    contents,rect,spp = render.PANELS[panel]
    s,rec = setup(host,mood,contents=contents,width=1024,samples=spp,
                  seed=int(seed),limit=int(limit),pinned=pinned)
    before = host.signatures(s),len(bpy.data.lights)
    start = perf_counter()
    meta = bank(s,variant)
    elapsed = round(1000*(perf_counter()-start),2)
    assert before==(host.signatures(s),len(bpy.data.lights)) and not meta["emitters"]
    render.crop(s,rect)
    rec.update(panel=panel,crop=rect,field=meta,buildMs=elapsed,
               survey=SURVEY,studySource=sources(variant),biased=s.cycles.volume_biased)
    render.print_frame(host,s,folder,tag,rec,panel=="ripple")
    return rec["device"]


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest",type=Path)
    parser.add_argument("tags",nargs="+",help="panel-variant-mood-limit-seed")
    args = parser.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    host,_ = load()
    pinned = None
    for tag in args.tags:
        pinned = frame(host,args.dest.resolve(),tag,pinned)


if __name__=="__main__":
    main()
