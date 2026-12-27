"""One art-directed lighting pass on the same observatory. Coordinates in mm."""
import bpy
import sys
import json
from pathlib import Path
from copy import deepcopy
from math import sin, cos, pi, tau, radians
from random import Random
from mathutils import Matrix
from . import build, lighting, sky, pigment, air, almanac, binary, nook, lens
from unittest.mock import patch
from ..edition.render import replacements
from .workshop import V, UP, RIGHT, FRONT, tilt, many, rim, post, axial, wire, ball, box, section, emittance
from .reading import TEA, BULB
from .instrument import BASE

def orient(collection,anchor,angle,offset):
    xf=Matrix.Translation(V(anchor)+V(offset)) @ tilt(angle).to_4x4() @ Matrix.Translation(-V(anchor))
    for ob in bpy.data.collections[collection].objects:
        ob.matrix_world=xf @ ob.matrix_world

def staging(m):
    # Break the rigid frontality of the case. More air between shelf and ceiling.
    orient('06 · Books and plants',(61,0,-2810),29,(-157,-117,-15))
    for ob in bpy.data.collections['06 · Books and plants'].objects:
        if ob.name.startswith(('Ivy','Tendril','Planter','Rim')):
            ob.location.x-=32
            ob.location.y-=58
            ob.location.z+=104
    # Give the chair a visible side and expose the softly lit bed through the arches.
    group=bpy.data.collections['07 · Armchair']
    p=V((518,-735,-2041))
    transform=Matrix.Translation(p+V((-18,0,-38))) @ tilt(27).to_4x4() @ Matrix.Diagonal((.778,.9,.81,1)) @ Matrix.Translation(-p)
    for obj in group.objects:
        if not obj.name.startswith(('Table','Tray','Gilded edge','Reading pile')):
            obj.matrix_world=transform @ obj.matrix_world
        else:
            q=V((194,-735,-2051))
            table=Matrix.Translation(q+V((36,0,-227))) @ Matrix.Diagonal((.769,.958,.809,1)) @ Matrix.Translation(-q)
            obj.matrix_world=table @ obj.matrix_world
    with section('11 · Traveller’s trunk'):
        nook.trunk(m)
    # More polished daylight on fittings, dark handling marks on the winding posts.
    rng=Random(94)
    with section('09 · Traces of use'):
        pigment.lamplight(BULB)
        # The brass travelling bracket that protects the china.
        # Replace the stock transfer, retaining the original porcelain profile.
        for part in list(bpy.data.collections['03 · Writing table'].objects):
            if part.name.split('.')[0] in ('Blue transfer','Pattern border'):
                bpy.data.objects.remove(part,do_unlink=True)
        p=TEA
        nook.porcelain(m,p)
        for t in (19.8,25.4):
            rim('Tea tray rail',p+UP*t,UP,59.3,1.33,m['gold'])
        for a in (1.03,2.62,4.14,5.19):
            n=V((sin(a),0,cos(a)))
            q=p+58*n
            post('Porcelain stop',q+UP*21,q+UP*58,2.24,m['brass'])
            post('Bracket',p+n*44+UP*20,q+UP*22,2.35,m['olive'])
            ball('Porcelain stop finial',q+UP*58,4.12,m['gold'],16)
        rim('Tea tray rim',p+UP*38,UP,58,1.51,m['gold'])
        # Scraped lacquer on the steep shoulder. The direction follows the spin.
        paths=[]
        for _ in range(168):
            y=rng.choice([rng.uniform(43,70),rng.uniform(77,90),rng.uniform(87,92)])
            a=rng.uniform(-1.75,1.45)
            for i in range(rng.randint(1,8)):
                t=a+rng.uniform(-.067,.067)
                h=y+rng.uniform(-2.2,2.2)
                if h<=74:r=177-(h-36)*12/38
                elif h<=87:r=165-(h-74)*12/13
                else:r=153-(h-87)*21/6
                def s(v):return BASE+V((sin(t+v)*(r+.14),h,cos(t+v)*(r+.14)))
                w=rng.uniform(.002,.045)
                paths.append([(*s(0),.18),(*s(w*.37),rng.uniform(.22,1.21)),(*s(w),.05)])
        many('Glaze losses',paths,.54,m['olive'],False,1)
        # A few brass collets break the hard, uninterrupted side of the press.
        for i in range(45):
            a=tau*i/45
            n=V((sin(a),0,cos(a)))
            p=BASE+UP*25+n*179.45
            post('Collar rivet',p-n*1.6,p+n*1.94,1.76,m['gold'],.46,12)
    # A wider, lower footprint for the enamel. Both the type and the wear
    # are part of the same assembly. Keep the table plane and spindle fixed.
    xf=Matrix.Translation(BASE) @ Matrix.Diagonal((1.092,1,1.017,1)) @ Matrix.Translation(-BASE)
    for obj in bpy.data.collections['01 · Cobalt press'].objects:
        obj.matrix_world=xf @ obj.matrix_world
    for obj in bpy.data.collections['09 · Traces of use'].objects:
        if obj.name.startswith(('Glaze losses','Collar rivet')):
            obj.matrix_world=xf @ obj.matrix_world
    bpy.context.view_layer.update()

def tune(job):
    j=deepcopy(job)
    rig=j['rig']
    sky=rig['sky']
    d=sky['day']
    dusk=sky['after']
    r=next(l for l in rig['panels'] if l['name']=='East gallery')
    first=min(1.,(r['power']-4210000)/220000000)

    # The window and the small fires carry the image. Keep painted blue in shade.
    change={
      'Skylight':1.84,'West window':.39,'Linen return':.39,'Edge':.43,
      'Strip':.34,'Vault':.352,'Desk sky':.49,'Bedside':.16,'Books':.45,'Ring light':.94,'Rim':1.53}
    for l in rig['panels']:
        l['power']*=change.get(l['name'],1)
        if l['name']=='Desk sky':l['rgb']=[.27,.39,1]
        if l['name']=='Linen return':l['rgb']=[.41,.4,1]
        if l['name']=='Vault':l['rgb']=[.27,.36,1]
    # The slats on the east wall break warm grazing sunlight across the table.
    r['size']=[32,36]
    r['power']*=.084
    r['rgb']=[1,.418,.11]
    rig['sun']['energy']*=.634
    if sky['sunPixel']:
        sky['sunPixel'][0]-=22
        sky['sunPixel'][1]+=84
    sky['strength']*=.967+.037*first
    rig['reading']['rgb']=[1,.571,.214]
    rig['reading']['power']*=1.427
    rig['reading']['emission']*=.409
    rig['pilots']['power']*=.842
    rig['pilots']['rgb']=[1,.338,.065]
    # Let the reflected moonlight emerge gradually, including the last
    # half-hour when the solar contribution becomes microscopic.
    for l in rig['panels']:
        if l['name'] in ('Books','Vault','Desk sky','Ring light'):
            l['power']*=1+.614*(1-d)**5
    return j,first,d,dusk

def direct(m,job):
    scene=bpy.context.scene
    j,first,d,dusk=tune(job)
    pigment.paint(m,j,first,d,dusk)
    with patch.object(sky,'strip',air.strip):
        horizon=lighting.build(m,j)
    pigment.wake_lamp(j['rig']['reading'])
    # Amber pool against the books with a jewel of reflected light on metal.
    pilots=[o for o in scene.objects if o.name.startswith('Pilot light')]
    for o in pilots:
        if o.location.z<-3300:
            o.location=(-2041,-67,-3970)
        else:
            o.location=tilt(29)@(o.location-V((61,0,-2810)))+V((-96,-117,-2825))
    # Brass picks up a long, bright vertical sliver of the east window.
    with section('10 · Raking light'):
        lighting.panel('Warm door',(450,453,-540),(-292,215,42),(54,780),
                      708000+4670000*first,(1,.46,.126))
        lighting.panel('Lower edge',(-735,88,629),(-315,202,-42),(940,19),
                      385000+709000*first,(1,.421,.117))
        lighting.panel('Glancing light',(-20,867,-997),(-277,84,-10),(1130,180),
                      215000+1680000*d,(1,.508,.206))
        lighting.panel('Blue corner',(-328,508,448),(-314,198,16),(324,517),
                      183000+813000*d,(.18,.346,1.))
        lighting.panel('Edge of leaves',(477,1084,-3218),(-210,552,-2630),(136,421),
                      169000+1840000*first,(1,.59,.19))
        lighting.panel('Leaf edge',(-265,780,-2330),(-388,639,-2781),(560,140),
                       110000+710000*first,(1,.79,.331))
        lighting.panel('Book glimmer',(-16,378,-2196),(-131,82,-2791),(141,167),
                       75000+850000*first,(1,.53,.246))
        lighting.panel('Chair rim',(874,428,-2452),(464,-136,-2047),(117,217),
                       731000+1790000*first,(1,.426,.165))
        lighting.panel('Chair sky',(677,561,-1042),(388,-89,-2305),(640,354),
                       1865000+1130000*d,(.447,.548,1))
        lighting.panel('Leather piping',(992,314,-1882),(517,-216,-2163),(106,337),
                       721000+1830000*first,(.363,.588,1.))
        lighting.panel('Left silk',(-1802,256,-3392),(-1748,-229,-3161),(228,133),
                       192000+366000*first,(1.,.51,.263))
        lighting.panel('Pin light',(-544,560,-580),(-315,202,-42),(471,21),
                       757000+1424000*first,(1,.557,.24))
        lighting.panel('Sconce',(-2136,-38,-3851),(-2310,-284,-4049),(206,324),
                       311000+114000*first,(1,.448,.138))
        lighting.panel('Lamp return',(521,121,-52),(234,27,84),(82,48),
                       46000 if j['rig']['reading']['on'] else 0,(1,.367,.066))
        key=lighting.lamp('Eastern slats','SUN')
        key.data.energy=first*6.28+d*1.694
        key.data.color=(1,.553,.211)
        key.data.angle=radians(.73)
        key.rotation_euler=V((1,.365,-.553)).to_track_quat('Z','Y').to_euler()
        lamp=lighting.lamp('Niche','POINT')
        lamp.location=(288,149,-2617)
        lamp.data.color=(1,.37,.056)
        lamp.data.energy=267900+206000*first
        lamp.data.shadow_soft_size=44
    # Record the realized lights, including the fill from the lamp, alongside
    # the nominal clock. A comparison can then account for every light.
    bpy.context.view_layer.update()
    realized={}
    for o in sorted(scene.objects,key=lambda o:o.name):
        if o.type!='LIGHT':continue
        realized[o.data.name]=dict(kind=o.data.type,power=o.data.energy,
                           colour=list(o.data.color),position=list(o.location),
                           orientationWXYZ=list(o.matrix_world.to_quaternion()))
        if o.data.type=='AREA':
            realized[o.data.name]['size']=[o.data.size,o.data.size_y]
        if o.data.type=='POINT':
            realized[o.data.name]['radius']=o.data.shadow_soft_size
        if o.data.type=='SUN':
            realized[o.data.name]['angle']=o.data.angle
            if o.data.use_temperature:
                realized[o.data.name]['temperature']=o.data.temperature
    for label in ('Reading lamp','Lamp return'):
        j['rig']['reading'].setdefault('lights',{})[label]=realized.pop(label)
    j['rig']['ambientLights']=realized
    scene.view_settings.exposure=1
    scene.view_settings.look='AgX - Medium High Contrast'
    for b in scene.compositing_node_group.nodes:
        if b.bl_idname=='CompositorNodeGlare':
            b.inputs['Threshold'].default_value=1.449
            b.inputs['Strength'].default_value=.508
            b.inputs['Size'].default_value=.733
    return horizon,j['rig']

def painting_passes(scene,path):
    # Output shader normals and depth as linear float layers in native EXR.
    # No painting or image is read. These passes keep marks on one surface.
    scene.view_layers[0].use_pass_normal=True
    scene.view_layers[0].use_pass_z=True
    graph=scene.compositing_node_group
    node=next(o for o in graph.nodes if o.bl_idname=='CompositorNodeRLayers')
    target=graph.nodes.new('CompositorNodeOutputFile')
    target.directory=str(path.parent)
    target.file_name=path.stem+'-surfaces'
    target.format.file_format='OPEN_EXR_MULTILAYER'
    target.format.color_depth='32'
    target.format.exr_codec='NONE'
    for name,kind in [('Depth','FLOAT'),('Normal','VECTOR')]:
        target.file_output_items.new(kind,name)
        graph.links.new(node.outputs[name],target.inputs[name])
    return target


def assemble(job):
    # A studio freeze creates a private copy of just these two object studies
    # and their font. Never import later edits during a long model build.
    import scenes.studies as studies
    folder=Path(job['subjects']).resolve()
    assert folder.is_relative_to(Path(job['stage']).resolve().parent)
    assert folder.parts[-5:]==('desk','materials','studio','scenes','studies')
    studies.__path__=[str(folder)]
    def with_throw(m):
        existing=set(bpy.context.scene.collection.objects)
        seating(m)
        # The trial builds a second, fuller travel rug directly over this
        # chair. Remove just the simple one generated by the stock builder.
        for obj in list(bpy.context.scene.collection.objects):
            if obj not in existing and obj.name.split('.')[0] in ('Throw','Fringe','Embroidery','Braid'):
                bpy.data.objects.remove(obj,do_unlink=True)
        nook.shawl(m)
    seating=build.room.chair
    with patch.object(build.instrument,'tape',almanac.tape), \
         patch.object(build.instrument,'mount',binary.mount), \
         patch.object(build.reading,'optics',lens.optics), \
         patch.object(build.room,'plant',nook.ivy), \
         patch.object(build.room,'alcove',nook.alcove), \
         patch.object(build.room,'chair',with_throw), replacements(
            ['reading-lamp','atlas'],build) as defaults:
        scene,m=build.prepare(job)
    for key in ('atlas','reading_lamp'):
        module=sys.modules['scenes.studies.'+key+'.study']
        assert Path(module.__file__).resolve().is_relative_to(folder)
    staging(m)
    pigment.wake_lamp({'on':False})
    bpy.context.view_layer.update()
    return scene,m,defaults


def device(scene,job):
    scene.render.resolution_x=job['width']
    scene.render.resolution_y=job['width']*9//16
    scene.cycles.samples=job['samples']
    scene.cycles.device='CPU'
    scene.render.threads=job.get('threads',3)
    backend=job.get('backend','CPU')
    if backend!='CPU':
        prefs=bpy.context.preferences.addons['cycles'].preferences
        prefs.compute_device_type=backend
        options=prefs.get_devices_for_type(backend)
        device=next(d for d in options if d.type==backend)
        for option in options:
            option.use=option==device
        assert prefs.has_active_device()
        scene.cycles.device='GPU'
    scene.cycles.denoiser='OPENIMAGEDENOISE'
    scene.cycles.denoising_use_gpu=False
    scene.render.compositor_device='CPU'
    return device.name if backend!='CPU' else 'CPU'


def run(job):
    from . import stage
    if job.get('stage') and not job.get('freeze'):
        scene,m,defaults=stage.reopen(job)
    else:
        scene,m,defaults=assemble(job)
    report={'renderer':bpy.app.version_string,'buildHash':bpy.app.build_hash.decode(),
            'studyDefaults':defaults}
    if job.get('freeze'):
        fixed=build.evidence.measure(scene)
        report['packed']=stage.freeze(scene,m,defaults,job,fixed)
        report['fixed']=fixed
        return report
    report['device']=device(scene,job)
    image,rig=direct(m,job)
    report['rig']=rig
    bpy.context.view_layer.update()
    fixed=report['fixed']=build.evidence.measure(scene)
    if job.get('stage'):
        assert fixed==json.loads(scene['physicalRoom']),'The light moved an object or the camera'
    out=Path(job['output']).resolve()
    scene.render.filepath=str(out)
    node=None
    if job.get('surfaces',True):
        node=painting_passes(scene,out)
    bpy.ops.render.render(write_still=True)
    if job.get('blend'):
        from .editable import save
        if node:scene.compositing_node_group.nodes.remove(node)
        report['packed']=save(scene,image,{**job,'rig':rig},fixed)
    return report


if __name__=='__main__':
    data=json.load(sys.stdin)
    for entry in data if isinstance(data,list) else [data]:
        result=run(entry)
        if 'evidence' in entry:
            Path(entry['evidence']).write_text(json.dumps(result,allow_nan=False),encoding='utf-8')
        print('ATELIER '+json.dumps(result,allow_nan=False),flush=True)
