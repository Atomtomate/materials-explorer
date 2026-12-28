"""Test direct and reflected emission from two distant wicks in the same room.

Run on the source checkout from Studio, with the local cache configured.
    python -B -u -m scenes.qa.wicks NAME
    python -B -u -m scenes.qa.wicks NAME --reflector
    python -B -u -m scenes.qa.wicks NAME --flame
    python -B -u -m scenes.qa.wicks NAME --diffuse
This opens a trusted, locally generated midnight file with scripts disabled.
It never saves the altered .blend, changes the installed series or touches
the active camera. It uses the same ray fields as the production exposure.
"""
import json
import sys
import time
import bpy
from cycles_device import configure
from ..trial.evidence import measure
from .lab import open_study, fingerprint


def attenuator(scene):
    mat = bpy.data.materials['Beech oil flame']
    owners = sorted(o.name for o in scene.objects if any(m.material==mat for m in o.material_slots))
    assert owners==['Amber wick','Lantern wick'],owners
    tree = mat.node_tree
    strength = tree.nodes['Principled BSDF'].inputs['Emission Strength']
    base = float(strength.default_value)
    assert not strength.is_linked and base==26.
    path = tree.nodes.new('ShaderNodeLightPath')
    gain = tree.nodes.new('ShaderNodeMath')
    gain.operation = 'MULTIPLY_ADD'
    tree.links.new(path.outputs['Is Camera Ray'],gain.inputs[0])
    gain.inputs[2].default_value = base
    tree.links.new(gain.outputs[0],strength)
    # All other paths including the reflectors retain the initial strength.
    def adjust(stops):
        gain.inputs[1].default_value = base*(2.**(-stops)-1.)
        return base*2.**(-stops)
    return adjust


def facing(scene):
    # The visible wick and its images in the polished reflector travel
    # along different rays. Keep the primary emission at 3.25 throughout.
    from ..trial.pigment import Binder
    g=Binder(bpy.data.materials['Beech oil flame'])
    assert g.source('Emission Strength')==26.
    seen=g.node('LightPath').outputs['Is Camera Ray']
    reflected=g.node('Value')
    direct=g.node('Value')
    u,v,_=g.node('SeparateXYZ',g.node('TexCoord').outputs['Generated']).outputs
    # Rounded heel and a tapered tip on the existing lamp surface.
    y=g.linear(v,1.98,-.851)
    r=g.add(g.linear(u,2,-1),g.mul(g.math('SINE',g.mul(v,10)),.063))
    w=g.mul(r,g.linear(v,3.8,1.154))
    shape=g.add(g.mul(w,w),g.mul(y,y))
    core=g.linear(shape,-1.62,1.18,True)
    glow=g.linear(core,3.131,.119)
    image=g.add(g.mul(direct.outputs[0],glow),g.linear(direct.outputs[0],-3.25,3.25))
    power=g.add(g.mul(seen,image),g.mul(g.linear(seen,-1,1),reflected.outputs[0]))
    g.put('Emission Strength',power)
    def adjust(name):
        indirect = 3.25 if name=='all' else .244
        reflected.outputs[0].default_value = indirect
        direct.outputs[0].default_value = int(name=='core')
        return dict(peak=3.25,returning=indirect,taper=name=='core')
    return adjust


def flame(scene):
    # The core has the same emission in both tests. Do nearby sources
    # illuminate the surface of the glowing object itself? Do the brass
    # bars still catch light when that surface only emits?
    base = facing(scene)('core')
    mat = bpy.data.materials['Beech oil flame']
    tree = mat.node_tree
    bs = tree.nodes['Principled BSDF']
    lit = tree.nodes.new('ShaderNodeEmission')
    lit.inputs['Color'].default_value = bs.inputs['Emission Color'].default_value
    tree.links.new(bs.inputs['Emission Strength'].links[0].from_socket,lit.inputs['Strength'])
    tree.links.new(lit.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    source = bpy.data.lights['Bunk lantern']
    energy = float(source.energy)
    def adjust(name):
        source.energy = energy if name=='emit' else 0
        return dict(**base,emissionOnly=True,bunkLamp=float(source.energy))
    return adjust


def diffuse(scene):
    base = flame(scene)('emit')
    panel = next(o for o in scene.objects if o.type=='LIGHT' and o.data.name=='Bunk lantern')
    assert panel.visible_glossy
    panel.visible_glossy = False
    return lambda test: dict(**base,bunkGlossy=False)


def run(label,mode='wicks'):
    scene,source,record,root = open_study(label,'0000-on')
    scene.render.resolution_x = 1344
    scene.render.resolution_y = 756
    scene.cycles.samples = 20
    scene.render.threads = 6
    device = configure(scene,record['plan']['backend'])
    assert device['device']==record['pass']['device']
    series = {'wicks':(attenuator,(0,3,5)), 'reflector':(facing,('all','low','core')),
              'flame':(flame,('emit','without')), 'diffuse':(diffuse,('shield',))}
    method,tests = series[mode]
    adjust = method(scene)
    out = root/'research'/mode
    out.mkdir(parents=True,exist_ok=True)
    metadata = dict(inputSHA256=record['blendSHA256'],geometry=scene['roomSHA256'],
                    width=1344,height=756,samples=20,seed=23,device=device,trials=[])
    for stops in tests:
        image = out/('stops-%d.png'%stops if mode=='wicks' else str(stops)+'.png')
        scene.render.filepath = str(image)
        power = adjust(stops)
        start = time.monotonic()
        result = bpy.ops.render.render(write_still=True)
        assert 'FINISHED' in result
        trial = dict(stops=stops,cameraEmission=power,sha256=fingerprint(image),
                     elapsed=round(time.monotonic()-start,3))
        metadata['trials'].append(trial)
        print('WICK',trial,flush=True)
    assert measure(scene)==record['pass']['fixed']
    assert fingerprint(source)==record['blendSHA256']
    (out/'wicks.json').write_text(json.dumps(metadata,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    run(sys.argv[1],sys.argv[2].removeprefix('--') if len(sys.argv)>2 else 'wicks')
