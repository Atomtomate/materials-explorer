"""Only this module and the distant sky consume the resolved mood."""
import bpy
from math import radians
from mathutils import Vector as V
from library.environments.rig import _area
from .reading import BULB
from .workshop import section
from . import sky


def panel(name, at, target, size, power, rgb):
    vector=V(at)-V(target)
    return _area(name,V(target),vector.length,vector.normalized(),*size,
                 power/vector.length_squared,rgb=rgb)


def lamp(name, kind):
    data=bpy.data.lights.new(name,kind)
    obj=bpy.data.objects.new(name,data)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def build(m, job):
    rig=job['rig']
    with section('08 · Light'):
        s=bpy.context.scene
        world=s.world=bpy.data.worlds.new('Outside')
        world.use_nodes=True
        background=world.node_tree.nodes['Background'].inputs
        background['Color'].default_value=(*rig['sky']['background'],1)
        background['Strength'].default_value=rig['sky']['worldGain']
        image=sky.build(rig['sky'],job['width']<=960)
        sun=rig['sun']
        source=lamp('Day star','SUN')
        source.data.energy=sun['energy']
        source.data.specular_factor=sun['specular']
        # The sky already includes a luminous disc for glossy rays.
        source.visible_glossy=False
        source.data.angle=radians(sun['diameter'])
        source.data.use_temperature=True
        source.data.temperature=sun['kelvin'] or 6500
        source.rotation_euler=V(sun['direction']).to_track_quat('Z','Y').to_euler()
        for light in rig['panels']:
            panel(**light)
        for p in [(-1935,30,-3810),(-43,-99,-2620),(260,380,-2452)]:
            obj=lamp('Pilot light','POINT')
            obj.data.energy=rig['pilots']['power']
            obj.data.color=rig['pilots']['rgb']
            obj.data.shadow_soft_size=41
            obj.location=p
        book=rig['reading']
        m['bulb'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=book['emission']
        m['lining'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=book['emission']*.118
        panel('Reading lamp',BULB+V((-7,-18,0)),(277,0,85),(52,52),book['power'],book['rgb'])
    return image
