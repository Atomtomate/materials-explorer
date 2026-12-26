r"""Verify the pressed optic and optionally compare matched Cycles lamp views.

Run from studio with .\run.ps1 -m library.station.test_optic [--render].
"""
import argparse
import json
from pathlib import Path
import subprocess

import bpy
import numpy as np

from library.station import stock, worker

STUDIO = Path(__file__).resolve().parents[2]
OUT = STUDIO / ".work" / "stock-rig"
RECIPES = (("amber", "bench"), ("ruby", "platform"), ("green", "parlour"))


def plans():
    """Always use replayed engine values so inheritance and locks are applied."""
    program = """
      const S=require('./library/station/engine.js');
      const pairs=JSON.parse(process.argv[1]);
      const plans=pairs.flatMap(([lens,environment])=>[0,.4,1].map(power=>{
        const doc=S.create({'lamp.lens':lens,'lamp.power':power,'environment.id':environment,
          'scene.view':'lamp','materials.alloy':'nickel','gauge.alloy':'copper',
          'lamp.alloy':'brass','lamp.wear':.31,'lamp.roughness':.14},
          ['scene.host','lamp.lens','lamp.alloy']);
        const link=S.link(doc);
        return S.resolve(S.fromHash(link.slice(link.indexOf('#'))));
      }));
      process.stdout.write(JSON.stringify(plans));
    """
    raw = subprocess.check_output(["node", "-e", program, json.dumps(RECIPES)], cwd=STUDIO)
    return json.loads(raw)


def check_graph(plan):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    values = plan["values"]
    mats = stock.build(values)
    lens = stock.RECORDS[values["lamp.lens"]]
    core = stock.RECORDS["lampCore"]
    power = values["lamp.power"]
    glass = mats["lampLens"]
    assert glass["nocturne_material"] == lens["id"]
    assert mats["lampHousing"]["nocturne_material"] == "brass"
    assert mats["housing"]["nocturne_material"] == "copper"
    assert mats["hardware"]["nocturne_material"] == "nickel"
    assert abs(mats["lampHousing"]["nocturne_wear"] - .31) < 1e-6
    assert abs(mats["lampHousing"]["nocturne_roughness"] - .14) < 1e-6
    assert mats["lampCore"]["nocturne_power"] == glass["nocturne_power"] == power
    nodes = glass.node_tree.nodes
    for kind in ("BSDF_REFRACTION", "BSDF_TRANSPARENT", "FRESNEL", "EMISSION"):
        assert any(n.type == kind for n in nodes), kind
    refraction = next(n for n in nodes if n.type == "BSDF_REFRACTION")
    np.testing.assert_allclose(refraction.inputs["Color"].default_value[:3], lens["transmittedRGB"])
    assert abs(refraction.inputs["IOR"].default_value - lens["ior"]) < 1e-6
    origin = np.array(plan["instances"][2]["transform"]["translationMm"])
    lights = stock.illuminate(values, origin)
    assert len(lights) == (5 if power else 0)
    assert abs(sum(o.data.energy for o in lights) - core["spillWatts"] * power) < .001
    for obj in lights:
        offset = np.array(obj.location) - origin
        np.testing.assert_allclose(np.linalg.norm(offset[:2]), core["spillRadiusMm"], atol=1e-5)
        np.testing.assert_allclose(offset[2], core["spillHeightMm"])
        np.testing.assert_allclose(obj.data.color, np.multiply(core["emissionRGB"], lens["transmittedRGB"]))
        assert obj.data.type == "AREA" and obj.data.shape == "DISK"


def render(plan):
    values = plan["values"]
    name = f"signal-{values['lamp.lens']}-{int(values['lamp.power'])}"
    output = OUT / (name + ".png")
    OUT.mkdir(parents=True, exist_ok=True)
    worker.render(dict(plan, id=name, samples=8, width=504, output=str(output)))
    image = bpy.data.images.load(str(output), check_existing=False)
    width, height = image.size
    pixels = np.array(image.pixels[:]).reshape(height, width, 4)[:, :, :3]
    bpy.data.images.remove(image)
    y, x = np.indices(pixels.shape[:2])
    r = np.hypot((x+.5) - width/2, (y+.5) - height/2) * plan["camera"]["spanMm"] / width
    # Geometric regions in mm, identical for the live and Cycles views.
    return np.array([pixels[r < 2.4].mean(0),
                     pixels[(r > 5.2) & (r < 10.2)].mean(0),
                     pixels[(r > 16.8) & (r < 20.6)].mean(0)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--render", action="store_true")
    args = parser.parse_args()
    cases = plans()
    for plan in cases:
        check_graph(plan)
    print("Station optics passed for three tinted filters and three power levels.")
    if args.render:
        for index, (lens, env) in enumerate(RECIPES):
            dark = render(cases[3*index])
            lit = render(cases[3*index + 2])
            channel = 1 if lens == "green" else 0
            print(f"{lens} / {env} dark and lit core, glass, rim", dark.round(4), lit.round(4))
            assert lit[0].mean() > dark[0].mean() + .12
            assert dark[1].argmax() == channel and lit[1].argmax() == channel
            assert dark[1, channel] > dark[1].min() * 1.8
            assert lit[2, channel] > dark[2, channel] + .005


if __name__ == "__main__":
    main()
