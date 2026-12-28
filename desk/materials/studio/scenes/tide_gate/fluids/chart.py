"""An orthographic target with eight horizontal lanes, a broad edge and 8 mm bars."""
from math import cos, radians, sin
from mathutils import Vector

from . import module as m


def chart(scene, case, scale):
    from .study import camera, sky_fill
    degrees = 45 if case=='slant' else 0
    a = radians(degrees)
    sky_fill(scene, (0,0,0))
    # A card in the U,Z plane. At 45 degrees the bare edge still projects to x=0.
    cam = camera(scene, m.FRAME @ Vector((-sin(a), -cos(a), 0)), m.FRAME.translation)
    cam.data.type, cam.data.ortho_scale = 'ORTHO', .3
    r = scene.render
    r.resolution_x, r.resolution_y = 150*scale, 120*scale
    p = m._Parts(scene, "Transmission test")
    mat, tree, out = m._tree("White reference")
    emitter = tree.nodes.new("ShaderNodeEmission")
    emitter.inputs['Color'].default_value = (1,1,1,1)
    emitter.inputs['Strength'].default_value = 1.
    tree.links.new(emitter.outputs[0], out.inputs[0])
    # Isolated self-lit card, black gaps to world. Disable next-event sampling
    # for the reference so these rays measure the card seen through the panes.
    mat.cycles.emission_sampling = 'NONE'
    p.plaque("Reference", (-200, .5, 0), (400,1,460), mat)
    for i in range(20):
        p.plaque("Bright bar", (44+i*16, .5, 0), (8,1,460), mat)
    rows = (("air", 0, 1., None), ("oil-clear", 50, m.OIL, None),
            ("oil", 50, m.OIL, m.OIL_LOSS), ("aqua-clear", 50, m.AQUA, None),
            ("aqua", 50, m.AQUA, m.AQUA_LOSS), ("polished", 6, 1.52, None),
            ("frost", 6, 1.52, None), ("ruby", 6, 1.52, m.RUBY_LOSS))
    for j,(label, d, n, loss) in enumerate(rows):
        if not d:
            continue
        block = p.plaque(label, (0, -30-d/2, 105-j*30), (720,d,29),
                         m._glass(label, n, loss, 0.))
        if label == "frost":
            block.data.materials.append(m._glass("Rear grind", n, rough=m.FROST))
            # The first polygon is the face nearest the card.
            assert block.data.polygons[0].normal.y > .99
            block.data.polygons[0].material_index = 1
    return [r.resolution_x, r.resolution_y], dict(angle=degrees, rows=rows, scale_px_mm=scale/2,
                                                 rearGap_mm=30, barWidth_mm=8)
