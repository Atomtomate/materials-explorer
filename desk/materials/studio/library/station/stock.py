"""Petrol-enamel panel and independent pressed-glass signal lamp for Cycles.

Keep the gauge, wood, hide and metal recipes in the original stock package.
Coordinates and light dimensions are in millimetres, colours are linear RGB.
"""
import json
from math import cos, sin, tau
from pathlib import Path

import bpy
from mathutils import Vector

from library.materials import stock as shared

RECORDS = {
    item["id"]: item
    for item in json.loads(Path(__file__).with_name("materials.json").read_text("utf-8"))
}


def radius(surface, mm):
    xy = surface.vector("MULTIPLY", surface.object, (1 / mm, 1 / mm, 0))
    return surface.node("VectorMath", xy, operation="LENGTH").outputs["Value"]


def enamel(surface, wear):
    """Slight orange peel below a thin clear coat and fretting at raised rims."""
    record = surface.record
    stipple = surface.noise(record["grainMm"], 2.3)
    broad = surface.noise(record["mottleMm"], 3.1)
    shade = surface.linear(broad, 1.18, -.09, True)
    low = shared.rgba(record["linearRGB"], .65)
    high = shared.rgba(record["linearRGB"], 1.32)
    color = surface.mix(shade, low, high)
    edge = surface.linear(surface.geo["Pointiness"], 6.7, -3.49, True)
    rub = surface.mul(edge, surface.mul(stipple, .94 * wear))
    color = surface.mix(rub, color, (.134, .079, .032, 1))
    roughness = surface.linear(stipple, .137, record["roughness"] - .066)
    surface.relief(stipple, .037, .51)
    surface.put("Coat Roughness", .243)
    surface.finish(color, roughness, 0, record["coat"])


def burner(surface, power):
    """An opal button, hottest above the central filament."""
    record = surface.record
    r = radius(surface, record["radiusMm"])
    focus = surface.linear(r, -1, 1, True)
    strength = surface.linear(surface.mul(focus, focus), 7 * power, .38 * power)
    surface.finish(shared.rgba(record["linearRGB"]), record["roughness"], 0, .23)
    surface.put("Emission Color", shared.rgba(record["emissionRGB"]))
    surface.put("Emission Strength", strength)
    surface.material["nocturne_power"] = power


def optic(surface, power):
    """The actual moulded faces give each step its own highlight.

    Apply the filter once to rays entering the shell. Keep a direct path to
    the reflector alongside a smaller bent-ray contribution. A radial scatter
    term approximates light redistributed by the six pressed rings.
    """
    record = surface.record
    tint = shared.rgba(record["transmittedRGB"])
    roughness = record["roughness"]
    profile = surface.linear(radius(surface, 12.35), -1, 1, True)
    spread = surface.linear(surface.mul(profile, profile), .55, .045)
    facing = surface.dot(surface.geo["Normal"], surface.geo["Incoming"])
    scatter = surface.mul(spread, surface.linear(facing, .88, .22))
    amount = surface.mul(scatter, power * 1.13)
    glow = surface.node("Emission", tint, amount).outputs[0]

    surface.finish(shared.rgba(record["linearRGB"]), roughness, 0, .24)
    direct = surface.node("BsdfTransparent", tint).outputs[0]
    bent = surface.node("BsdfRefraction", tint, roughness * .47, record["ior"]).outputs[0]
    transmitted = surface.node("MixShader", .18, direct, bent).outputs[0]
    pigmented = surface.node("MixShader", .32, transmitted, surface.bs.outputs[0]).outputs[0]
    interior = surface.node("AddShader", pigmented, glow).outputs[0]
    fresnel = surface.node("Fresnel", record["ior"]).outputs[0]
    reflection = surface.node("BsdfAnisotropic", (.96, .982, 1, 1), roughness).outputs[0]
    outer = surface.node("MixShader", fresnel, interior, reflection).outputs[0]
    inner = surface.node("BsdfTransparent", (.993, .993, .993, 1)).outputs[0]
    cover = surface.node("MixShader", surface.geo["Backfacing"], outer, inner)
    surface.wire(surface.out.inputs["Surface"], cover.outputs[0])
    surface.material["nocturne_power"] = power


def build(values):
    """Return all v1 stock plus the independent lamp and panel bindings."""
    materials = shared.build(values)

    def make(slot, record):
        surface = shared.Surface(slot, record, values["presentation.style"])
        materials[slot] = surface.material
        return surface

    housing = make("lampHousing", shared.STOCK[values["lamp.alloy"]])
    shared.metal(housing, values["lamp.wear"], values["lamp.roughness"])
    enamel(make("petrol", RECORDS["petrol"]), values["materials.wear"])
    burner(make("lampCore", RECORDS["lampCore"]), values["lamp.power"])
    optic(make("lampLens", RECORDS[values["lamp.lens"]]), values["lamp.power"])
    return materials


def illuminate(values, originMm):
    """Five outward-facing diffusers approximate spill around the optical rim."""
    power = values["lamp.power"]
    if not power:
        return []
    lens = RECORDS[values["lamp.lens"]]
    core = RECORDS["lampCore"]
    color = tuple(a*b for a, b in zip(lens["transmittedRGB"], core["emissionRGB"]))
    center = Vector(originMm) + Vector((0, 0, core["spillHeightMm"]))
    diffusers = []
    count = 5
    for i in range(count):
        a = tau * i / count
        outward = Vector((cos(a), sin(a), 0))
        source = bpy.data.lights.new("Signal spill", "AREA")
        source.color = color
        source.shape = "DISK"
        source.size = core["spillWidthMm"]
        source.energy = core["spillWatts"] * power / count
        obj = bpy.data.objects.new("Signal spill", source)
        bpy.context.collection.objects.link(obj)
        obj.location = center + outward * core["spillRadiusMm"]
        direction = outward * .865 - Vector((0, 0, .50))
        obj.rotation_euler = direction.to_track_quat("-Z", "Y").to_euler()
        diffusers.append(obj)
    return diffusers
