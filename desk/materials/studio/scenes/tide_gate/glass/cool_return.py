"""Opt-in T4 glass with the .080 cool rear surface and a single return per octant."""
from . import quiet, turn


def build(scene, state="field"):
    """Build the same two meshes once, preserving the existing dry control."""
    info = quiet.build(scene, state, cool=True, roughness=.080)
    if state == "control":
        return info
    return turn.polish(scene, info)
