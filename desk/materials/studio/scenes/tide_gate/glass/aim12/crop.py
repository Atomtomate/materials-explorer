"""One 96 by 80 dawn verification on the installed globe. No orientation variant."""
import json
import sys
from pathlib import Path
from . import pack
from .prepare import LAB, digest, read

BORDER = (376, 176, 472, 256)


def main():
    exp, paired = pack.load()
    prior = sys.argv
    original = exp.assemble
    registered = read(LAB / "dawn.json")
    path_check = read(LAB / "paths.json")
    assert path_check["provenance"]["receipts"]["dawn"] == digest(LAB / "dawn.json")
    dest = LAB / "edge"
    calls = []

    def guarded(args, mood, pinned=None):
        assert mood == "dawn" and not calls and not args.replace
        calls.append(mood)
        exp.assemble = original
        try:
            scene, r = pack.assemble(exp, paired, args, mood, registered["device"])
        finally:
            exp.assemble = guarded
        rec = json.loads(json.dumps(r))
        for key in ("fit", "camera", "view", "device", "version", "seed", "samples", "volumeBounces",
                    "clampIndirect", "flags", "lightgroups", "lights", "fittings", "natural", "source",
                    "craft", "objects", "faces", "vertices", "parts", "materials", "requestedCalls"):
            assert rec[key] == registered[key], key
        assert rec["clip"] == list(BORDER) and rec["size"] == [96,80] and rec["fullSize"] == [1280,720]
        assert rec["settings"]["linear_print"] and rec["samples"] == 80
        rec.update(registered=digest(LAB / "dawn.json"), test=digest(__file__))
        return scene, rec

    try:
        exp.assemble = guarded
        sys.argv = ["model-12", str(dest), "dawn", *pack.FLAGS, "--crop", *map(str, BORDER)]
        exp.main()
    finally:
        exp.assemble = original
        sys.argv = prior
    assert calls == ["dawn"]
    rec = read(dest / "dawn.json")
    assert len(rec["files"]) == 3 and all(digest(dest/k) == v for k,v in rec["files"].items())
    print("Confirmed the one 21 degree crop", rec["size"], rec["samples"], flush=True)


if __name__ == "__main__":
    main()
