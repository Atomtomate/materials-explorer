"""An alternative side outlet in the rolled shoulder of the reader.

Keep the same metal profile. Small segments on the underside have opaline
insets instead of metal. They take a measured share of the ceramic source.
The original shoe, lamp location, guard and all projectors are unchanged.
"""
from math import atan2,pi
from .inventory.reader import P
from .paint import finish

PERCENT=.085
# Sectors increase around local Z, starting on +U. Small brass breaks
# remain between three short opal panels facing the planting.
SECTORS=(26,27,29,30,32,33)


def slots(owner):
    rows={}
    mesh=owner.data
    for f in mesh.polygons:
        if len(f.vertices)!=4 or f.normal.z>-.3:
            continue
        vs=[mesh.vertices[k].co-P for k in f.vertices]
        heights=[v.z for v in vs]
        if max(heights)>-.039 or min(heights)<-.062:
            continue
        rr=sorted(round(v.xy.length*1000,3) for v in vs)
        if rr!=[45.,45.,50.,50.]:
            continue
        d=f.center-P
        i=int((atan2(d.y,d.x)%(2*pi))*32/pi)
        assert i not in rows
        rows[i]=f
    assert len(rows)==64,len(rows)
    return rows


def build(s,info,shoe,active=True):
    obj=s.objects['T0 · Oil reader']
    flags=s['tideMood'] in ('dawn','night') and s['tidePilot']
    assert bool(flags)==bool(info['lit'])
    assert obj.lightgroup==s.objects['T0 · Fired mantle'].lightgroup
    rows=slots(obj)
    inds=[rows[i] for i in SECTORS]
    area=sum(f.area for f in inds)
    fraction=PERCENT if active else 0.
    share=shoe['before']*fraction
    assert 0.<area<.001 and 0.<=share<=.3*info['bareAreaStrength']
    glass=finish('Opaline petals',(.736,.51,.28),.276,coat=.41,colour=info['colour'])
    graph=glass.node_tree
    lamp=next(n for n in graph.nodes if n.type=='BSDF_PRINCIPLED')
    side=graph.nodes.new('ShaderNodeNewGeometry')
    gate=graph.nodes.new('ShaderNodeMath')
    gate.operation='MULTIPLY_ADD'
    gate.inputs[1].default_value=-share/area
    gate.inputs[2].default_value=share/area
    graph.links.new(side.outputs['Backfacing'],gate.inputs[0])
    graph.links.new(gate.outputs[0],lamp.inputs['Emission Strength'])
    side.location,gate.location=(-780,-468),(-531,-468)
    glass.cycles.emission_sampling='FRONT' if share else 'NONE'
    obj.data.materials.append(glass)
    for f in inds:
        f.material_index=len(obj.data.materials)-1
    obj.data.update()
    wick=s.objects['T0 · Fired mantle'].data.materials['T0 · Warm ceramic mantle']
    power=next(n for n in wick.node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength']
    power.default_value=(info['bareAreaStrength']-share)/info['mantleArea']
    info['strength']=power.default_value
    info['bareAreaStrength']=info['strength']*info['mantleArea']
    info['controlStrength']=info['bareAreaStrength']/info['controlArea']
    total=info['bareAreaStrength']+shoe['area']*shoe['power']+area*gate.inputs[2].default_value
    assert abs(total-shoe['before'])<1.e-6
    return dict(name=obj.name,area=area,sectors=SECTORS,lit=bool(share),power=gate.inputs[2].default_value,
                circuit='Pilot',fraction=fraction,bareAreaStrength=share,total=total)
