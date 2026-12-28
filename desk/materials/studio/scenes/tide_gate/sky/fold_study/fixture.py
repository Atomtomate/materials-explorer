"""Read the locked model-8 harbour, including its world, fittings and shelf."""
from argparse import Namespace
from importlib import import_module
import json
import os
from pathlib import Path
import sys
from types import ModuleType
from ..followup.fixture import sha, read, write

HERE = Path(__file__).resolve().parent
SKY = HERE.parent
ROOT = Path(os.environ.get("T2_MODEL8", "D:/Constellate-render-cache/TideGate/joint/model-8"))
HOST = ROOT/"code/scenes/tide_gate"
CAPTURE = {
    "day":   "23bb9e3077bc13d7af32c01153b6cd05e3322561db012f73244cb40af95a085a",
    "dawn":  "fda58a11782edfd39640367a4c1f801e864b62b73e74cbb760c8be71e9571841",
    "night": "63183abcec5179a8bb4db566e01dca3a05ff9696957b320ecc7c94075863b668",
}
CROP = (762, 9, 1002, 144)
SEEDS = (1827, 7319)
ORIGINAL = ("module.py", "cumulus.py", "spire.py", "tight.py")


def hashes(*files):
    return {f:sha(SKY/f) for f in files}


def load():
    data = {}
    for mood, digest in CAPTURE.items():
        path = ROOT/(mood+".json")
        assert sha(path) == digest, mood
        frame = data[mood] = read(path)
        assert frame["mood"] == mood and frame["view"] == "inlet"
        assert frame["source"] == data["day"]["source"] and len(frame["source"]) == 63
        assert frame["fit"]["sky"] == "ledge"
    for file, digest in data["day"]["source"].items():
        assert sha(HOST/file) == digest, file
    for name in ORIGINAL:
        assert sha(SKY/name) == data["day"]["source"]["sky/"+name], name
    root = ModuleType("_t2_eight")
    root.__path__ = [str(HOST)]
    sys.modules[root.__name__] = root
    host = import_module("_t2_eight.expose")
    import_module("_t2_eight.bench.photons")
    return host, data


def assemble(host, data, mood, seed):
    ref = data[mood]
    focus = ref["parts"]["focusing"]
    args = Namespace(view="inlet", width=ref["size"][0], seed=seed, samples=ref["samples"],
                     bounces=ref["volumeBounces"], lamps=["all"], groups=True, without=[], control=[],
                     fit=list(ref["fit"].values()), fittings=ref["fittings"], craft=ref["craft"],
                     ev=ref["exposure"], focus=focus["mode"], spectrum=focus["spectrum"],
                     sub=focus["measure"]["sub"], flux_seed=focus["measure"]["seed"])
    # The frozen runner resets and immediately calls cycles_device.configure.
    scene, rec = host.assemble(args, mood, ref["device"])
    actual = json.loads(json.dumps(rec))
    for k, v in actual.items():
        if k not in ("seed", "parts"):
            assert v == ref[k], k
    for k in ("sky", "port", "water", "focusing"):
        assert actual["parts"][k] == ref["parts"][k], k
    assert actual["seed"] == seed and seed in SEEDS
    if mood == "day":
        assert not any(rec["lights"].values())
    return scene, rec
