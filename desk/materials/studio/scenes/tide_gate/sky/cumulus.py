"""An opt-in bank for the inlet. Leave module.build and the first series intact."""
import bpy
from . import module as original

# World-space centres then half-extents (m). The boundary is always r < 1.
BANK = (
    # Behind the western bough. A break separates this from the dome.
    (-158, 364, 58, 38, 21,  9),
    (-148, 347, 69, 17, 15, 13),
    (-147, 352, 76,  8, 12,  9),
    (-139, 359, 65, 12, 13,  7),
    ( -86, 341, 92, 25, 16,  6),
    ( -80, 335, 96, 13, 12,  7),
    ( -65, 348, 99, 14, 12,  5),
    # Between the clock and the pine. Keep the high sweep of the rings clear.
    ( -12, 378, 61, 22, 24, 13),
    (  -6, 363, 68, 15, 21, 13),
    (   1, 352, 75, 12, 18, 14),
    (  10, 346, 78,  9, 13, 10),
    (  14, 370, 68, 18, 19, 13),
    (  33, 415, 66, 14, 19, 11),
    (  41, 438, 60, 25, 18,  7),
    # The low torn line passes below the brass armature.
    ( 103, 462, 28, 35, 17,  7),
    ( 136, 466, 38, 13, 13,  5),
    ( 171, 429, 34, 24, 11,  4),
    ( 209, 458, 38, 26, 19,  8),
    ( 232, 482, 44, 18, 16, 13),
    # Rising from a ragged lee edge, the east crown reaches into the blue.
    # Leave real air underneath it for both dawn bearings and the dry slot.
    ( 113, 356, 76, 17, 15,  8),
    ( 124, 345, 81, 13, 16, 13),
    ( 126, 337, 88,  7, 11,  9),
    ( 141, 358, 76, 23, 20, 10),
    ( 130, 346, 85, 11, 13,  9),
    ( 139, 340, 88, 14, 18, 15),
    ( 145, 333, 95, 10, 12,  9),
    ( 151, 340, 93,  9, 12, 10),
    ( 151, 353, 81, 11, 20, 12),
    ( 166, 362, 78, 16, 15,  7),
    ( 173, 357, 85,  9, 14,  8),
    ( 181, 359, 83,  7, 10,  7),
    # Detached sea-facing flank.
    ( 204, 364, 68, 15, 16, 16),
    ( 207, 375, 53, 18, 15,  7),
    ( 254, 447, 58, 31, 17, 11),
)


def _edge(mat):
    # Reuse the full first-stage shader, including world-space noise, support,
    # phase and peak. Change only the mapping from noise and radius to density.
    tree = mat.node_tree
    body = next(n for n in tree.nodes if n.type=="MATH" and n.operation=="SUBTRACT")
    roll = body.inputs[0].links[0].from_node
    ramp = body.outputs[0].links[0].to_node
    assert roll.operation=="MULTIPLY_ADD" and ramp.operation=="MULTIPLY" and ramp.use_clamp
    roll.inputs[1].default_value = 2.25
    roll.inputs[2].default_value = -.448
    ramp.inputs[1].default_value = 7.5
    mat.name = "sky • Cumulus"


def build(scene, state="field", *, treatment="crown"):
    """Use instead of the original bank. 'layout' holds the first-stage density law."""
    if treatment not in ("layout","crown"):
        raise ValueError(f"Unknown cloud treatment {treatment!r}")
    if state=="control":
        return original.build(scene,state)
    if state!="field":
        raise ValueError(f"Unknown cloud state {state!r}")
    group = bpy.data.collections.new("sky • Eastern updraft")
    scene.collection.children.link(group)
    mesh = original._envelope()
    if treatment=="crown":
        _edge(mesh.materials[0])
    for i, limits in enumerate(BANK):
        original._billow(group,mesh,f"Cumulus {i:02}",limits)
    return dict(state=state, mood=scene.get("tideMood","dawn"), emitters=0, volumes=len(BANK),
                phase="HG", g=original.PHASE, peakPerMetre=original.PEAK, treatment=treatment)
