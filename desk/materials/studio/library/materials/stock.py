"""Instrument finishes for Cycles. One local Blender unit is one millimetre."""
import json
from pathlib import Path

import bpy

HERE = Path(__file__).resolve().parent
MAPS = HERE.parents[1] / ".work"
STOCK = {m["id"]: m for m in json.loads((HERE / "manifest.json").read_text(encoding="utf-8"))}


def rgba(rgb, gain=1):
    return (*(v * gain for v in rgb), 1.0)


class Surface:
    """A small node builder. Every texture starts in the part's own coordinates."""

    def __init__(self, slot, record, style):
        self.slot, self.record, self.style = slot, record, style
        mat = self.material = bpy.data.materials.new(f"{slot} · {record['name']}")
        mat.use_nodes = True
        mat["nocturne_slot"] = slot
        mat["nocturne_material"] = record["id"]
        mat["nocturne_version"] = record["version"]
        mat["nocturne_style"] = style
        self.tree = mat.node_tree
        self.bs = self.tree.nodes["Principled BSDF"]
        self.out = self.tree.nodes["Material Output"]
        self.object = self.node("TexCoord").outputs["Object"]
        self.geo = self.node("NewGeometry").outputs

    def wire(self, socket, value):
        if isinstance(value, bpy.types.NodeSocket):
            self.tree.links.new(value, socket)
        else:
            socket.default_value = value

    def node(self, kind, *args, **settings):
        node = self.tree.nodes.new("ShaderNode" + kind)
        for key, value in settings.items():
            setattr(node, key, value)
        for socket, value in zip(node.inputs, args):
            if value is not None:
                self.wire(socket, value)
        return node

    def put(self, key, value):
        self.wire(self.bs.inputs[key], value)

    def math(self, op, *args, clamp=False):
        return self.node("Math", *args, operation=op, use_clamp=clamp).outputs[0]

    def linear(self, x, scale, offset, clamp=False):
        return self.math("MULTIPLY_ADD", x, scale, offset, clamp=clamp)

    def add(self, a, b):
        return self.math("ADD", a, b)

    def mul(self, a, b):
        return self.math("MULTIPLY", a, b)

    def mix(self, t, a, b):
        return self.node("MixRGB", t, a, b).outputs[0]

    def vector(self, op, a, b):
        return self.node("VectorMath", a, b, operation=op).outputs["Vector"]

    def dot(self, a, b):
        return self.node("VectorMath", a, b, operation="DOT_PRODUCT").outputs["Value"]

    def noise(self, mm, detail=2, coord=None, distortion=0):
        v = self.object if coord is None else coord
        n = self.node("TexNoise", v)
        n.inputs["Scale"].default_value = 1 / mm
        n.inputs["Detail"].default_value = detail
        n.inputs["Distortion"].default_value = distortion
        return n.outputs[0]

    def mapped(self, description, region="mapping"):
        """A consistent texel size on both a watch face and a long rail."""
        mapping = description[region]
        x, y = mapping["scaleMm"]
        dx, dy = mapping["offset"]
        sx, sy = mapping["shear"]
        u = self.linear(self.dot(self.object, (1, 0, sx)), 1 / x, dx)
        v = self.linear(self.dot(self.object, (0, 1, sy)), 1 / y, dy)
        return self.node("CombineXYZ", u, v, 0).outputs[0]

    def image(self, record, uv, extension="MIRROR"):
        # Filenames and colour spaces come only from the checked-in manifest.
        path = MAPS / record["file"]
        if not path.is_file():
            raise FileNotFoundError(f"{path.name} missing. Run node composer/prepare.cjs in studio.")
        image = bpy.data.images.load(str(path), check_existing=True)
        if image.colorspace_settings.name != record["space"]:
            image.colorspace_settings.name = record["space"]
        return self.node("TexImage", uv, image=image, extension=extension).outputs[0]

    def packed(self, record, uv, extension="MIRROR"):
        color = self.image(record, uv, extension)
        return self.node("SeparateColor", color).outputs[:3]

    def relief(self, height, distance, strength=0.5):
        if self.style == "print":
            strength *= 0.18
        bump = self.node("Bump", strength, distance)
        self.wire(bump.inputs["Height"], height)
        self.put("Normal", bump.outputs[0])
        self.put("Coat Normal", bump.outputs[0])

    def finish(self, color, roughness, metallic=0, coat=0, emission=0):
        """Use pigment, cut lines and edge ink for the engraved edition."""
        if self.style == "print" and self.slot != "ground":
            if self.record["type"] == "metal":
                tint = {
                    "brass": (0.83, 0.41, 0.064, 1),
                    "copper": (0.75, 0.153, 0.047, 1),
                    "nickel": (0.40, 0.62, 0.71, 1),
                    "movement": (0.44, 0.159, 0.035, 1),
                    "steel": (0.19, 0.32, 0.39, 1),
                }[self.record["id"]]
                color = self.mix(0.74, color, tint)
            # Object-space diagonal ink strokes. Leave typography and the hand solid.
            ink = (0.006, 0.009, 0.016, 1)
            if self.slot in {"wood", "leather", "leatherEdge", "housing", "hardware", "movement"}:
                phase = self.dot(self.object, (5.55, -8.24, 3.1))
                lines = self.linear(self.math("SINE", phase), 4.5, -3.1, True)
                color = self.mix(self.mul(lines, 0.48), color, ink)
            facing = self.node("LayerWeight", 0.5).outputs["Facing"]
            rim = self.linear(facing, 11, -3.74, True)
            cut = self.linear(self.geo["Pointiness"], -13, 6.22, True)
            color = self.mix(self.math("MAXIMUM", rim, cut), color, ink)
            roughness = self.linear(roughness, 0.38, 0.45)
            metallic, coat = 0, 0
            emission = max(emission, 0.1)
            self.put("Specular IOR Level", 0.15)
        self.put("Base Color", color)
        self.put("Roughness", roughness)
        self.put("Metallic", metallic)
        self.put("Coat Weight", coat)
        if emission:
            self.put("Emission Color", color)
            self.put("Emission Strength", emission)


def metal(g, wear, roughness):
    """The clean conductor is exposed on crests. Oxide fills pits first."""
    g.material["nocturne_wear"] = wear
    g.material["nocturne_roughness"] = roughness
    base = rgba(g.record["linearRGB"])
    if wear == 0:
        g.finish(base, roughness, 1)
        return
    field = STOCK["brass"]
    height, polish, retained = g.packed(field["maps"][0], g.mapped(field))
    point = g.geo["Pointiness"]
    cloud = g.noise(6.6, 3)
    brush = g.noise(1, 1.5, g.vector("MULTIPLY", g.object, (0.18, 4.1, 0.66)))
    # The packed blue median is 226/255. A lower value is a more damaged patch.
    pits = g.linear(retained, -1.61, 1.425, True)
    sheltered = g.linear(point, -4.4, 2.2)
    weather = g.add(g.add(pits, sheltered), g.linear(cloud, 0.69, -0.334))
    oxide = g.linear(weather, 1.6 * wear, 0.38 * wear * wear, True)
    # A thin surface film warms copper alloys between the deeper deposits.
    film = g.linear(cloud, 0.57 * wear, 0.46 * wear)
    warm = g.record["id"] in {"brass", "copper", "movement"}
    shift = (0.85, 0.49, 0.21) if warm else (0.79, 0.80, 0.80)
    body = g.mix(film, base, rgba([v * s for v, s in zip(base, shift)]))
    deposit = rgba(g.record["oxideRGB"])
    if warm:
        patina = g.linear(g.add(pits, cloud), 4.7, -5.73, True)
        deposit = g.mix(g.mul(patina, wear), deposit, (0.016, 0.109, 0.088, 1))
    surface = g.mix(oxide, body, deposit)
    scratch = g.linear(brush, 0.15, -0.075)
    grain = g.add(g.linear(polish, 0.96, -0.335), scratch)
    variation = g.add(grain, g.linear(point, -0.64, 0.32))
    worn = g.linear(variation, wear, roughness)
    response = g.linear(oxide, (0.58 - roughness) * 0.61, worn, True)
    g.relief(g.add(height, g.mul(brush, 0.16)), 0.13, wear * 0.62)
    g.finish(surface, g.math("MAXIMUM", response, 0.045), g.linear(oxide, -0.94, 1))

def leather(g, dye, roughness, wear, panel):
    """Oil-dyed hide with separately raised fibres, compressed tooling and cuts."""
    g.material["nocturne_dye"] = dye["id"]
    g.material["nocturne_roughness"] = roughness
    g.material["nocturne_wear"] = wear
    if g.slot == "leatherEdge":
        fibres = g.vector("MULTIPLY", g.object, (0.32, 0.65, 1.63))
        tooth = g.noise(g.record["mapping"]["fibreMm"], 2, fibres)
        g.relief(tooth, 0.17, 0.78)
        color = g.mix(tooth, rgba(dye["linearRGB"], 0.58), rgba(dye["napRGB"], 0.87))
        g.finish(color, min(0.98, roughness + 0.21))
        return
    field = STOCK["saddle"]
    uv = g.mapped(field, "mapping" if panel else "strapMapping")
    height, polish, tooling = g.packed(field["maps"][0], uv, "EXTEND")
    # Break up the cell boundaries with the same locally anchored fold field on
    # every face. The source's saturated highlights never enter the pigment.
    fold = g.noise(8.9, 3.2, distortion=0.46)
    wrinkle = g.noise(1.23, 2.2)
    warp = g.vector("ADD", g.object, g.vector("MULTIPLY", wrinkle, (0.64, -0.75, 0.52)))
    pebble = g.node("TexVoronoi", warp, feature="DISTANCE_TO_EDGE")
    pebble.inputs["Scale"].default_value = 1 / field["mapping"]["grainMm"]
    cell = g.linear(pebble.outputs["Distance"], 7.5, 0, True)
    pores = g.add(g.mul(cell, 0.255), g.mul(wrinkle, 0.6))
    grain = g.add(pores, g.mul(height, 0.94))
    g.relief(grain, 0.20, 0.72)
    stain = g.linear(g.add(fold, g.mul(pores, 0.62)), 1.88, -0.93, True)
    pigment = g.mix(stain, rgba(dye["linearRGB"], 0.19), rgba(dye["linearRGB"], 1.62))
    nicks = g.linear(height, -5, 1.7, True)
    rub = g.linear(g.geo["Pointiness"], 5, -2.54, True)
    fibre = g.linear(g.add(nicks, rub), wear * 1.38, 0, True)
    leather_color = g.mix(fibre, pigment, rgba(dye["napRGB"]))
    gold = g.mul(tooling, 1 - 0.39 * wear) if panel else 0
    color = g.mix(gold, leather_color, (0.81, 0.421, 0.117, 1))
    response = g.add(g.linear(polish, 0.91, roughness - 0.48), g.linear(cell, -0.104, 0.067))
    g.finish(color, g.linear(gold, -0.138, response, True), gold, 0.039)


def wood(g):
    uv = g.mapped(g.record)
    pigment, data = g.record["maps"]
    color = g.image(pigment, uv)
    height, roughness, coat = g.packed(data, uv)
    g.relief(height, 0.36, 0.69)
    g.put("Coat Roughness", 0.32)
    g.finish(color, g.linear(roughness, 0.83, 0.146), 0, g.mul(coat, 0.21))


def crystal(g):
    # A thin, antireflective cover. Trace straight through to the hand, with
    # angle-dependent surface reflection and no opaque shadow on the dial.
    ior = g.record["ior"]
    clear = g.node("BsdfTransparent", (0.991, 0.998, 1, 1)).outputs[0]
    reflection = g.node("BsdfAnisotropic", (0.77, 0.92, 1, 1), 0.078).outputs[0]
    fresnel = g.node("Fresnel", ior).outputs[0]
    facing = g.node("LayerWeight", 0.5).outputs["Facing"]
    amount = g.mul(fresnel, g.linear(facing, 0.83, 0.13))
    amount = g.mul(amount, g.node("LightPath").outputs["Is Camera Ray"])
    cover = g.node("MixShader", amount, clear, reflection)
    g.wire(g.out.inputs["Surface"], cover.outputs[0])
    g.tree.nodes.remove(g.bs)


def bench(g):
    """Dark work surface under the cuff. Keep the fine scuff contrast low."""
    setting = g.record["bench"]
    table = STOCK[setting["recipe"]]
    fine, broad = setting["wearMm"]
    height, _, _ = g.packed(table["maps"][1], g.mapped(table))
    cloud = g.noise(broad, 3.4, distortion=0.56)
    freckles = g.noise(fine, 2.4)
    scuff = g.linear(height, -5.8, 2.31, True)
    stain = g.linear(g.add(cloud, g.mul(freckles, 0.62)), 1.94, -1.16, True)
    slate = g.mix(stain, (0.004, 0.005, 0.007, 1), (0.036, 0.028, 0.023, 1))
    patina = g.mix(g.mul(scuff, 0.5), slate, (0.063, 0.045, 0.027, 1))
    g.relief(g.add(height, g.mul(freckles, 0.26)), 0.44, 0.69)
    g.put("Specular IOR Level", 0.13)
    g.finish(patina, g.linear(stain, -0.22, 0.94))


def detail(g):
    color = rgba(g.record["linearRGB"])
    if g.slot == "face":
        stipple = g.noise(0.27, 1)
        g.relief(stipple, 0.013, 0.38)
        g.put("Specular IOR Level", 0.23)
        g.finish(g.mix(stipple, color, rgba(color[:3], 0.39)), 0.47, 0.09, 0.042)
    elif g.slot == "pointer":
        g.finish(color, 0.28, 0.09, 0.22, 0.195)
    elif g.slot == "ivory":
        g.finish(color, 0.37, 0.04, 0.14, 0.17)
    elif g.slot == "shadow":
        g.put("Specular IOR Level", 0.125)
        g.finish(color, 0.7)
    elif g.slot == "jewel":
        g.put("Coat Roughness", 0.095)
        g.finish(color, 0.15, 0.22, 0.76, 0.068)
    elif g.slot == "thread":
        g.relief(g.noise(0.12, 1), 0.065)
        g.finish(color, 0.65, 0, 0.05)
    elif g.slot == "ground":
        g.put("Specular IOR Level", 0.09)
        g.finish(g.mix(g.noise(17, 3), rgba(color[:3], 0.45), color), 0.87)


def build(values):
    """Return all required slot materials from the resolved flat scene values."""
    mats = {}
    dye = STOCK[values["materials.leather"]]

    def make(slot, record=None):
        graph = Surface(slot, record if record is not None else STOCK[slot], values["presentation.style"])
        mats[slot] = graph.material
        return graph

    for scope, slot in (("gauge", "housing"), ("materials", "hardware")):
        alloy = STOCK[values[scope + ".alloy"]]
        metal(make(slot, alloy), values[scope + ".wear"], values[scope + ".roughness"])
    metal(make("movement"), values["gauge.wear"], 0.305)
    # Burnished screws are shared by the hosts and gauge. Keep their finish
    # independent of either casting's condition.
    metal(make("steel"), 0.24, 0.181)
    for slot in ("leather", "leatherEdge"):
        graph = make(slot, dye if slot == "leather" else None)
        leather(graph, dye, values["materials.leatherRoughness"], values["materials.wear"],
                values.get("scene.host") == "cabinet")
    wood(make("wood"))
    crystal(make("cover"))
    for slot in ("face", "pointer", "shadow", "ivory", "jewel", "thread"):
        detail(make(slot))
    ground = make("ground")
    if values.get("scene.host") == ground.record["bench"]["host"]:
        bench(ground)
    else:
        detail(ground)
    return mats
