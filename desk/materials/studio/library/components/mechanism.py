"""Pure, host-independent gauge checks and kinematics. No Blender import."""
import json
from math import acos, atan2, cos, degrees, hypot, isclose, isfinite, pi, radians, tan, tau
from pathlib import Path


def _check(condition, path):
    if not condition:
        raise ValueError(f"Invalid gauge definition at {path}")


def _vector(v):
    return isinstance(v, list) and len(v) == 3 and all(
        type(n) in (float, int) and isfinite(n) for n in v)


def validate(spec):
    """Check all part, mount, slot and joint references before creating any objects."""
    _check(spec["id"] == "nocturne.gauge@1", "id")
    _check(spec["units"] == {"length": "mm", "angle": "deg"}, "units")
    lo, hi = spec["boundsMm"]["min"], spec["boundsMm"]["max"]
    _check(_vector(lo) and _vector(hi) and all(a < b for a, b in zip(lo, hi)), "boundsMm")
    ids = set()

    def index(table):
        result = {}
        for record in spec[table]:
            key = record["id"]
            _check(isinstance(key, str) and key and key not in ids, f"{table}.{key}")
            ids.add(key)
            result[key] = record
        return result

    slots, frames, parts, joints = map(index, ("slots", "attachments", "parts", "joints"))
    _check({"mount.back", "pointer.pivot", "cover.seat"} <= frames.keys(), "attachments")
    _check({"housing", "face", "pointer", "cover", "movement"} <= slots.keys(), "slots")
    _check(all(s["type"] in {"metal", "enamel", "glass", "matte", "gemstone"}
               for s in slots.values()), "slots.type")
    _check(slots["cover"]["type"] == "glass", "slots.cover.type")
    for key, frame in frames.items():
        p = frame["originMm"]
        _check(_vector(p) and _vector(frame["rotationDeg"]) and
               all(a <= b <= c for a, b, c in zip(lo, p, hi)), f"attachments.{key}")
    _check(frames["mount.back"]["originMm"] == [0, 0, 0], "mount.back")
    used = set()
    for key, part in parts.items():
        _check(1 <= part["fromLevel"] <= part.get("untilLevel", 5) <= 5, f"parts.{key}.fromLevel")
        _check(part["slots"] and set(part["slots"]) <= slots.keys() and
               len(set(part["slots"])) == len(part["slots"]), f"parts.{key}.slots")
        _check(part.get("attachment", "mount.back") in frames, f"parts.{key}.attachment")
        used.update(part["slots"])
    _check(used == slots.keys(), "slots.unused")
    for key, joint in joints.items():
        part = parts.get(joint["part"])
        _check(part and joint["type"] == "revolute" and part.get("attachment") == joint["attachment"] and
               joint["axis"] == [0, 0, 1], f"joints.{key}")
    ptr = joints["reading"]
    _check(ptr["limitsDeg"] == [-135, 135] and ptr["attachment"] == "pointer.pivot", "joints.reading")
    train = spec["gearPair"]
    _check(0 <= train["backlashMm"] < .1 * train["moduleMm"] and train["pressureAngleDeg"] == 20,
           "gearPair.profile")
    driver, driven = [joints.get(train[k]) for k in ("driver", "driven")]
    _check(driver and driven and driver != driven, "gearPair")
    for j in (driver, driven):
        _check(type(j["teeth"]) is int and j["teeth"] >= 18 and isfinite(j["phaseDeg"]), j["id"])
    x1, y1, z1 = frames[driver["attachment"]]["originMm"]
    x2, y2, z2 = frames[driven["attachment"]]["originMm"]
    pitch_distance = train["moduleMm"] * (driver["teeth"] + driven["teeth"]) / 2
    _check(isclose(hypot(x2 - x1, y2 - y1), pitch_distance) and z1 == z2, "gearPair.centres")
    direction = degrees(atan2(y2 - y1, x2 - x1))
    # A tooth centre on the line of centres must meet a space on the mating wheel.
    phase = ((direction - driver["phaseDeg"]) * driver["teeth"] +
             (direction + 180 - driven["phaseDeg"]) * driven["teeth"]) / 360
    _check(isclose(phase % 1, .5, abs_tol=1e-8), "gearPair.phase")
    return spec


SPEC = validate(json.loads(Path(__file__).with_name("gauge.json").read_text(encoding="utf-8")))
FRAMES = {s["id"]: s["originMm"] for s in SPEC["attachments"]}
JOINTS = {j["id"]: j for j in SPEC["joints"]}


def active_parts(level, ornament):
    return {p["id"]: p for p in SPEC["parts"]
            if p["fromLevel"] <= level <= p.get("untilLevel", 5)
            and p.get("ornament", ornament) == ornament}


def pose(reading):
    """Return local right-handed rotations about +Z, in degrees."""
    if type(reading) is not int or not 0 <= reading <= 100:
        raise ValueError("gauge.reading must be an integer in [0, 100]")
    low, high = JOINTS["reading"]["limitsDeg"]
    angle = low + reading * (high - low) / 100
    a, b = [JOINTS[SPEC["gearPair"][k]] for k in ("driver", "driven")]
    return {"reading": -angle,
            a["id"]: a["phaseDeg"] - angle,
            b["id"]: b["phaseDeg"] + angle * a["teeth"] / b["teeth"]}


def tooth_path(teeth):
    """One full rim as (radians, mm), with a tooth centred on local +X.

    Standard 20-degree involutes from the base circle up. Split circumferential
    backlash evenly between wheels and both flanks of each tooth.
    """
    pair = SPEC["gearPair"]
    module = pair["moduleMm"]
    alpha = radians(pair["pressureAngleDeg"])
    pitch = module * teeth / 2
    base = pitch * cos(alpha)
    root = pitch - 1.25 * module
    tip = pitch + module
    half = pi / (2 * teeth) + tan(alpha) - alpha - pair["backlashMm"] / (4 * pitch)
    flank = []
    for i in range(9):
        radius = max(base, root) + (tip - max(base, root)) * i / 8
        phi = acos(min(1, base / radius))
        flank.append((half - (tan(phi) - phi), radius))
    if root < base:
        flank.insert(0, (half + .004, root))
    tooth = [(-a, r) for a, r in flank] + [(0, tip)] + flank[::-1] + [(pi / teeth, root)]
    return [(tau * i / teeth + a, r) for i in range(teeth) for a, r in tooth]
