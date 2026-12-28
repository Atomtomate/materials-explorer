"""Opt-in inlet cloud. The host owns the world, sunlight, camera and sampling."""
import bpy
from . import cumulus, module as base

# Keep the west groups and broken low line. Break the east diagonal into two
# towers, with a shallower advancing face and a recessed saddle between them.
BANK = (
    *cumulus.BANK[:6],
    (-71, 345, 99, 15, 12,  5),
    *cumulus.BANK[7:9],
    (  1, 352, 76, 11, 18, 12),
    (  7, 345, 83,  8, 15, 11),
    ( 13, 340, 81,  5,  9,  6),
    ( 14, 370, 68, 18, 19, 13),
    ( 28, 401, 69, 13, 16, 11),
    ( 41, 438, 60, 25, 18,  7),
    cumulus.BANK[14],
    (137, 464, 34, 29, 10,  5),
    *cumulus.BANK[16:19],
    # Sea-facing shoulder.
    (111, 350, 85, 11, 12,  7),
    (113, 339, 88,  9, 13,  9),
    (113, 356, 76, 15, 15,  7),
    (124, 345, 81, 13, 16, 13),
    (124, 337, 91,  9, 14, 12),
    (118, 333, 91,  8,  9,  8),
    (133, 347, 83, 11, 13,  9),
    # Deep base and a higher, steeper second crest.
    (141, 358, 76, 23, 20, 10),
    (139, 340, 88, 10, 13, 15),
    (144, 333, 95, 10, 12,  9),
    (138, 327, 99,  9,  6,  5),
    (151, 340, 93,  8, 12, 10),
    (152, 348, 83, 10, 14,  9),
    (144, 334, 81,  7,  9,  8),
    # Tower finial seen through the break on the right.
    (165, 364, 78, 16, 15,  6),
    (179, 359, 85, 15, 16, 11),
    (171, 338, 89, 10, 13, 10),
    (174, 333, 88,  6,  9,  5),
    (194, 361, 81, 19, 11,  5),
    *cumulus.BANK[31:],
)


def _scallops(mat):
    """Erode the same bounded body with wind-distorted 3D Voronoi distance."""
    tree = mat.node_tree
    body = next(n for n in tree.nodes if n.type=="MATH" and n.operation=="SUBTRACT")
    roll = body.inputs[0].links[0].from_node
    ramp = body.outputs[0].links[0].to_node
    assert roll.operation=="MULTIPLY_ADD" and ramp.operation=="MULTIPLY" and ramp.use_clamp
    noise = roll.inputs[0].links[0].from_node
    wind = noise.inputs["Vector"].links[0].from_socket

    warp = tree.nodes.new("ShaderNodeVectorMath")
    warp.operation,warp.label,warp.location = "MULTIPLY_ADD","Curl in the wind",(-465,-250)
    tree.links.new(noise.outputs["Fac"],warp.inputs[0])
    warp.inputs[1].default_value = (3.4,-5.1,2.1)
    tree.links.new(wind,warp.inputs[2])
    cells = tree.nodes.new("ShaderNodeTexVoronoi")
    cells.label,cells.location = "Small rolls",(-250,-255)
    cells.voronoi_dimensions,cells.feature,cells.distance = "3D","F1","EUCLIDEAN"
    cells.normalize = False
    tree.links.new(warp.outputs[0],cells.inputs["Vector"])
    for key,value in dict(Scale=.165,Detail=0.,Randomness=1.).items():
        cells.inputs[key].default_value = value

    adjust = tree.nodes.new("ShaderNodeMath")
    adjust.operation,adjust.label,adjust.location = "MULTIPLY_ADD","Scalloped edge",(-46,-260)
    tree.links.new(cells.outputs["Distance"],adjust.inputs[0])
    adjust.inputs[1].default_value = -.52
    tree.links.new(roll.outputs[0],adjust.inputs[2])
    tree.links.new(adjust.outputs[0],body.inputs[0])
    roll.inputs[1].default_value = 1.30
    roll.inputs[2].default_value = .275
    ramp.inputs[1].default_value = 24.
    # Leave room for the extra nodes in the material editor.
    for n in (body,ramp):
        n.location.x += 410
    for n in tree.nodes:
        if n not in (body,ramp) and n.location.x>0:
            n.location.x += 410
    mat.name = "sky • Sunward edge"


def build(scene, state="field", *, treatment="spire"):
    """Use once in place of module.build. 'towers' keeps the smoother edge."""
    if treatment not in ("towers","spire"):
        raise ValueError(f"Unknown cloud treatment {treatment!r}")
    if state=="control":
        return base.build(scene,state)
    if state!="field":
        raise ValueError(f"Unknown cloud state {state!r}")
    group = bpy.data.collections.new("sky • Rising cloud")
    scene.collection.children.link(group)
    mesh = base._envelope()
    (cumulus._edge if treatment=="towers" else _scallops)(mesh.materials[0])
    for i,limits in enumerate(BANK):
        base._billow(group,mesh,f"Tower {i:02}",limits)
    return dict(state=state,mood=scene.get("tideMood","dawn"),emitters=0,volumes=len(BANK),
                phase="HG",g=base.PHASE,peakPerMetre=base.PEAK,treatment=treatment)
