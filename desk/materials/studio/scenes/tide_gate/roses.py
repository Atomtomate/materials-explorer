"""An opt-in luminous wind rose on each side of the water gate.

Existing enamel faces are the exits of the two guide lights. Only those
faces and the central pupils change. This is a radiance boundary condition,
not a calculation of the lamps or the path through the backing.
"""
from .port import live

# Keep one gilded edge dark enough to separate the needles at a distance.
TINT={
    'pearl':('Long side',1.31,(1.,.559,.104)),
    'gold leaf':('Short side',.41,(1.,.297,.023)),
    'gold':('Pupil',6.9,(1.,.731,.215))
}


def plates(s,m):
    active=live(s,'Beam')
    outputs={}
    for name,(label,diode,colour) in TINT.items():
        mat=m[name].copy()
        mat.name='T0 · Compass · '+label
        tree=mat.node_tree
        core,=(n for n in tree.nodes if n.type=='BSDF_PRINCIPLED')
        power=core.inputs['Emission Strength']
        assert not power.is_linked and power.default_value==0
        core.inputs['Emission Color'].default_value=(*colour,1.)
        geo=tree.nodes.new('ShaderNodeNewGeometry')
        side=tree.nodes.new('ShaderNodeMath')
        side.operation='MULTIPLY_ADD'
        tree.links.new(geo.outputs['Backfacing'],side.inputs[0])
        value=diode if active else 0.
        side.inputs[1].default_value=-value
        side.inputs[2].default_value=value
        geo.location,side.location=(core.location.x-505,-904),(core.location.x-250,-879)
        tree.links.new(side.outputs[0],power)
        side.label='Outside of the enamel'
        m['rose '+name]=mat
        outputs[mat.name]=value
    return outputs


def audit(owner,outputs):
    counts={k:0 for k in outputs}
    areas={k:0. for k in outputs}
    power=0.
    materials=owner.data.materials
    for face in owner.data.polygons:
        name=materials[face.material_index].name
        if name in outputs:
            counts[name]+=1
            if 'Pupil' not in name:
                assert face.normal.y<-.4
            areas[name]+=face.area
            power+=face.area*outputs[name]
    assert list(counts.values())==[16,16,196],counts
    assert owner['tideCircuit']=='Beam'
    return dict(circuit='Beam',strength=outputs,area=areas,sourceIndex=power,
                exitFaces=counts,lit=power>0.)
