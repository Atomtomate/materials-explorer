"""Private, read-only import of the hatch-3 scene. No import of the evolving host."""
from argparse import Namespace
import hashlib
from importlib import import_module
import json
import os
from pathlib import Path
import sys
from types import ModuleType

ROOT = Path(os.environ.get("T2_HATCH", "D:/Constellate-render-cache/TideGate/joint/hatch-3"))
HOST = ROOT/"code/scenes/tide_gate"
HERE = Path(__file__).resolve().parent
SURVEY = "91b87fd463d956eeea1a0d82162417179e11dfdda375803793dc5efebc7665e0"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2, allow_nan=False)+"\n", encoding="utf-8")


def load():
    assert sha(ROOT/"survey.json") == SURVEY
    reference = read(ROOT/"survey.json")
    for path, digest in reference["source"].items():
        assert sha(HOST/path) == digest, path
    # The candidate reuses just the original local unit box and its linking code.
    assert sha(HERE.parent/"module.py") == reference["source"]["sky/module.py"]
    root = ModuleType("_t2_frozen")
    root.__path__ = [str(HOST)]
    sys.modules[root.__name__] = root
    return import_module("_t2_frozen.expose"), reference


def setup(host, mood, *, contents, width, samples, seed, limit, pinned=None):
    if contents == "survey":
        omit = []
    elif contents == "inlet":
        omit = ["sky"]
    elif contents == "sky":
        omit = list(host.TOPICS + host.FABRIC)
    else:
        raise ValueError(contents)
    args = Namespace(view="hatch" if contents=="survey" else "inlet", width=width,
                     samples=samples, seed=seed, bounces=limit, lamps=["all"],
                     groups=False, without=omit, control=[], ev=0.)
    # Frozen assemble resets, configures through cycles_device and sets host lights.
    s, record = host.assemble(args, mood, pinned)
    assert record["natural"]["azimuth"] == {"dawn":22.5, "day":38, "night":119}[mood]
    if mood == "day":
        assert not any(record["lights"].values())
    return s, record
