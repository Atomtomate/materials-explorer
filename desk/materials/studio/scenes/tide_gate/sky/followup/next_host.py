"""Private, separately pinned model-5 seam and geometry fixture."""
from argparse import Namespace
from importlib import import_module
import json
import os
from pathlib import Path
import sys
from types import ModuleType
from .fixture import HERE, read, sha

ROOT = Path(os.environ.get("T2_MODEL5","D:/Constellate-render-cache/TideGate/joint/model-5"))
HOST = ROOT/"code/scenes/tide_gate"
CAPTURE = {
    "sun":"6c7b83a728538fe5ebb953ab28bde3127d6377d8f614e9138abd26a4a8c6e9a2",
    "dawn":"6b7f42652492541baf2af719054b0052f113259ec308f0337eb498ea8a991dec",
    "night":"90346bac420fbeaa7305c63a14710f2957b2a2704ff313620cc492f53d4a0926",
}
SIGHT = "d59700d2fe7c7ad118737c487ca506a5842b48451692bf79d1da005048f058b5"


def load(geometry=False):
    data = {}
    for key,signature in CAPTURE.items():
        path = ROOT/(key+".json")
        assert sha(path)==signature,key
        data[key] = read(path)
        for file,digest in data[key]["source"].items():
            assert sha(HOST/file)==digest,file
    assert sha(HOST/"bench/sight.py")==SIGHT
    for name in ("module.py","cumulus.py","spire.py"):
        assert sha(HERE.parent/name)==data["sun"]["source"]["sky/"+name]
    root = ModuleType("_t2_five")
    root.__path__ = [str(HOST)]
    sys.modules[root.__name__] = root
    host = import_module("_t2_five.expose")
    if geometry:
        import_module("_t2_five.bench.paths")
        import_module("_t2_five.bench.solar")
    else:
        import_module("_t2_five.bench.photons")
    return host,data


def assemble(host,data,mood,pinned=None,geometry=False):
    frame = data[mood]
    args = Namespace(view="inlet",width=1600 if geometry else frame["size"][0],
                     seed=frame["seed"],samples=1 if geometry else frame["samples"],
                     bounces=4 if geometry else frame["volumeBounces"],lamps=["all"],groups=True,
                     without=[],control=[],fit=data["sun"]["fit"],fittings=frame["fittings"],
                     craft=data["sun"]["craft"],ev=frame["exposure"])
    # Host resets, then cycles_device.configure joins the Studio policy.
    scene,record = host.assemble(args,mood,pinned)
    target = data["sun"] if geometry else frame
    assert record["source"]==target["source"],set(record["source"])^set(target["source"])
    assert json.loads(json.dumps(record["natural"]))==target["natural"],record["natural"]
    assert record["fit"]==frame["fit"] and record["parts"]["sky"]==frame["parts"]["sky"]
    if not geometry:
        for key in ("objects","materials","faces","vertices","version","device"):
            assert record[key]==frame[key],key
    return scene,record
