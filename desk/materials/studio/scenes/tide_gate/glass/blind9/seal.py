"""Repackage native Blender RGB16 PNGs without altering any pixel or colour field.

No correspondence is printed. The map is created once and opened only for writing.
"""
from argparse import ArgumentParser
from datetime import datetime, timezone
from hashlib import sha256
import io
import json
import os
from pathlib import Path
import secrets
import struct
import time
import zlib

from PIL import Image

ROOT = Path("D:/Constellate-render-cache/TideGate/glass")
LAB = ROOT / "lock9"
PRIVATE = LAB / "frames"
PUBLIC = ROOT / "blind"
HOURS = ("day", "night", "dawn")
RECIPES = {
    "clear": "Clear AR, option.build(scene, 'field')",
    "cool": "Fine cool rear, quiet.build(scene, 'field', cool=True, roughness=.080)",
    "octant": "Single return in each octant, turn.build(scene, 'field')",
    "paired": "Fine cool .080 with single return, cool_return.build(scene, 'field')",
}
CODES = ("A", "B", "C", "D")
SIZE = (448, 432)
HEADER = b"\x89PNG\r\n\x1a\n"
COLOUR = (b"sRGB", b"gAMA", b"cHRM")
ALLOWED = (b"IHDR", *COLOUR, b"IDAT", b"IEND")


def parse_png(blob, size=SIZE):
    """Check CRCs, lossless compressed data, original bit depth and row framing."""
    assert blob.startswith(HEADER)
    pos = len(HEADER)
    chunks = []
    while pos < len(blob):
        n, kind = struct.unpack_from(">I4s", blob, pos)
        data = blob[pos + 8:pos + 8 + n]
        assert zlib.crc32(kind + data) == struct.unpack_from(">I", blob, pos + 8 + n)[0]
        chunks.append((kind, data))
        pos += 12 + n
    assert pos == len(blob) and chunks[-1] == (b"IEND", b"")
    assert chunks[0] == (b"IHDR", struct.pack(">IIBBBBB", *size, 16, 2, 0, 0, 0))
    keep = [pair for pair in chunks if pair[0] in (b"IHDR", *COLOUR)]
    assert tuple(k for k, _ in keep) == (b"IHDR", *COLOUR)
    assert all(k in ALLOWED or k in (b"tEXt", b"oFFs", b"pHYs", b"tIME", b"eXIf")
               for k, _ in chunks)
    stream = zlib.decompressobj()
    rows = stream.decompress(b"".join(v for k, v in chunks if k == b"IDAT"))
    assert stream.eof and not stream.unused_data and not stream.unconsumed_tail
    assert len(rows) == size[1] * (1 + 6 * size[0])
    assert max(rows[::1 + 6 * size[0]]) < 5
    return keep, rows, tuple(k for k, _ in chunks)


def emit(chunks):
    return HEADER + b"".join(
        struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
        for kind, data in chunks
    )


def neutral(raw, size=SIZE):
    """Retain the exact source's filtered bytes. Deflate level zero hides file-size clues."""
    keep, rows, _ = parse_png(raw, size)
    blob = emit(keep + [(b"IDAT", zlib.compress(rows, 0)), (b"IEND", b"")])
    assert parse_png(blob, size) == (keep, rows, ALLOWED)
    with Image.open(io.BytesIO(blob)) as img:
        assert img.size == size and img.mode == "RGB"
        img.verify()
    return blob


def source(hour, treatment):
    frame = PRIVATE / treatment / f"{hour}.png"
    rec = frame.with_suffix(".json")
    record = json.loads(rec.read_text(encoding="utf-8"))
    assert record["record"]["case"] == treatment and record["mood"] == hour
    raw = frame.read_bytes()
    assert record["files"][frame.name] == sha256(raw).hexdigest()
    return neutral(raw), sha256(rec.read_bytes()).hexdigest()


def validate(folder=PUBLIC):
    """Check public files without opening or decoding the answer key."""
    assert {p.name for p in folder.iterdir()} == {*HOURS, "key.json"}
    assert (folder / "key.json").stat().st_size > 100
    profiles, sizes, digests, clocks = set(), set(), set(), set()
    for hour in HOURS:
        sub = folder / hour
        assert {p.name for p in sub.iterdir()} == {c + ".png" for c in CODES}
        for c in CODES:
            path = sub / (c + ".png")
            raw = path.read_bytes()
            keep, rows, kinds = parse_png(raw)
            assert kinds == ALLOWED
            sizes.add(len(raw))
            profiles.add(tuple(keep))
            clocks.add(path.stat().st_mtime_ns)
            digests.add(sha256(rows).digest())
    assert len(profiles) == len(sizes) == len(clocks) == 1
    assert len(digests) == len(HOURS) * len(CODES)
    print("Validated", len(digests), "distinct RGB16 images at", SIZE,
          "with identical colour metadata, length and modification time.")


def seal():
    if not __debug__:
        raise RuntimeError("Run with validation enabled.")
    assert not PUBLIC.exists(), "Blind set already present. Do not replace it."
    evidence = LAB / "metrics.json"
    checks = json.loads(evidence.read_text(encoding="utf-8"))
    assert checks["validation"]["accepted"] is True
    assert set(checks["hours"]) == set(HOURS)
    assert all(set(checks["hours"][hour]) == set(RECIPES) for hour in HOURS)
    source_data = {(hour, name): source(hour, name) for hour in HOURS for name in RECIPES}
    for (hour, name), (_, stamp) in source_data.items():
        assert stamp == checks["hours"][hour][name]["receipt"]
    assert len({len(v[0]) for v in source_data.values()}) == 1
    key = dict(protocol="Model 9 inlet. Read only after recording each hour separately.",
               generated=datetime.now(timezone.utc).isoformat(),
               recipes=RECIPES, hours={}, evidenceSha256=sha256(evidence.read_bytes()).hexdigest())
    # No key or RNG state is placed in the render receipts, metrics, or assessment.
    folder = LAB / ("delivery-" + secrets.token_hex(8))
    assert folder.parent.resolve() == LAB.resolve() and PUBLIC.parent.resolve() == ROOT.resolve()
    assert LAB.resolve().parent == ROOT.resolve() and not folder.exists()
    folder.mkdir()
    clock = time.time_ns() // 10**9 * 10**9
    for hour in HOURS:
        target = folder / hour
        target.mkdir()
        order = list(RECIPES)
        secrets.SystemRandom().shuffle(order)
        labels = {}
        for label, name in zip(CODES, order, strict=True):
            raw, stamp = source_data[hour, name]
            path = target / (label + ".png")
            with path.open("xb") as file:
                if file.write(raw) != len(raw):
                    raise IOError("Incomplete PNG")
            assert path.read_bytes() == raw
            os.utime(path, ns=(clock, clock))
            labels[label] = dict(treatment=name, pngSha256=sha256(raw).hexdigest(),
                                 receiptSha256=stamp)
        assert sorted(v["treatment"] for v in labels.values()) == sorted(RECIPES)
        key["hours"][hour] = labels
    encoded = (json.dumps(key, ensure_ascii=False, indent=2) + "\n").encode("utf-8")
    assert json.loads(encoded) == key
    with (folder / "key.json").open("xb") as f:
        if f.write(encoded) != len(encoded):
            raise IOError("Incomplete answer key")
        f.flush()
        os.fsync(f.fileno())
    validate(folder)
    assert not PUBLIC.exists() and folder.resolve().parent == LAB.resolve()
    folder.rename(PUBLIC)
    print("Sealed", PUBLIC, "with independent permutations by hour.")


if __name__ == "__main__":
    p = ArgumentParser(description=__doc__)
    p.add_argument("--seal", action="store_true", help="Write once after measurement checks.")
    if p.parse_args().seal:
        seal()
    else:
        validate()
