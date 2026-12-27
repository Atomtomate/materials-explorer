"""Build the same observatory while swapping only the requested builders.

The mapping is deliberately closed. A saved record cannot choose a module,
alter the room's light rig or supply executable code to the worker.
"""
from contextlib import contextmanager, ExitStack
from importlib import import_module
import json
from pathlib import Path
import sys
from unittest.mock import patch


TARGETS = {
    "star-glass": ("instrument", "mount"),
    "reading-lamp": ("reading", "lamp"),
    "atlas": ("reading", "atlas"),
}


@contextmanager
def replacements(only, trial, load=import_module):
    """Call each selected module's default exactly once during trial.prepare."""
    if only != [name for name in TARGETS if name in only]:
        raise ValueError("Invalid or repeated study names")
    settings, invoked = {}, []
    with ExitStack() as stack:
        def replacement(name, module):
            def build(materials):
                if name in invoked:
                    raise RuntimeError(f"Second call to {name}")
                invoked.append(name)
                return module.build(materials)
            return build

        for name in only:
            owner, function = TARGETS[name]
            module = load("scenes.studies." + name.replace("-", "_") + ".study")
            # Copy the defaults now, before any builder can mutate its input.
            config = module.DEFAULTS
            if (not isinstance(config, dict) or not config or
                    any(not isinstance(key, str) or isinstance(value, (list, tuple, dict))
                        for key, value in config.items())):
                raise ValueError(f"{name} must supply flat DEFAULTS")
            settings[name] = json.loads(json.dumps(config, allow_nan=False))
            stack.enter_context(patch.object(getattr(trial, owner), function, replacement(name, module)))
        yield settings
        if invoked != only:
            raise RuntimeError(f"Expected {only} but called {invoked}")


def run(job):
    import bpy
    import numpy
    from scenes.trial import build

    if bpy.app.version[:2] != (5, 2):
        raise RuntimeError("The Star Glass requires Blender 5.2")
    libraries = {"numpy": numpy.__version__}
    if "atlas" in job["only"]:
        import PIL
        libraries["Pillow"] = PIL.__version__
    # Keep bpy and all substitutions in this single disposable process.
    with replacements(job["only"], build) as defaults:
        scene, materials = build.prepare(job)
    scene.render.threads = job["threads"]
    if not job["check"]:
        build.lighting.build(materials, job)
    bpy.context.view_layer.update()
    fixed = build.evidence.measure(scene)
    result = {
        "renderer": bpy.app.version_string,
        "buildHash": bpy.app.build_hash.decode("ascii"),
        "libraries": libraries,
        "defaults": defaults,
        "fixed": fixed,
    }
    if not job["check"]:
        scene.render.filepath = str(Path(job["output"]).resolve())
        bpy.ops.render.render(write_still=True)
    print("EDITION " + json.dumps(result, allow_nan=False), flush=True)


if __name__ == "__main__":
    run(json.load(sys.stdin))
