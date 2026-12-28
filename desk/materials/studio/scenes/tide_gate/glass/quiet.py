"""Soft rear-wall trial. The actual glass surfaces and the dry control remain intact."""
from math import cos, radians

from . import module, shoulder, window, tint


def build(scene,state="field",*,cool=False,roughness=.115):
    if state=="control":
        return module.build(scene,state)
    if state!="field":
        raise ValueError('Expected control or field')
    if not .018<roughness<1:
        raise ValueError('The rear finish must be rougher than the clear border')
    info = shoulder.shape(scene)
    window.faces(scene,info,rear=roughness)
    mesh = scene.objects['Glass · Hollow crown'].data
    back = mesh.materials[-1]
    gradient = next(n for n in back.node_tree.nodes if n.type=='MAP_RANGE')
    gradient.inputs[1].default_value = module.INNER*cos(radians(73))
    gradient.inputs[2].default_value = module.INNER*cos(radians(8))
    # Keep the actual bonded polar patches on the original glass slot.
    for p in mesh.polygons:
        if p.material_index==len(mesh.materials)-1 and p.center.y<gradient.inputs[1].default_value:
            p.material_index=0
    mesh.update()
    info['rearFadeDeg'] = [8,73]
    if cool:
        tint.glaze(back,gradient,info)
    return info
