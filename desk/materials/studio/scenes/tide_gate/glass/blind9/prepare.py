"""Create one read-only-in-use copy of the exact host inputs in a new lab."""
from argparse import ArgumentParser
import json
from pathlib import Path
from shutil import copytree

from .validate import MODEL, LAB, read, digest, snapshot


def freeze(folder):
    assert folder.resolve() != (MODEL / "code").resolve()
    src = MODEL / "code"
    dest = folder / "code"
    index = folder / "snapshot.json"
    assert not dest.exists() and not index.exists(), "Use a fresh lab."
    original = {f.relative_to(src).as_posix(): digest(f) for f in src.rglob("*.py")}
    assert len(original) == 164
    for hour in ("day", "dawn", "night"):
        rec = read(MODEL / (hour + ".json"))
        assert all(original["scenes/tide_gate/" + k] == v for k, v in rec["source"].items())
    folder.mkdir(parents=True, exist_ok=True)
    copytree(src, dest, ignore=lambda directory, files:
             [f for f in files if f == "__pycache__" or
              (Path(directory, f).is_file() and not f.endswith(".py"))])
    assert original == {f.relative_to(dest).as_posix(): digest(f) for f in dest.rglob("*.py")}
    with index.open("x", encoding="utf-8") as file:
        json.dump(original, file, indent=2, sort_keys=True)


if __name__ == "__main__":
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("--create", action="store_true")
    if parser.parse_args().create:
        freeze(LAB)
    print("Validated the source and private copy", snapshot())
