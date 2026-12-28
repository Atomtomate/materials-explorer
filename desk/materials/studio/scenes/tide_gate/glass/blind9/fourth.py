"""Complete the 2 x 2 comparison on the same host, without editing its code."""
from importlib import import_module
import json

import numpy as np

from . import run


NAME = "paired"
LABEL = "quiet.build(cool=True,roughness=.080) + turn.polish"


def build(scene, state="field"):
    """Optional local call for the combined condition. One hollow mesh and one dew mesh."""
    from .. import quiet, turn
    info = quiet.build(scene, state, cool=True, roughness=.080)
    return turn.polish(scene, info) if state == "field" else info


def assemble(exp, host, hour, case):
    assert case == NAME
    base = run.read(run.LAB / "frames/octant" / (hour + ".json"))
    soft = run.read(run.LAB / "frames/cool" / (hour + ".json"))
    fitting = exp.fitting
    original = fitting.build
    count = []

    def choose(scene, tag, name):
        if tag != "glass":
            return original(scene, tag, name)
        assert name == "octant" and not count
        count.append(tag)
        quiet = import_module("model9glass.glass.quiet")
        turn = import_module("model9glass.glass.turn")
        info = quiet.build(scene, "field", cool=True, roughness=.080)
        return turn.polish(scene, info)

    try:
        fitting.build = choose
        scene, rec = exp.assemble(run.args_for(hour), hour, base["device"])
    finally:
        fitting.build = original
    assert count == ["glass"]
    rec = json.loads(json.dumps(rec))
    for k, item in rec.items():
        if k not in ("parts", "materials"):
            assert item == base[k], k
    assert rec["materials"] == base["materials"] + 1 == soft["materials"] + 1
    assert rec["parts"]["glass"] == dict(soft["parts"]["glass"], bevels=8, bevelRoughness=.12)
    assert all(value == base["parts"][k] for k, value in rec["parts"].items() if k != "glass")
    assert not any(rec["parts"]["sockets"]["checks"]["intersections"].values())
    assert all(v == (hour != "day") for v in rec["lights"].values())
    for obj in scene.objects:
        if obj.name.startswith("Glass · "):
            assert not any(n.type in ("EMISSION", "VOLUME_ABSORPTION", "VOLUME_SCATTER")
                           for m in obj.data.materials for n in m.node_tree.nodes)
    shell = scene.objects["Glass · Hollow crown"].data
    counts = {m.name: sum(p.material_index == i for p in shell.polygons)
              for i, m in enumerate(shell.materials)}
    assert counts["Glass · Octant return"] == 8 and counts["Glass · Satin return"] > 0
    assert counts["Glass · Window"] > 0
    rec["frozenFit"] = rec["fit"].copy()
    rec["fit"]["glass"] = LABEL
    record = dict(case=case, parameters=vars(run.args_for(hour)), geometry=run.content(scene),
                  display=[scene.view_settings.view_transform,scene.view_settings.look],
                  frozen=run.digest(host/(hour + ".json")),runner=run.digest(run.__file__))
    assert dict(record, case="octant") == base["record"]
    rec["record"] = dict(record, extension=run.digest(__file__), slots=counts)
    if hour == "day":
        check_registration(scene, record)
    return scene, rec


def check_registration(scene, record):
    """Repeat the geometry audit, including the return faces and final camera rays."""
    from . import sites
    from .registration import nominal, decode
    source = run.read(run.LAB / "sites.json")
    cam, expected, k, theta, inside, rays = nominal()
    masks, _, info = sites.trace_case(scene, "octant", cam, expected, theta, inside, rays)
    common = dict(decode(source["rows"]))
    for label, alias in [("near", "near"), ("far", "far"), ("stone", "stone"),
                         ("return", "allReturns"), ("eastReturn", "eastReturn")]:
        assert np.array_equal(masks[label], common[alias]), label
    reference = source["cases"]["octant"]
    assert all(info[tag] == reference[tag] for tag in ("counts", "facets", "patches", "visibleReturns"))
    assert record["geometry"] == source["geometry"]["octant"]
    output = dict(case=NAME, geometry=record["geometry"], registration=info,
                  commonSites=run.digest(run.LAB / "sites.json"), extension=run.digest(__file__))
    (run.LAB / "sites-fourth.json").write_text(
        json.dumps(output, indent=2, ensure_ascii=False, allow_nan=False) + "\n", encoding="utf-8")


def main():
    exp = run.load(run.LAB, run.HOST)
    previous = run.assemble
    try:
        run.assemble = assemble
        for hour in run.HOURS:
            run.render(exp, run.LAB, run.HOST, hour, NAME)
    finally:
        run.assemble = previous


if __name__ == "__main__":
    main()
