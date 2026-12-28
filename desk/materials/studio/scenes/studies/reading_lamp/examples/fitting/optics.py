"""An inside-frosted globe and a firing under the rolled return."""
from library.trial.window import Finish
from scenes.studies.reading_lamp.surfaces import _distance


def linked(g,source):
    bs = source.node_tree.nodes['Principled BSDF']
    g.put('Emission Color',tuple(bs.inputs['Emission Color'].default_value))
    g.material.cycles.emission_sampling=source.cycles.emission_sampling
    socket = g.bs.inputs['Emission Strength']
    driver = socket.driver_add('default_value').driver
    driver.type = 'AVERAGE'
    var=driver.variables.new()
    var.type='SINGLE_PROP'
    var.name='dimmer'
    link=var.targets[0]
    link.id_type='MATERIAL'
    link.id=source
    link.data_path='node_tree.'+bs.inputs['Emission Strength'].path_from_id('default_value')
    return g.material


def milk(host,kind):
    # Approximate the etched interior and the glossy blown outside with
    # the two lobes of a single surface. The emitter behind it stays live.
    g=Finish('Opal glass · inner frost')
    bloom=g.noise(4.5,2.1,distortion=.24)
    frost=g.noise(.16,2)
    furnace=g.grain((1.31,1.31,4.24),1.81,.16)
    g.relief(g.add(frost,g.mul(bloom,.44)),.036,.48)
    tone=g.mix(bloom,(.55,.61,.66,1),(.81,.88,.94,1))
    g.finish(tone,g.linear(frost,.19,.41),0,1)
    g.put('Specular IOR Level',.07)
    g.put('Coat Roughness',g.linear(furnace,.067,.041))
    g.put('Coat IOR',1.51)
    outer=g.node('Bump',.54,.008)
    g.wire(outer.inputs['Height'],g.add(g.mul(bloom,.79),furnace))
    g.put('Coat Normal',outer.outputs[0])
    if kind=='clear':
        g.put('Transmission Weight',.16)
    if kind=='etched':
        g.put('Transmission Weight',.035)
        g.put('Coat Roughness',g.linear(furnace,.080,.086))
    return linked(g,host)


def fired(host,restrained=False):
    g=Finish('Cream vitreous · pressed white')
    z=g.dot(g.object,(0,0,1))
    bath=g.noise(4.4,2.8,distortion=.24)
    dust=g.noise(.169,2)
    ripple=g.noise(.534,2.2)
    seam=_distance(g,z,-6.78,.46) if restrained else _distance(g,z,-6.15,.85)
    ash=g.mul(seam,g.cut(g.add(ripple,g.mul(dust,.6)),.68,6.1))
    edge=g.linear(g.add(g.mul(seam,.38),ash),.32 if restrained else 1,0,True)
    porcelain=g.mix(bath,(.535,.531,.512,1),(.76,.754,.704,1))
    if restrained:
        porcelain=g.mix(bath,(.442,.38,.273,1),(.667,.583,.458,1))
    base=g.mix(edge,porcelain,(.122,.053,.025,1))
    g.relief(g.add(g.mul(dust,.54),ripple),.020,.38)
    g.finish(base,g.linear(bath,.183,.251),0,g.linear(edge,-.54,.64))
    g.put('Specular IOR Level',.20)
    g.put('Coat IOR',1.53)
    cover=g.node('Bump',.64,.033)
    g.wire(cover.inputs['Height'],g.add(g.mul(ripple,.67),g.add(g.mul(dust,.21),g.mul(bath,.79))))
    g.put('Coat Normal',cover.outputs[0])
    g.put('Coat Roughness',g.add(g.linear(ripple,.125,.116),g.mul(edge,.23)))
    return linked(g,host)


def glass(parts,kind='etched'):
    host=parts['bulb'].active_material
    material=milk(host,kind)
    parts['bulb'].material_slots[1].material=material
    # Continue the white envelope onto the neck and into the socket. It
    # previously changed colour abruptly above the globe latitude.
    parts['globe.neck'].material_slots[0].material=material


def white(parts,restrained=False):
    shade=parts['shade']
    old,=[slot for slot in shade.material_slots if 'Cream vitreous' in slot.material.name]
    src=old.material.node_tree.animation_data.drivers[0].driver.variables[0].targets[0].id
    old.material=fired(src,restrained)


def cover(parts):
    """Keep the original host material on the clamped annulus. Fire the
    lining up to its edge and into the trough behind the safety roll."""
    import numpy as np
    shade=parts['shade']
    new,=[i for i,s in enumerate(shade.material_slots) if 'Cream vitreous' in s.material.name]
    layer=shade.material_slots[new].material
    host=layer.node_tree.animation_data.drivers[0].driver.variables[0].targets[0].id
    raw,=[i for i,s in enumerate(shade.material_slots) if s.material==host]
    mesh=shade.data.copy()
    shade.data=mesh
    rows=np.empty(len(mesh.polygons),dtype=np.int32)
    xyz=np.empty((len(rows),3),dtype='f')
    mesh.polygons.foreach_get('material_index',rows)
    mesh.polygons.foreach_get('center',xyz.ravel())
    radial=np.linalg.norm(xyz[:,:2],axis=1)
    swap=(rows==raw) & (radial>15.18)
    assert np.any(swap) and np.any((rows==raw) & (~swap))
    rows[swap]=new
    mesh.polygons.foreach_set('material_index',rows)
    mesh.update()
