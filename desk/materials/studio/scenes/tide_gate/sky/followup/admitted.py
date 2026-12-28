"""Replay all 197 golden-spiral rays per fleck. Save only rays passing real solids."""
from argparse import ArgumentParser
from importlib import import_module
from pathlib import Path
import bpy
import numpy as np
from mathutils import Vector
from .fixture import load, setup, sha, write, SURVEY


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("dest", type=Path)
    dest = parser.parse_args().dest
    dest.mkdir(exist_ok=True, parents=True)
    file = dest/"paths.npz"
    if file.exists():
        raise FileExistsError(file)
    host, reference = load()
    solar = import_module("_t2_frozen.bench.solar")
    dust = import_module("_t2_frozen.dust.module")
    s, rec = setup(host, "dawn", contents="survey", width=1440, samples=1, seed=1827, limit=5)
    assert rec["source"] == reference["source"]
    scene = list(solar.visible_shells(s, bpy.context.evaluated_depsgraph_get()))
    inside = [q for q in scene if q[0].startswith(dust.PREFIX)]
    outside = [q for q in scene if not q[0].startswith(dust.PREFIX)]
    expected = reference["dawn"]
    sun = rec["natural"]
    dirs = list(solar.disc(solar.axis(sun["azimuth"],sun["elevation"]),sun["angle"],197))
    origins = [Vector(dust.world(p)) for p,_,_ in dust.layout()]
    cells = []
    for i, origin in enumerate(origins):
        for j, direction in enumerate(dirs):
            if solar.trace(inside,origin,direction,4.)[0]:
                continue
            if not solar.trace(outside,origin,direction)[0]:
                cells.append((i,j))
    counts = np.bincount([i for i,j in cells], minlength=len(origins))
    assert counts.tolist() == [q["rim"] for q in reference["clumps"]]
    result = solar.envelopes([(tuple(origins[i]),tuple(dirs[j])) for i,j in cells])
    assert result["count"] == expected["envelope"]["count"]
    assert result["possible"] == expected["envelope"]["possible"]
    np.savez_compressed(file, cells=np.array(cells,dtype=int), origins=np.array(origins), directions=np.array(dirs))
    write(dest/"paths.json",dict(sourceSurvey=SURVEY,record=rec,counts=counts.tolist(),
                                  envelope=result,checksum=sha(file)))
    print("PASS", result, flush=True)


if __name__ == "__main__":
    main()
