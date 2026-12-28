"""An opt-in enclosed mantle for the reading light on the Pilot circuit.

The existing 108 mm opal head and workshop guard are preserved. Compare
equal bare emitting-area times radiance, before occlusion and glazing.
"""
from math import pi,cos,sin,tau
from mathutils import Vector

from .joinery import Hull,X,Y,Z,collection
from .paint import Nodes,finish


def glaze(m):
    """Thin opal sheet with direct and diffuse transmission. No radiance source."""
    g = Nodes(m)
    v,o = g.vec,g.op
    pt = g.add('NewGeometry','Outer globe',0)
    position = pt.outputs['Position']
    satin = g.noise(position,92.,3.2,.631,.256,'Flecks in opal')
    p = g.add('BsdfPrincipled')
    p.inputs['Base Color'].default_value = (.961,.916,.829,1.)
    p.inputs['Metallic'].default_value = 1.
    g.link(o('MULTIPLY_ADD',satin,.11,.041),p.inputs['Roughness'])
    # Two unresolved, equal-sided surfaces. One Fresnel probability for
    # either traversal of a thin sheet, neglecting absorption between faces.
    c = o('ABSOLUTE',v('DOT_PRODUCT',pt.outputs['Normal'],pt.outputs['Incoming']))
    f = o('MULTIPLY_ADD',o('POWER',o('SUBTRACT',1.,c,clamp=True),5.),.96,.04)
    reflect = o('DIVIDE',o('MULTIPLY',f,2.),o('ADD',f,1.))
    direct = g.add('BsdfTransparent')
    direct.inputs['Color'].default_value = (.975,.96,.936,1.)
    veil = g.add('BsdfTranslucent')
    veil.inputs['Color'].default_value = (.966,.887,.767,1.)
    chalk = g.add('BsdfDiffuse')
    chalk.inputs['Color'].default_value = (.784,.711,.603,1.)
    def mix(t,a,b):
        n = g.add('MixShader')
        g.link(t,n.inputs[0])
        g.link(a.outputs[0],n.inputs[1])
        g.link(b.outputs[0],n.inputs[2])
        return g.place(n)
    cloud = mix(.248,g.place(veil),g.place(chalk))
    body = mix(o('MULTIPLY_ADD',satin,.438,.206),g.place(direct),cloud)
    g.finish(mix(reflect,body,g.place(p)))


def build(scene,m):
    on = scene['tideMood'] in ('dawn','night') and scene['tidePilot']
    x,y,z = -.263,-.333,1.383
    P = Vector((x,y,z))
    m = m.copy()
    # Read the globe in the chosen workshop fitting. Its very slightly
    # polygonal area is the reference power, independent of the cage.
    src = scene.objects['T0 · Oil reader']
    glass = m['mantle']
    slot, = (i for i,mat in enumerate(src.data.materials) if mat==glass)
    old = sum(f.area for f in src.data.polygons if f.material_index==slot)
    full = 4*pi*.054**2
    assert .98*full<old<1.002*full
    g = glass.node_tree
    original = next(n for n in g.nodes if n.type=='BSDF_PRINCIPLED')
    light = original.inputs['Emission Strength'].default_value
    tint = tuple(original.inputs['Emission Color'].default_value)[:3]
    assert bool(light)==bool(on)
    glaze(glass)
    group = collection(scene,'Reading light')
    m['wick'] = finish('Warm ceramic mantle',(.78,.537,.266),.51,colour=tint)
    h = Hull(group,m,'Fired mantle',circuit='Pilot')
    h.lathe('wick',P,[(-.03,.011),(-.025,.018),(-.021,.025),(-.012,.03),
                   (-.004,.032),(.007,.0328),(.014,.0318),(.022,.0289),
                   (.028,.0236),(.033,.016),(.035,.008)],48)
    # The original holder has a flat lid 35 mm below the centre. The
    # workshop cup is hollow. Fit the passive ferrule to the actual stop
    # with a 0.1 mm allowance and leave the emitting surface unchanged.
    stops = [f.center.z for f in src.data.polygons if len(f.vertices)>16
             and f.normal.z>.99 and z-.047 < f.center.z < z-.031
             and (f.center-P).xy.length<.0005]
    foot = max(z-.046, max(stops,default=z-.047)+.0001)
    h.drum('seal',(x,y),foot,z-.026,.0111,24)
    h.drum('brass',(x,y),max(z-.042,foot+.0005),z-.029,.014,24,bevel=.00072)
    h.band('gold',P-Z*.031,.014,.0013,Z,40,8)
    h.band('iron',P+Z*.032,.017,.00065,Z,40,6)
    # A thin sprung keeper, with a triangular tie to the chimney shoulder.
    for i in range(3):
        q = cos(i*tau/3+.21)*X+sin(i*tau/3+.21)*Y
        h.pin('iron',P+.032*Z+.017*q,P+.048*Z+.002*q,.00062,6)
    h.drum('iron',(x,y),z+.046,z+.0536,.0032,16)
    core = h.finish()
    # P is in the reader's local frame, rotated and set back from the quay.
    # Keep the entire mantle and its supports inside that same opal globe.
    core.matrix_world = src.matrix_world.copy()
    core.lightgroup = src.lightgroup
    i, = (i for i,mat in enumerate(core.data.materials) if mat==m['wick'])
    area = sum(f.area for f in core.data.polygons if f.material_index==i)
    value = light*old/area
    n = next(n for n in m['wick'].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    n.inputs['Emission Strength'].default_value = value
    return dict(controlArea=old,controlStrength=light,mantleArea=area,strength=value,
                colour=tint,bareAreaStrength=area*value,lit=bool(on),circuit='Pilot',
                shell='Thin opal, mixed diffuse and straight transmission')
