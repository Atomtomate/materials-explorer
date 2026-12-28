"""Optional eastern updraft erosion. Apply once to a clean bank or an exact ledge."""
from . import spire, tight


def _erode(tree, position, density):
    """The study reuses this scalar graph unchanged on a Geometry Nodes field."""
    grain, = [n for n in tree.nodes if n.type == "TEX_NOISE"]
    rolls, = [n for n in tree.nodes if n.type == "TEX_VORONOI"]
    n, v = grain.outputs["Fac"], rolls.outputs["Distance"]

    def node(kind, x, y, label=""):
        item = tree.nodes.new("ShaderNode"+kind)
        item.location, item.label = (x, y), label
        return item

    def link(value, socket):
        if isinstance(value, (int, float, tuple)):
            socket.default_value = value
        else:
            tree.links.new(value, socket)

    def op(operation, x, y, *values, vector=False, clamp=False, label=""):
        item = node("VectorMath" if vector else "Math", x, y, label)
        item.operation = operation
        if clamp:
            item.use_clamp = True
        for i, value in enumerate(values):
            link(value, item.inputs[i])
        return item.outputs[0]

    # Fixed world metres. Lean the eddies to the east and slightly upwards
    # as they run out to sea. The old turbulence curls their smaller edges.
    xyz = node("SeparateXYZ", -910, -970, "Metres")
    link(position, xyz.inputs[0])
    x, y, z = xyz.outputs
    lean = op("MULTIPLY_ADD", -690, -970, y, (-.182, 0, -.08), position,
              vector=True, label="Updraft")
    shape = op("MULTIPLY_ADD", -475, -970, lean, (1/7.75, 1/23, 1/4.7), (.1, 2.1, 2.71),
               vector=True, label="Length scales")
    curl = op("MULTIPLY_ADD", -260, -970, n, (.74, .51, .73), shape, vector=True)
    eddies = node("TexNoise", -45, -970, "Wind folds")
    eddies.noise_dimensions, eddies.noise_type, eddies.normalize = "3D", "FBM", True
    link(curl, eddies.inputs["Vector"])
    for key, value in dict(Scale=1., Detail=1.6, Roughness=.49, Lacunarity=2., Distortion=0.).items():
        link(value, eddies.inputs[key])

    # The denser windward rolls remain. Extend the openings lower down.
    low = op("MULTIPLY_ADD", 370, -1180, z, -1/16, 89/16, clamp=True, label="Under 89 m")
    field = op("MULTIPLY_ADD", 170, -725, n, -.10, eddies.outputs["Fac"])
    field = op("MULTIPLY_ADD", 370, -725, v, .047, field)
    field = op("MULTIPLY_ADD", 570, -725, low, .077, field)
    hole = op("MULTIPLY_ADD", 770, -725, field, 28., .5-28*.5775, clamp=True, label="Cavities")

    # Fade through height, leave the western bank and low streamers intact.
    east = op("MULTIPLY_ADD", -475, -1540, x, .05, -3.9, clamp=True, label="East")
    foot = op("MULTIPLY_ADD", -260, -1540, z, .1, -5.7, clamp=True, label="Above 57 m")
    top = op("MULTIPLY_ADD", 170, -1540, z, -.2, 20.6, clamp=True, label="Crest")
    band = op("MULTIPLY", 370, -1540, east, foot)
    band = op("MULTIPLY", 570, -1540, band, top)
    removed = op("MULTIPLY", 980, -725, band, hole)
    keep = op("SUBTRACT", 1190, -725, 1., removed, clamp=True, label="Remaining fraction")
    return op("MULTIPLY", 1410, 280, density, keep, label="Extinction per metre")


def refit(group, info):
    """In-place material swap for an assembled, unmodified 42-billow ledge."""
    mesh = group.objects[0].data
    rows = tight.ledge(spire.BANK)
    if (info.get("treatment") != "ledge" or info.get("boundaryFaces") != 50 or
            len(group.objects) != len(rows) or len(mesh.polygons) != 50 or
            any(o.data != mesh or tuple(o.location)+tuple(o.scale) != row
                for o, row in zip(group.objects, rows))):
        raise ValueError("Expected the original ledge with its 42 shared shells")
    mat = mesh.materials[0]
    tree = mat.node_tree
    position, = [n.outputs["Position"] for n in tree.nodes if n.type == "NEW_GEOMETRY"]
    scatter, = [n for n in tree.nodes if n.type == "VOLUME_SCATTER"]
    socket = scatter.inputs["Density"]
    value = _erode(tree, position, socket.links[0].from_socket)
    tree.links.new(value, socket)
    scatter.location.x = 1630
    scatter.outputs[0].links[0].to_node.location.x = 1880
    mat.name = "sky • Wind folds"
    return dict(info, treatment="fold", parent="ledge", erosion="world space")


def build(scene, state="field"):
    """Build once in place of sky.module. Control leaves the distant air clear."""
    before = set(scene.collection.children)
    info = tight.build(scene, state, treatment="ledge")
    if state == "control":
        return info
    group, = set(scene.collection.children)-before
    return refit(group, info)
