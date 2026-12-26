"""Light recipes for a millimetre-scale orthographic instrument stage."""
import json
from math import cos, radians, sin
from pathlib import Path

import bpy
from mathutils import Matrix, Vector

ENVIRONMENTS = {
    item["id"]: item
    for item in json.loads(Path(__file__).with_name("manifest.json").read_text(encoding="utf-8"))
}


def direction(azimuth, elevation):
    """Unit vector from the centre to the key, in world axes."""
    a, e = radians(azimuth), radians(elevation)
    return Vector((cos(a) * cos(e), sin(a) * cos(e), sin(e)))


def _area(name, center, radius, ray, width, height, intensity, rgb=None, kelvin=None):
    data = bpy.data.lights.new(name, "AREA")
    data.shape = "RECTANGLE"
    data.size, data.size_y = width, height
    data.normalize = True
    data.energy = intensity * radius ** 2
    if kelvin is not None:
        data.use_temperature = True
        data.temperature = kelvin
    else:
        data.color = rgb
    obj = bpy.data.objects.new(name, data)
    bpy.context.collection.objects.link(obj)
    obj.location = center + ray * radius
    # Keep a window upright in the portrait. A pole needs a different up vector.
    up = Vector((0, 1, 0)) if abs(ray.y) < 0.99999 else Vector((0, 0, 1))
    right = up.cross(ray).normalized()
    obj.rotation_mode = "QUATERNION"
    obj.rotation_quaternion = Matrix((right, ray.cross(right), ray)).transposed().to_quaternion()
    return obj


def _steam(center, span, amount):
    """Single visible bank of scattering steam. Clear an ellipse over the dial."""
    if amount == 0:
        return None
    # Limit the traced depth to 0.23 spans. The front sits above the table.
    mesh = bpy.data.meshes.new("Steam bank")
    corners = [(a * span, b * span, z * span)
               for z in (-0.045, 0.185)
               for a, b in ((-0.8, -0.56), (0.8, -0.56), (0.8, 0.56), (-0.8, 0.56))]
    faces = [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5),
             (2, 3, 7, 6), (3, 0, 4, 7)]
    mesh.from_pydata(corners, [], faces)
    mesh.update()
    obj = bpy.data.objects.new("Steam", mesh)
    obj.location = center
    bpy.context.collection.objects.link(obj)
    obj.visible_shadow = False
    obj.visible_diffuse = False
    obj.visible_glossy = False
    obj.visible_volume_scatter = False
    mat = bpy.data.materials.new("Suspended water droplets")
    mesh.materials.append(mat)
    mat.use_nodes = True
    mat.cycles.volume_step_rate = 2.5
    nodes, links = mat.node_tree.nodes, mat.node_tree.links
    nodes.remove(nodes["Principled BSDF"])

    def node(kind, *args, **attrs):
        result = nodes.new("ShaderNode" + kind)
        for key, value in attrs.items():
            setattr(result, key, value)
        for socket, value in zip(result.inputs, args):
            if isinstance(value, bpy.types.NodeSocket):
                links.new(value, socket)
            else:
                socket.default_value = value
        return result

    position = node("TexCoord").outputs["Object"]
    scale = (4.8 / span, 20.7 / span, 2.3 / span)
    flow = node("VectorMath", position, scale, operation="MULTIPLY").outputs[0]
    noise = node("TexNoise", flow)
    noise.inputs["Scale"].default_value = 1.0
    noise.inputs["Distortion"].default_value = 0.77
    noise.inputs["Detail"].default_value = 2.3
    wisps = node("Math", noise.outputs[0], 5.3, -2.29, operation="MULTIPLY_ADD", use_clamp=True)
    mask = node("VectorMath", position, (3.45 / span, 4.5 / span, 0), operation="MULTIPLY")
    radius = node("VectorMath", mask.outputs[0], operation="LENGTH").outputs["Value"]
    fade = node("Math", radius, 2.2, -1.50, operation="MULTIPLY_ADD", use_clamp=True)
    density = node("Math", wisps.outputs[0], fade.outputs[0], operation="MULTIPLY")
    strength = node("Math", density.outputs[0], 0.42 * amount / span, operation="MULTIPLY")
    scatter = node("VolumeScatter", (0.97, 0.975, 1, 1), strength.outputs[0], 0.32)
    links.new(scatter.outputs[0], nodes["Material Output"].inputs["Volume"])
    return obj

def build(values, center, span):
    """Add lights to a freshly reset stage. Leave the camera and exposure alone."""
    recipe = ENVIRONMENTS[values["environment.id"]]
    center = Vector(center)
    fill = values["light.fill"]
    ambient = recipe["ambientLinearRGB"]
    world = bpy.data.worlds.new(recipe["name"])
    world.use_nodes = True
    background = world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = (*ambient, 1)
    background.inputs["Strength"].default_value = fill
    bpy.context.scene.world = world
    key = recipe["key"]
    ray = direction(values["light.azimuthDeg"], values["light.elevationDeg"])
    width = values["light.sizeMm"]
    lamp = _area("Key", center, key["radiusSpans"] * span, ray,
                 width, width * key["heightRatio"],
                 key["wattsPerRadiusMmSquared"] * values["light.power"],
                 kelvin=values["light.kelvin"])
    others = []
    for source in recipe["fillLights"]:
        ray = direction(source["azimuthDeg"], source["elevationDeg"])
        others.append(_area(source["name"], center, source["radiusSpans"] * span, ray,
                            source["widthSpans"] * span, source["heightSpans"] * span,
                            source["wattsPerRadiusMmSquared"] * fill, rgb=source["linearRGB"]))
    steam = _steam(center, span, values["medium.density"])
    return {"key": lamp, "fills": others, "steam": steam}
