"""Laboratory controls for hatch-3, kept out of the public component."""
import bpy

from . import trace


def black():
    m = bpy.data.materials.new('T5 · Absorbing control')
    m.use_nodes = True
    g = m.node_tree
    g.nodes.clear()
    ink = g.nodes.new('ShaderNodeBsdfDiffuse')
    ink.inputs['Color'].default_value = (0,0,0,1)
    g.links.new(ink.outputs[0],g.nodes.new('ShaderNodeOutputMaterial').inputs[0])
    return m


def marks(scene):
    # The control places two nonemissive, matte black 96-gons 50 µm off the
    # scale. A change at these pixels must survive transmission through the shell.
    ref = scene.objects[trace.IVORY]
    camera = trace.Sensor(scene)
    ink = black()
    for name,p in trace.POINTS.items():
        mesh = bpy.data.meshes.new('T5 · Absorber '+name)
        pts = camera.spot(p)
        mesh.from_pydata(pts,[],[list(range(len(pts)))])
        mesh.materials.append(ink)
        ob = bpy.data.objects.new(mesh.name,mesh)
        ob.matrix_world = ref.matrix_world.copy()
        scene.collection.objects.link(ob)
    return dict(absorberDepthMm=120.95,targets=trace.POINTS)


def absorb(scene):
    mat = black()
    changed = {}
    for key in (trace.RIM,trace.POLES,'Signal · Tensioners',trace.COLLAR,trace.HOOPS):
        mesh = scene.objects[key].data
        for i,m in enumerate(mesh.materials):
            if any(f in m.name for f in ('Fire gilt','Burnished edges','Cast brass','Copper','copper')):
                changed.setdefault(key,[]).append(m.name)
                mesh.materials[i] = mat
    assert len(changed)==5
    return dict(absorbers=changed)


def apply(scene,cut,mode,change):
    from .. import prism
    rose = scene.objects[trace.ROSE]
    result = {}
    if cut=='dim':
        for m in rose.data.materials:
            m.node_tree.nodes.get('Principled BSDF').inputs['Emission Strength'].default_value *= .33
        result.update(dim=.33)
    if cut=='prism':
        result.update(prism._apply(rose,mode=='on'))
    if cut=='paint':
        prism._repaint(rose,mode=='on')
        result.update(repaint=True)
    if change==['ink']:
        result.update(marks(scene))
    if change==['metal']:
        result.update(absorb(scene))
    bpy.context.view_layer.update()
    return result
