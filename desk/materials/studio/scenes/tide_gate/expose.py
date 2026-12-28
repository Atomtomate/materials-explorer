"""Launch from Studio with python -B -u -m scenes.tide_gate.expose DIR MOOD [MOOD…]."""
from argparse import ArgumentParser
import hashlib
from importlib import import_module
import json
from pathlib import Path
from time import monotonic

import bpy
from mathutils import Vector
from cycles_device import configure
from . import vault,fitting

ROOT = Path(__file__).parent
LIGHTS = ('Star','Pilot','Cabin','Buoys','Beam','Near','Far','Watch')
TOPICS = ('air','sky','water','glass','signal','fluids','dust')
FABRIC = ('city','ferry','cascade','port','frame','quay','gardens')
DEFAULTS = {'city':'Watch','ferry':'Cabin','signal':'Star','fluids':'Pilot'}
VIEWS = {
    # Location, point of interest, horizontal focal length in mm for a 36 mm gate.
    'inlet': ((0,-3.4,1.64),(0,15,1.8608),32.),
    'signal': ((0,-3.4,1.64),(-.98,-.25,1.88),43.),
    'hatch': ((-.5958717284,-1.2322293373,1.116),(-.8953148135,-.5053711401,1.008),80.),
    'shelf': ((-.601,1.467,2.369),(2.58,4.54,-.307),38.),
    'channel': ((0,-3.4,1.64),(32,103,7.33),116.),
    'departure': ((-1.10,3.49,2.35),(-2.919,-1.709,2.381),31.),
    'levels': ((-.355,-1.754,1.492),(-.735,-.445,1.385),77.),
}


def digest(file):
    return hashlib.sha256(file.read_bytes()).hexdigest()


def camera(s, view):
    location,target,lens = VIEWS[view]
    data = bpy.data.cameras.new('T0 · '+view)
    data.type,data.lens,data.sensor_fit,data.sensor_width = 'PERSP',lens,'HORIZONTAL',36
    data.clip_start,data.clip_end = .04,1200.
    cam = bpy.data.objects.new(data.name,data)
    cam.location = location
    cam.rotation_euler = (Vector(target)-Vector(location)).to_track_quat('-Z','Y').to_euler()
    s.collection.objects.link(cam)
    s.camera = cam


def signatures(s):
    return (s.camera.name, tuple(s.camera.location),tuple(s.camera.rotation_euler),s.camera.data.lens,
            s.world.name, s.render.engine, s.cycles.device, s.view_settings.exposure, s.cycles.samples,
            s.render.resolution_x,s.render.resolution_y,tuple(s['tide'+l] for l in LIGHTS))


def assemble(args, mood, pinned=None):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    c,r = s.cycles,s.render
    r.engine = 'CYCLES'
    device = configure(s,pinned['backend'] if pinned else None)
    if pinned and device['device'] != pinned['device']:
        raise RuntimeError('The comparison must use the same device throughout')
    s['tideMood'] = mood
    sources = LIGHTS if args.lamps == ['all'] else args.lamps
    for name in LIGHTS:
        s['tide'+name] = name in sources and mood in ('dawn','night')
    r.resolution_x,r.resolution_y,r.resolution_percentage = args.width,args.width*9//16,100
    r.image_settings.file_format = 'PNG'
    r.image_settings.color_mode,r.image_settings.color_depth = 'RGB','16'
    r.threads_mode,r.threads,r.compositor_device = 'FIXED',6,'CPU'
    c.seed,c.samples,c.use_adaptive_sampling,c.use_denoising = args.seed,args.samples,False,False
    c.denoiser,c.denoising_use_gpu = 'OPENIMAGEDENOISE',False
    c.max_bounces,c.diffuse_bounces,c.glossy_bounces,c.transmission_bounces = 17,3,6,14
    c.transparent_max_bounces,c.volume_bounces,c.volume_biased = 20,args.bounces,False
    c.sample_clamp_direct,c.sample_clamp_indirect = 0.,36.
    s.view_settings.view_transform = 'AgX'
    s.view_settings.look,s.view_settings.exposure = 'AgX - Medium High Contrast',getattr(args,'ev',0.)
    camera(s,args.view)
    record = dict(mood=mood,view=args.view,camera=VIEWS[args.view],lights={k:bool(s['tide'+k]) for k in LIGHTS},
                  device=device,version=bpy.app.version_string,size=[r.resolution_x,r.resolution_y],
                  seed=c.seed,samples=c.samples,volumeBounces=c.volume_bounces,exposure=s.view_settings.exposure,
                  clampIndirect=c.sample_clamp_indirect)
    craft = list(getattr(args,'craft',()))
    arm=[k for k in ('shortarm','bracket','longarm') if k in craft]
    if arm and (len(arm)>1 or 'reader' not in getattr(args,'fittings',()) or 'wick' not in craft):
        raise ValueError('A single lamp position needs the reader and mantle')
    if 'west' in craft and 'slivers' in craft:
        raise ValueError('Choose a single western opening')
    beam=[k for k in ('footlight','lowbeam','shaded') if k in craft]
    if beam and (len(beam)>1 or not arm):
        raise ValueError('Choose one lower aperture on a swinging lamp')
    petals=[k for k in ('petals','blindpetals') if k in craft]
    if petals and (len(petals)>1 or not beam):
        raise ValueError('Choose a single side aperture with the lower shoe')
    if set(craft).intersection(('fetch','gust')):
        if ('fetch' in craft and 'gust' in craft) or 'water' in args.control+args.without:
            raise ValueError('Choose a single wind over the moving sea')
    if 'indigo' in craft and 'flax' in craft:
        raise ValueError('Choose a single lining for the windbreak')
    board=[k for k in ('departure','boardoff') if k in craft]
    if board and (len(board)>1 or 'indigo' in craft or 'flax' in craft):
        raise ValueError('Choose a single fitting for the inner rail')
    foot=[k for k in ('cleatlight','cleatoff') if k in craft]
    if foot and (len(foot)>1 or 'cleat' not in getattr(args,'fittings',())):
        raise ValueError('Choose a single under-light on the fitted cleat')
    cabin=[k for k in ('windows','ports','boarding') if k in craft]
    if len(cabin)>1:
        raise ValueError('Choose a single cabin fitting')
    for candidate,depends in [('spring','spillway'),('launch','wake'),('roses','transit'),
                              ('windows','launch'),('ports','launch'),('boarding','launch'),('ridge','abutment'),('race','whitewater'),
                              ('tracery','turnwake'),('torrent','race'),('hinterland','ridge'),('alongwake','outboard'),('loggia','ridge'),
                              ('breakers','torrent'),('cataract','breakers'),('foils','tracery'),('sight','transit'),('belts','limb'),
                              ('outboard','foils'),('crossing','outboard'),('wetfoot','rain'),('seated','wetfoot'),('whipping','wetfoot'),('shell','causeway'),
                              ('whitewater','spring'),('turnwake','launch'),('abutment','hill')]:
        if candidate in craft and depends not in craft:
            raise ValueError(candidate+' needs '+depends)
    if getattr(args,'crop',None):
        left,top,right,bottom = args.crop
        w,h = r.resolution_x,r.resolution_y
        assert 0<=left<right<=w and 0<=top<bottom<=h
        r.use_border = r.use_crop_to_border = True
        r.border_min_x,r.border_max_x = left/w,right/w
        r.border_min_y,r.border_max_y = (h-bottom)/h,(h-top)/h
        record.update(fullSize=record['size'],clip=[left,top,right,bottom],size=[right-left,bottom-top])
    if 'cloudlight' in craft and 'thinlight' in craft:
        raise ValueError('Choose a single angular distribution for the western sky')
    openings=1. if 'cloudlight' in craft else .45 if 'thinlight' in craft else 0.
    record['natural'] = vault.build(s,high='high' in craft,west='west' in craft,openings=openings,
                                    slivers='slivers' in craft,azure='azure' in craft,
                                    dawn=getattr(args,'dawn_key',None),limb='belts' if 'belts' in craft else 'limb' in craft)
    groups = ('Natural',*LIGHTS) if args.groups else ()
    for group in groups:
        s.view_layers[0].lightgroups.add(name=group)
    if groups:
        s.world.lightgroup = 'Natural'
        bpy.data.objects[record['natural']['source']].lightgroup = 'Natural'
    common = signatures(s)
    result = {}
    if openings:
        record['natural']['cloudLight']=openings
    chosen = fitting.selected(args)
    details = getattr(args,'fittings',())
    if 'strand' in craft and 'causeway' in craft:
        raise ValueError('Choose a single dry landing')
    if set(craft).intersection(('strand','causeway')) and (chosen.get('water') not in ('turned','smalt')
                              or 'port' in args.without or 'water' in args.without
                              or 'staff' not in details):
        raise ValueError('The landing needs the turned stairs and the fitted staff')
    sector=[k for k in ('inspection','inspectionoff','inspectionlow') if k in craft]
    if sector and (len(sector)>1 or chosen.get('water')!='smalt'):
        raise ValueError('Choose a single service lamp on the registered indigo stair')
    record.update(fit=chosen,fittings=details,craft=craft)
    manifest = [Path(__file__),Path(vault.__file__),ROOT/'paint.py']
    paint = None
    for tag in (*TOPICS, *FABRIC):
        if tag in args.without:
            continue
        before = set(bpy.data.objects)
        module = import_module('.'+tag+('.module' if tag in TOPICS else ''),__package__)
        filepath = Path(module.__file__)
        manifest.append(filepath)
        start = monotonic()
        status = 'control' if tag in args.control else 'field'
        if tag in ('port','frame','quay','gardens'):
            from . import joinery
            manifest.append(Path(joinery.__file__))
            if paint is None:
                from .paint import palette
                paint = palette()
            extra = dict(water=result.get('water')) if tag=='gardens' else {}
            if tag=='quay' and 'rain' in craft:
                extra['rain'] = True
            if tag=='port' and 'transit' in craft:
                extra['carved'] = True
                extra['heralds'] = 'roses' in craft
                extra['sight'] = 'sight' in craft
            result[tag] = module.build(s,paint,status,**extra)
        elif tag=='ferry' and 'wake' in craft:
            result[tag] = module.build(s,status,broken=True,water=result.get('water'))
            if 'launch' in craft and status=='field':
                from . import launch
                result[tag]['launch'] = launch.replace(s,result.get('water'))
                assert result[tag]['launch']['lit']==s['tideCabin']
                if cabin==['boarding']:
                    from . import boarding
                    result[tag]['cabin']=boarding.build(s)
                elif cabin:
                    from . import cabin as lighting
                    result[tag]['cabin']=lighting.build(s,cabin[0])
                if 'turnwake' in craft:
                    from . import turnwake
                    result[tag]['turnwake']=turnwake.build(s,result.get('water'))
                    if 'tracery' in craft:
                        from . import tracery
                        result[tag]['tracery']=tracery.build(s,result.get('water'))
                        if 'foils' in craft:
                            from . import foils
                            result[tag]['foils']=foils.build(s,result.get('water'))
                            if 'outboard' in craft:
                                from . import outboard
                                dx,dy=(.36,1.45) if 'crossing' in craft else (.15,0.)
                                result[tag]['outboard']=outboard.build(s,result.get('water'),dx=dx,dy=dy)
                                assert result[tag]['outboard']['contacts']==4
                                if 'alongwake' in craft:
                                    from . import alongwake
                                    result[tag]['alongwake']=alongwake.build(s,result[tag]['outboard'])
        elif tag=='cascade' and 'spillway' in craft:
            result[tag] = module.build(s,status,spillway=True,water=result.get('water'))
            if 'spring' in craft and status=='field':
                from . import spring
                result[tag]['spring'] = spring.replace(s,result.get('water'))
                if 'whitewater' in craft:
                    from . import whitewater
                    result[tag]['whitewater']=whitewater.build(s,result.get('water'),crest='race' not in craft)
                    if 'race' in craft:
                        from . import race
                        result[tag]['race']=race.build(s,result.get('water'))
                        if 'torrent' in craft:
                            from . import torrent
                            result[tag]['torrent']=torrent.build(s,result.get('water'))
                            if 'breakers' in craft:
                                from . import breakers
                                result[tag]['breakers']=breakers.build(s,result.get('water'))
                                if 'cataract' in craft:
                                    from . import cataract
                                    result[tag]['cataract']=cataract.build(s,result.get('water'))
        elif tag in chosen:
            result[tag] = fitting.build(s,tag,chosen[tag])
        else:
            result[tag] = module.build(s,status)
        if tag=='dust':
            # Run the same shutter intervention on the assembled harbour.
            if getattr(args,'shut',False):
                s.objects[module.PREFIX+module.BLIND].location.z += .064
                result[tag]['shutter'] = 'closed'
            if getattr(args,'hide_fibres',False):
                fibres = s.objects[module.PREFIX+module.MOTES]
                fibres.hide_viewport = fibres.hide_render = True
                result[tag]['motes'] = 0
        assert s == bpy.context.scene and signatures(s)==common, 'Global change in '+tag
        added = set(bpy.data.objects)-before
        for obj in added:
            if groups:
                group = obj.get('tideCircuit',DEFAULTS.get(tag))
                if group:
                    obj.lightgroup = group
            if obj.type=='LIGHT' and mood=='day':
                assert not obj.data.energy, 'Day lamp '+obj.name
        print(tag, len(added),'objects',round(monotonic()-start,3),'s',flush=True)
    if 'spillway' in craft and 'cascade' in result and 'gardens' in result:
        if result['gardens'].get('coast'):
            from .spillway import terraces
            result['cascade']['terraces'] = terraces(s,paint)
    coating=set(craft).intersection(('pools','bareoak'))
    if coating:
        if len(coating)!=1 or 'quay' not in result or 'rain' not in craft:
            raise ValueError('Choose a single treatment for the planks with spray')
        from . import pools
        result['planks']=pools.build(s,dry='bareoak' in coating)
        assert signatures(s)==common
    dial=set(craft).intersection(('firstwatch','watchoff'))
    if dial:
        if len(dial)!=1 or 'city' not in result:
            raise ValueError('Choose a single clock state for the city')
        from . import horology
        clock=result['dial']=horology.build(s,'firstwatch' in dial)
        assert not clock['lit'] or (mood in ('dawn','night') and s['tideWatch'])
        assert signatures(s)==common
    if 'hill' in craft and 'city' in result and result['city'].get('state')!='control':
        from . import hill
        before=set(bpy.data.objects)
        result['hill']=hill.build(s)
        for obj in set(bpy.data.objects)-before:
            assert obj.type!='LIGHT'
            if groups:
                obj.lightgroup='Watch'
        assert signatures(s)==common
    if 'abutment' in craft and 'hill' in result:
        from . import abutment
        result['abutment']=abutment.build(s)
        if 'ridge' in craft:
            from . import ridgeline
            result['ridge']=ridgeline.build(s)
            if 'hinterland' in craft:
                from . import hinterland
                result['hinterland']=hinterland.build(s)
            if 'loggia' in craft:
                from . import loggia
                result['loggia']=loggia.build(s)
                assert result['loggia']['objects'] and result['loggia']['lights']==0
        assert signatures(s)==common
    if details:
        result['inventory'] = fitting.inventory(s,details)
        assert signatures(s)==common
    if 'moor' in craft:
        if 'port' not in result or 'buoys' not in details or 'water' not in result:
            raise ValueError('The outer berth needs the fitted markers and the measured inlet')
        from . import mooring
        result['mooring']=mooring.build(s,result['port'])
        assert len(result['mooring']['objects'])==1 and not result['mooring']['lights']
        assert signatures(s)==common
    if 'bow' in craft:
        from . import bow
        if 'meridians' not in details:
            raise ValueError('The right-hand bow requires both fitted meridians')
        result['bow']=bow.build(s,bearing=-1.10)
        assert not result['bow']['lights']
        assert signatures(s)==common
    if foot and 'quay' in result:
        from . import fairlead
        result['fairlead']=fairlead.build(s,active='cleatlight' in craft)
        assert not result['fairlead']['lit'] or s['tidePilot']
        assert signatures(s)==common
    if chosen.get('water') in ('turned','smalt') and 'port' in result:
        from . import stepfit
        result['port'].update(stepfit.staff(s,result['water'],'staff' in details))
        if 'strand' in craft:
            from . import strand
            result['strand']=strand.build(s,result['water'])
        if 'causeway' in craft:
            from . import causeway
            result['causeway']=causeway.build(s,result['water'],profile='shell' if 'shell' in craft else 'arc')
        assert signatures(s)==common
    if sector:
        from .water.lantern import visor
        state='control' if sector==['inspectionoff'] else 'field'
        intensity=8.5 if sector==['inspectionlow'] and mood=='dawn' else 68.
        light=result['inspection']=visor.build(s,state,budget=intensity)
        assert light['lit']==(state=='field' and bool(s['tideBuoys']) and mood in ('dawn','night'))
        assert light['lightgroup']=='Buoys' and not light['lights']
        assert light['lit']==(light['strength']>0.)
        assert signatures(s)==common
    if ('flax' in craft or 'indigo' in craft) and 'quay' in result:
        from . import windbreak
        result['screen']=windbreak.build(s,paint,dark='indigo' in craft)
    if board and 'quay' in result:
        from . import clockwork
        result['departure']=clockwork.build(s,paint,open='departure' in craft)
        assert not result['departure']['lit'] or s['tidePilot']
        assert signatures(s)==common
    if 'tied' in craft and not arm and 'quay' in result:
        from . import swing
        result['tiedVertices']=swing.tie_back(s,'middle')
    if 'wick' in craft and 'frame' in result:
        from . import wick
        result['wick'] = wick.build(s,paint)
        if arm:
            from . import swing
            stop={'shortarm':'short','bracket':'middle','longarm':'long'}[arm[0]]
            result['bracket']=swing.fit(s,paint,stop)
            if beam:
                from . import iris
                result['aperture']=iris.build(s,paint,result['wick'],beam[0])
                if petals:
                    from . import skirt
                    result['petals']=skirt.build(s,result['wick'],result['aperture'],active='petals' in craft)
        bpy.context.view_layer.update()
        lamp = s.objects['T0 · Oil reader']
        core = s.objects['T0 · Fired mantle']
        assert lamp.matrix_world==core.matrix_world and lamp.lightgroup==core.lightgroup
        assert result['wick']['lit']==s['tidePilot']
        if groups:
            from .inventory import mantle
            check = mantle.test(s,result['wick'])
            assert check['offsetMm']<.001 and check['outside']==0
            assert check['opalCrossings']==check['guardCrossings']==0
            result['wick']['seat'] = check
        assert signatures(s)==common
    if 'sockets' in craft:
        from . import retainers
        result['sockets'] = retainers.build(s,paint)
        result['sockets']['checks'] = retainers.inspect(s)
        assert signatures(s)==common
    if 'wetfoot' in craft:
        if 'quay' not in result or 'dust' not in result:
            raise ValueError('The turned oak surrounds the locker on the landing')
        from . import wetfoot
        result['wetfoot']=wetfoot.build(s)
        if 'seated' in craft:
            result['tail']=wetfoot.seat_tail(s)
        if 'whipping' in craft:
            result['end']=wetfoot.lay_end(s)
        assert signatures(s)==common
    if getattr(args,'focus',None):
        from . import focusing
        result['focusing'] = focusing.build(s,result['water'],record['natural'],args.focus,
                                            sub=args.sub,seed=args.flux_seed,
                                            spectrum=getattr(args,'spectrum','fine'))
        assert signatures(s)==common
    if set(craft).intersection(('fetch','gust')):
        from . import crossing
        state,=set(craft).intersection(crossing.PROFILES)
        result['openSea']=crossing.build(s,result['water'],state)
        assert signatures(s)==common
    if getattr(args,'analyser',None):
        from . import analyser
        result['analyser'] = analyser.build(s,result['water'],args.analyser)
        assert signatures(s)==common
    if getattr(args,'incident',None):
        from . import incident
        result['incident']=incident.build(s,record,result,args.incident,args.return_mode)
        assert signatures(s)==common
    if getattr(args,'water_bend',False):
        from . import bent
        result['bent']=bent.build(s,result['water'],args.focus)
        assert signatures(s)==common
    # Include any helpers imported by a drop-in in its source fingerprint.
    import sys
    for name,mod in list(sys.modules.items()):
        if name.startswith(__package__+'.') and getattr(mod,'__file__',None):
            filepath = Path(mod.__file__)
            if filepath.suffix == '.py' and ROOT in filepath.parents:
                manifest.append(filepath)
    bpy.context.view_layer.update()
    record.update(parts=result,objects=len(s.objects),materials=len(bpy.data.materials),
                  vertices=sum(len(m.vertices) for m in bpy.data.meshes),
                  faces=sum(len(m.polygons) for m in bpy.data.meshes),
                  source={p.relative_to(ROOT).as_posix():digest(p) for p in sorted(set(manifest))})
    record['lightgroups'] = groups
    print(mood,record['objects'],'objects',record['faces'],'base faces',flush=True)
    return s,record


def compositor(scene,dest,tag,groups,layers,linear=False):
    layer = scene.view_layers[0]
    layer.cycles.denoising_store_passes = True
    layer.update_render_passes()
    bpy.context.view_layer.update()
    g = bpy.data.node_groups.new('T0 · Reading and print','CompositorNodeTree')
    scene.compositing_node_group = g
    g.interface.new_socket(name='Image',in_out='OUTPUT',socket_type='NodeSocketColor')
    end = g.nodes.new('NodeGroupOutput')
    render = g.nodes.new('CompositorNodeRLayers')
    render.scene,render.layer = scene,layer.name
    layer.update_render_passes()
    bpy.context.view_layer.update()
    def raw(src, name, x, y):
        p = g.nodes.new('CompositorNodeOutputFile')
        p.directory,p.file_name,p.location = str(dest),name,(x,y)
        p.format.file_format = 'OPEN_EXR_MULTILAYER'
        p.format.color_depth,p.format.exr_codec = '32','NONE'
        p.file_output_items.new('RGBA','Linear')
        assert src.enabled, name
        g.links.new(src,p.inputs['Linear'])
    raw(render.outputs['Image'],tag,390,-225)
    for i,k in enumerate(groups):
        raw(render.outputs['Combined_'+k],tag+'-'+k,390+290*(i%4),-490-330*(i//4))
    clean = g.nodes.new('CompositorNodeDenoise')
    clean.location,end.location = (390,200),(680,200)
    for src,key in [('Image','Image'),('Denoising Albedo','Albedo'),('Denoising Normal','Normal')]:
        assert render.outputs[src].enabled
        g.links.new(render.outputs[src],clean.inputs[key])
    g.links.new(clean.outputs['Image'],end.inputs[0])
    if layers or linear:
        raw(clean.outputs['Image'],tag+'-print',676,-225)
    if layers:
        # Keep raw light measurements. Supply denoised linear layers separately
        # for the relighting preview, scaled to the original denoised total.
        for i,k in enumerate(groups):
            group = g.nodes.new('CompositorNodeDenoise')
            x,y = 1670+590*(i%3),220-378*(i//3)
            group.location = (x,y)
            for src,key in [('Combined_'+k,'Image'),('Denoising Albedo','Albedo'),
                            ('Denoising Normal','Normal')]:
                g.links.new(render.outputs[src],group.inputs[key])
            raw(group.outputs[0],tag+'-print-'+k,x+255,y)


def run(args,mood,pinned=None):
    dest = args.dest.resolve()
    dest.mkdir(exist_ok=True,parents=True)
    tag = mood+('-'+args.suffix if args.suffix else '')
    if not args.replace and any((dest/(tag+e)).exists() for e in ('.json','.png','.exr','.blend')):
        raise FileExistsError('Keep earlier evidence intact. Choose a new name or pass --replace')
    s,record = assemble(args,mood,pinned)
    if args.save:
        # Keep machine-specific file-output paths out of portable scenes.
        s.cycles.use_denoising = True
        blend=dest/(tag+'.blend')
        assert 'FINISHED' in bpy.ops.wm.save_as_mainfile(filepath=str(blend),compress=True)
        record['packed']=digest(blend)
        s.cycles.use_denoising = False
    linear=getattr(args,'linear_print',False)
    compositor(s,dest,tag,record['lightgroups'],args.layers,linear)
    if not args.check:
        s.render.filepath = str(dest/(tag+'.png'))
        t = monotonic()
        if 'FINISHED' not in bpy.ops.render.render(write_still=True):
            raise RuntimeError('Render cancelled')
        record['wallIncludingQueue'] = round(monotonic()-t,3)
        paths = [dest/(tag+'.png'),dest/(tag+'.exr')]
        paths.extend(dest/(tag+'-'+k+'.exr') for k in record['lightgroups'])
        if args.layers or linear:
            paths.append(dest/(tag+'-print.exr'))
        if args.layers:
            paths.extend(dest/(tag+'-print-'+k+'.exr') for k in record['lightgroups'])
        if 'clip' in record:
            import struct
            with paths[0].open('rb') as f:
                header=f.read(24)
            assert header[:8]==b'\x89PNG\r\n\x1a\n'
            assert list(struct.unpack('>II',header[16:24]))==record['size']
        record['files'] = {p.name:digest(p) for p in paths}
    (dest/(tag+'.json')).write_text(json.dumps(record,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    return record['device']


def main():
    p = ArgumentParser(description=__doc__)
    p.add_argument('dest',type=Path)
    p.add_argument('moods',nargs='+',choices=vault.KEY)
    p.add_argument('--width',type=int,default=1280)
    p.add_argument('--crop',nargs=4,type=int,metavar=('LEFT','TOP','RIGHT','BOTTOM'),
                   help='Pixel bounds inside the full frame. Right and bottom are exclusive.')
    p.add_argument('--samples',type=int,default=80)
    p.add_argument('--bounces',type=int,default=4,choices=range(16))
    p.add_argument('--seed',type=int,default=1827)
    p.add_argument('--suffix',default='')
    p.add_argument('--view',choices=VIEWS,default='inlet')
    p.add_argument('--dawn-key',type=float,nargs=2,metavar=('AZIMUTH','ELEVATION'),
                   help='Move the rising sun and its visible disc. Energy, colour and diameter stay fixed.')
    p.add_argument('--without',nargs='+',choices=(*TOPICS,*FABRIC),default=[])
    p.add_argument('--control',nargs='+',choices=(*TOPICS,*FABRIC),default=[])
    p.add_argument('--lamps',nargs='+',choices=('all','off',*LIGHTS),default=['all'])
    p.add_argument('--focus',choices=('ripple','focus','broad','short','chord'),
                   help='Surface waves, focusing, a flat Snell path-length adjustment or their combination')
    p.add_argument('--analyser',choices=('neutral','up','right','partial'),
                   help='First camera crossing only. Neutral, crossed axes or half strength.')
    p.add_argument('--water-bend',action='store_true',
                   help='Remove straight transparent shadow paths from the sea in the ripple control')
    p.add_argument('--incident',type=Path,help='Run the separate measured irradiance test on the upper stair surfaces')
    p.add_argument('--return-mode',choices=('native','blocked','mapped'),
                   help='Native sunlight, no direct sun, or diffuse return from a measured light map')
    p.add_argument('--sub',type=int,default=4,choices=range(1,10))
    p.add_argument('--flux-seed',type=int,default=609)
    p.add_argument('--groups',action='store_true')
    p.add_argument('--shut',action='store_true',help='Raise the bronze blind by 64 mm')
    p.add_argument('--hide-fibres',action='store_true',help='Keep fine suspension in the locker, omit resolved lint')
    p.add_argument('--ev',type=float,default=0.,help='Fixed print exposure for close-up studies')
    p.add_argument('--layers',action='store_true',help='Also denoise the separate linear light passes')
    p.add_argument('--linear-print',action='store_true',help='Keep a floating denoised master before display conversion')
    p.add_argument('--save',action='store_true')
    p.add_argument('--check',action='store_true')
    p.add_argument('--replace',action='store_true')
    from .bench import photons
    photons.spectrum(p)
    fitting.arguments(p)
    a = p.parse_args()
    if a.water_bend and (a.focus!='ripple' or a.analyser):
        p.error('Choose the bare ripple control when removing transparent shadows')
    if bool(a.incident)!=bool(a.return_mode) or a.incident and (a.focus!='ripple' or len(a.moods)!=1):
        p.error('Choose an incident study with a matched return mode, the ripple control and one time')
    if (a.focus or a.analyser) and 'water' in a.control+a.without:
        p.error('The optical trials need the moving water')
    if a.layers:
        if a.ev!=0:
            p.error('The light table uses a calibration made at 0 EV')
        a.groups = True
    if a.width%16 or a.width<320 or a.samples<1:
        p.error('Choose a multiple of 16 at least 320 pixels wide and a positive sample count')
    if a.suffix and not a.suffix.replace('-','').isalnum():
        p.error('Use letters, numbers or hyphens for the suffix')
    if len(a.lamps)>1 and set(a.lamps).intersection({'off','all'}):
        p.error('Choose all, off, or a list of light groups')
    selected = None
    for mood in a.moods:
        selected = run(a,mood,selected)


if __name__ == '__main__':
    main()
