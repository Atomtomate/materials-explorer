"""Broken cloud over the inlet. Cycles, metres. No camera or lighting of its own."""
import bpy

# Centre, then half-extents in metres. The boxes only bound the medium.
# Break the line of the bank at the planet, under the rings and at the sun.
BANK = (
    (-241, 462, 32, 44, 28, 14),
    (-194, 407, 41, 50, 21, 17),
    (-165, 388, 53, 28, 12,  8),
    (-140, 450, 34, 54, 18, 11),
    (-116, 418, 36, 24, 13, 12),
    ( -80, 459, 28, 39, 13,  5),
    # Wind-torn shelf below the rings. Two different distances.
    (  23, 380, 48, 38, 13,  7),
    (  42, 388, 56, 23,  8,  5),
    (  51, 484, 29, 55, 27, 14),
    (  92, 472, 34, 35, 23, 14),
    (  70, 446, 49, 32, 16, 12),
    # Near spires west of the opening, then detached streamers above.
    ( 111, 398, 53, 46, 34, 30),
    ( 141, 410, 62, 27, 23, 22),
    ( 121, 357, 70, 27, 20, 25),
    (  99, 354, 72, 23, 14, 11),
    ( 141, 345, 84, 33, 13, 10),
    ( 183, 368, 95, 24, 11,  6),
    # The low lip, then the steeper eastern bank.
    ( 164, 416, 40, 49, 22, 15),
    ( 184, 374, 42, 32, 19,  8),
    ( 219, 461, 29, 62, 32, 18),
    ( 227, 410, 60, 22, 15, 29),
    ( 206, 362, 73, 20, 18, 20),
    ( 256, 429, 59, 29, 34, 36),
)
PEAK = 0.13   # scattering per metre per envelope, neutral, without absorption
PHASE = 0.56  # Henyey-Greenstein mean cosine


def _medium():
    mat = bpy.data.materials.new("sky • Salt wind")
    mat.use_nodes = True
    tree = mat.node_tree
    tree.nodes.clear()

    def node(kind, x, y, label=""):
        n = tree.nodes.new("ShaderNode" + kind)
        n.location, n.label = (x, y), label
        return n

    def link(value, socket):
        if isinstance(value, (tuple, float, int)):
            socket.default_value = value
        else:
            tree.links.new(value, socket)

    def math(op, x, y, *values, clamp=False):
        n = node("Math", x, y)
        n.operation, n.use_clamp = op, clamp
        for i, value in enumerate(values):
            link(value, n.inputs[i])
        return n.outputs[0]

    # Fixed world-space turbulence crosses boundaries. Object space supplies
    # only a smooth falloff. Nothing samples a view, light or painted sky.
    position = node("NewGeometry", -1130, 0).outputs["Position"]
    wind = node("VectorMath", -910, 0, "Wind along X")
    wind.operation = "MULTIPLY"
    link(position, wind.inputs[0])
    link((.68, 1, 1.24), wind.inputs[1])
    noise = node("TexNoise", -690, 0, "Roll and fray")
    link(wind.outputs[0], noise.inputs["Vector"])
    for key, value in dict(Scale=.092, Detail=4.5, Roughness=.63, Distortion=.16).items():
        noise.inputs[key].default_value = value

    radius = node("VectorMath", -690, 320, "Local radius")
    radius.operation = "LENGTH"
    link(node("TexCoord", -910, 320).outputs["Object"], radius.inputs[0])
    r = radius.outputs["Value"]
    outer = math("MULTIPLY_ADD", -460, 360, r, -5, 5, clamp=True)
    roll = math("MULTIPLY_ADD", -460, 0, noise.outputs["Fac"], 3.65, -1.32)
    edge = math("SUBTRACT", -240, 0, roll, r)
    body = math("MULTIPLY", -40, 0, edge, 3.6, clamp=True)
    mass = math("MULTIPLY", 160, 280, body, outer)
    extinction = math("MULTIPLY", 360, 280, mass, PEAK)
    scatter = node("VolumeScatter", 560, 280, "Droplets")
    scatter.phase = "HENYEY_GREENSTEIN"
    link((1, 1, 1, 1), scatter.inputs["Color"])
    link(PHASE, scatter.inputs["Anisotropy"])
    link(extinction, scatter.inputs["Density"])
    link(scatter.outputs[0], node("OutputMaterial", 800, 280).inputs["Volume"])
    return mat


def _envelope():
    mesh = bpy.data.meshes.new("sky • Boundary")
    ring = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    mesh.from_pydata([(x, y, z) for z in (-1, 1) for x, y in ring], [],
                     [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5),
                      (2, 3, 7, 6), (3, 0, 4, 7)])
    mesh.update()
    mesh.materials.append(_medium())
    return mesh


def _billow(collection, mesh, name, limits):
    obj = bpy.data.objects.new("sky • " + name, mesh)
    obj.location, obj.scale = limits[:3], limits[3:]
    obj.display_type = "WIRE"
    collection.objects.link(obj)
    return obj


def build(scene, state="field"):
    """Use clear air for the control. The bank takes all light from the host."""
    if state not in ("field", "control"):
        raise ValueError(f"Unknown cloud state {state!r}")
    info = dict(state=state, mood=scene.get("tideMood", "dawn"), emitters=0, volumes=0)
    if state == "field":
        group = bpy.data.collections.new("sky • Broken bank")
        scene.collection.children.link(group)
        mesh = _envelope()
        for i, limits in enumerate(BANK):
            _billow(group, mesh, f"Billow {i:02}", limits)
        info.update(volumes=len(BANK), phase="HG", g=PHASE, peakPerMetre=PEAK)
    return info
