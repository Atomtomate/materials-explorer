"""Assemble the resolved station scene. Read one Cycles job per stdin line."""
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import bpy

import studio
from library.components import gauge
from library.environments import rig
from library.scenes.worker import expose, matrix
from library.station import lamp, panel, stock


def check_graph(values, instances):
    if values["scene.host"] != panel.HOST["id"] or len(instances) != 3:
        raise ValueError("The station needs one panel, one instrument and one lamp")
    for item, name, spec, socket_id in zip(instances, ("host", "gauge", "lamp"),
                                            (panel.HOST, gauge.SPEC, lamp.SPEC), (None, "instrument", "signal")):
        socket = panel.SOCKETS.get(socket_id)
        component = spec["id"] if socket else spec["component"]
        transform = {"translationMm": socket["originMm"] if socket else [0, 0, 0],
                     "rotationDeg": socket["rotationDeg"] if socket else [0, 0, 0], "scale": 1}
        if (item["id"] != name or item["component"] != component or item["socket"] != socket_id
                or item["parent"] != ("host" if socket else None)
                or item["frame"] != (socket["frame"] if socket else None)
                or item["transform"] != transform):
            raise ValueError(f"Incompatible {name} attachment")
        if set(item["bindings"]) != {s["id"] for s in spec["slots"]}:
            raise ValueError(f"Incorrect bindings for {name}")


def assemble(values, instances, report=lambda *_: None):
    check_graph(values, instances)
    studio.start("new")
    mats = stock.build(values)
    for item in instances:
        for slot, binding in item["bindings"].items():
            material = mats[slot]
            if ((material["nocturne_material"], material["nocturne_version"])
                    != (binding["id"], binding["version"])):
                raise ValueError(f"Unexpected surface binding on {slot}")
    report(12, "Building the station panel")
    host = panel.build(mats)
    host.matrix_basis = matrix(instances[0]["transform"])
    children = []
    for item, builder, progress in zip(instances[1:], (gauge.build, lamp.build), (18, 24)):
        report(progress, "Mounting the " + item["id"])
        child = builder(values, mats)
        child["instanceId"] = item["id"]
        child["socket"] = item["socket"]
        child.parent = host
        child.matrix_basis = matrix(item["transform"])
        children.append(child)
    bpy.context.view_layer.update()
    stock.illuminate(values, children[1].matrix_world.translation)
    return host, *children


def render(job):
    def report(progress, stage):
        print("NOCTURNE " + json.dumps({"id": job["id"], "progress": progress, "stage": stage}), flush=True)

    values = job["values"]
    report(5, "Mixing the finishes")
    assemble(values, job["instances"], report)
    report(30, "Setting lights")
    full = panel.HOST["full"]
    rig.build(values, full["centerMm"], full["spanMm"])
    report(35, "Rendering with Cycles")
    expose(bpy.context.scene, job)
    report(100, "Rendered")


if __name__ == "__main__":
    actual = ".".join(map(str, bpy.app.version))
    if len(sys.argv) != 2 or sys.argv[1] != actual:
        sys.exit(f"BLENDER_VERSION: Loaded bpy {actual}. Check the recorded renderer version.")
    for line in sys.stdin.buffer:
        if line.strip():
            render(json.loads(line))
