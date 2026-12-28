"""One targeted inlet crop per FIFO turn. Never render a full frame."""
from argparse import ArgumentParser
from pathlib import Path
from time import perf_counter
import bpy
from .. import fold
from ..followup import render
from . import field
from .fixture import CAPTURE, CROP, SEEDS, assemble, hashes, load, read, sha

TAGS = tuple(f"{bank}-{mood}-{seed}" for mood in ("dawn", "day", "night")
             for seed in (SEEDS if mood == "day" else SEEDS[:1])
             for bank in (("fold", "ledge") if seed == SEEDS[1] else ("ledge", "fold")))


def run(root, tags):
    folder = root/"frames"
    folder.mkdir(exist_ok=True, parents=True)
    file = root/"field/probe.json"
    frozen = read(file)
    assert frozen["source"] == hashes(*frozen["source"])
    assert frozen["captures"] == CAPTURE and tuple(frozen["crop"]) == CROP
    for name, digest in frozen["arrays"].items():
        assert sha(file.parent/name) == digest
    for tag in tags:
        if any(folder.glob(tag+".*")):
            raise FileExistsError(tag)
    host, data = load()
    source = hashes("fold.py", "fold_study/capture.py", "fold_study/fixture.py", "fold_study/field.py",
                    "followup/fixture.py", "followup/render.py")
    for tag in tags:
        bank, mood, seed = tag.split("-")
        scene, rec = assemble(host, data, mood, int(seed))
        assert rec["device"] == frozen["configured"]
        group = scene.collection.children["sky • Rising cloud"]
        assert field.signature(group) == frozen["graphs"]["ledge"][0]
        common = host.signatures(scene)
        original = rec["parts"]["sky"]
        t0 = perf_counter()
        status = fold.refit(group, original) if bank == "fold" else original
        bpy.context.view_layer.update()
        elapsed = perf_counter()-t0
        assert common == host.signatures(scene)
        digest = field.signature(group)
        assert digest == frozen["graphs"][bank][0] and status["treatment"] == bank
        assert len(scene.objects) == rec["objects"] and len(bpy.data.materials) == rec["materials"]
        render.crop(scene, CROP)
        rec.update(reference=CAPTURE[mood], probe=sha(file), studySource=source, crop=CROP,
                   field=status, density=digest, switchMs=round(1000*elapsed, 3),
                   maxBounces=scene.cycles.max_bounces, biased=scene.cycles.volume_biased,
                   denoiser="OIDN compositor with albedo and normal", look=scene.view_settings.look)
        render.print_frame(host, scene, folder, tag, rec)


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("root", type=Path)
    p.add_argument("tags", nargs="+", choices=TAGS)
    args = p.parse_args()
    run(args.root, args.tags)
