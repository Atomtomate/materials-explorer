"""Pin the supplied model-12 Python snapshot in a private T4 directory."""
import json
from hashlib import sha256
from pathlib import Path
import shutil

LAB = Path("D:/Constellate-render-cache/TideGate/glass/lock12")
HOST = LAB.parents[1] / "joint/model-12"
CODE = LAB / "code"
TOPIC = Path(__file__).parent.parent


def read(path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def dump(path, obj):
    path.write_text(json.dumps(obj, indent=2, allow_nan=False, ensure_ascii=False) + "\n", encoding="utf-8")


def digest(path):
    return sha256(Path(path).read_bytes()).hexdigest()


def manifest(root):
    return {f.relative_to(root).as_posix(): digest(f) for f in sorted(root.rglob("*.py"))}


def check():
    stamps = read(LAB / "snapshot.json")
    assert stamps["source"] == manifest(HOST / "code") == manifest(CODE)
    assert stamps["reference"] == digest(HOST / "day-test.json")
    assert len(stamps["source"]) == 244
    for name, value in read(HOST / "day-test.json")["source"].items():
        assert stamps["source"]["scenes/tide_gate/" + name] == value
    for f in (CODE / "scenes/tide_gate/glass").glob("*.py"):
        assert digest(TOPIC / f.name) == digest(f)
    return stamps


def create():
    LAB.mkdir(parents=True, exist_ok=True)
    if not CODE.exists():
        assert not (LAB / "snapshot.json").exists()
        stamps = dict(source=manifest(HOST / "code"), reference=digest(HOST / "day-test.json"))
        shutil.copytree(HOST / "code", CODE)
        dump(LAB / "snapshot.json", stamps)
    print("Verified", len(check()["source"]), "files in the private source copy.")


if __name__ == "__main__":
    create()
