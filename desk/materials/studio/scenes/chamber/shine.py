"""Light entering the vault, two oil lamps and the switched reading lamp."""
from math import radians
from unittest.mock import patch
import bpy
from ..trial import atelier, lighting, sky, pigment
from ..trial.workshop import V, section
from . import finish, horizon, optic, atlas, bay


def daylight(job):
    j,first,d,red=atelier.tune(job)
    rig=j['rig']
    sky=rig['sky']
    h=sky['haze']
    sky['raking']=first
    sky['traverse']=max(-1,min(1,(rig['sun']['azimuth']-15)/68))
    if sky['sunPixel']:
        sky['sunPixel'][0]-=27
        sky['sunPixel'][1]+=34
    sky['strength']*=1.031+.136*first
    sky['worldGain']*=.81+1.23*(1-h)**2
    rig['sun']['energy']*=1.21
    rig['sun']['diameter']=.931
    changes={'Vault':1.32,'Desk sky':1.24,'Skylight':1.17,'Linen return':1.14,
             'Books':1.19,'Edge':.82,'West window':.81,'East gallery':.21,
             'Strip':.71,'Ring light':.89,'Bedside':.52,'Rim':.86}
    for l in rig['panels']:
        l['power']*=changes.get(l['name'],1)
        if l['name']=='Desk sky':
            l['rgb']=[.283,.404,1]
        if l['name']=='Linen return':
            l['rgb']=[.263,.379,1]
        if l['name']=='East gallery':
            l['rgb']=[1,.507,.169]
    rig['reading']['emission']*=.757
    rig['reading']['power']*=2.219
    rig['reading']['rgb']=[1,.557,.284]
    rig['pilots']['power']*=.64
    return j,first,d,h,red


def point(name,p,power,rgb,radius):
    source=lighting.lamp(name,'POINT')
    source.location=p
    source.data.energy=power
    source.data.shadow_soft_size=radius
    source.data.color=rgb
    return source


def inventory(scene,rig):
    bpy.context.view_layer.update()
    readings={}
    for o in sorted(scene.objects,key=lambda o:o.name):
        if o.type!='LIGHT':
            continue
        data=o.data
        item=readings[data.name]=dict(kind=data.type,power=data.energy,colour=list(data.color),
                  position=list(o.location),orientationWXYZ=list(o.matrix_world.to_quaternion()),
                  glossy=bool(o.visible_glossy))
        if (group:=o.light_linking.receiver_collection):
            item['receivers']=group.name
        if data.type=='AREA':
            item['size']=[data.size,data.size_y]
        if data.type=='POINT':
            item['radius']=data.shadow_soft_size
        if data.type=='SUN':
            item['angle']=data.angle
            if data.use_temperature:
                item['temperature']=data.temperature
    rig['reading']['lights']={name:readings.pop(name) for name in ('Reading lamp','Lamp return','Light on the table rim')}
    rig['ambientLights']=readings


def receiver(scene,name,objects):
    group=bpy.data.collections.new(name)
    scene.collection.children.link(group)
    for o in objects:
        group.objects.link(o)
    assert len(group.objects)
    return group


def shutters(scene,rig,first,d):
    # The front of the desk sees a bank of louvres along the return.
    # Link this light to the lacquer. This allows its raking reflections to
    # read across the wood without washing out the vellum. The atlas and
    # press are still in the path of the rays, and cast actual shadows.
    def beam(name,direction,power,rgb,aperture,targets=None):
        light=lighting.lamp(name,'SUN')
        light.data.energy=power
        light.data.angle=radians(aperture)
        light.data.color=rgb
        light.rotation_euler=V(direction).to_track_quat('Z','Y').to_euler()
        light.visible_glossy=False
        if targets:
            light.light_linking.receiver_collection=targets
        return light

    t=rig['sky']['traverse']
    east=bay.EAST+V((0,.027*t,-.056*t))
    fan=bay.FAN+V((.022*t,.0041*t,0))
    high=bay.HIGH+V((-.073*t,.047*t,0))
    beam('Eastern slats',east,first*31.7+d*1.78,(1,.47,.147),.324)
    beam('Clerestory',high,first*23.4+d*1.16,(1,.478,.139),.329)
    beam('Solar fan',fan,first*27.3+d*1.581,(1,.429,.117),.196)

    case=receiver(scene,'Light in the gallery',[o for o in scene.objects if o.type in ('MESH','CURVE')
            and any(c.name.startswith(('06 ·','13 ·','18 ·')) for c in o.users_collection)])
    beam('Sun on the bookcase',(.637-.048*t,.816+.038*t,1.64),first*34.7,(1,.455,.161),.22,case)
    table=receiver(scene,'Lacquer in sunlight',[o for o in scene.objects if o.name.split('.')[0] in
                   ('Walnut writing surface','Wear along the grain','Board joint','Joint shine')])
    level=first**1.528
    color=(1,.481,.105)
    beam('Sun on table',fan,221*level,color,.173,table)
    beam('Raking light',(1,.59+.043*t,-.143+.034*t),196*level,color,.156,table)
    beam('Edge of table',east,74*level,color,.169,table)

    # After the sun goes behind the observer it falls outside the sky card.
    # Trace the absent disk in the cut window. The daylight rig handles
    # diffuse transport, shadows and the rest of the polished surfaces.
    sun=rig['sun']
    direction=V(sun['direction'])
    aperture=receiver(scene,'The flint sight',[bpy.data.objects['SG · globe.shell']])
    key=beam('West sun on the glass',direction,max(0,direction.z)*sun['energy']*.0082,
             (1.,.876,.231),.779,aperture)
    key.data.use_temperature=True
    key.data.temperature=sun['kelvin'] or 6500
    key.visible_diffuse=False
    key.visible_glossy=True


def expose(scene,m,job):
    j,first,d,h,red=daylight(job)
    rig=j['rig']
    finish.paint(m,first,d,h,red)
    optic.reveal(m,first,d)
    atlas.wash()
    with patch.object(sky,'strip',horizon.strip):
        distant=lighting.build(m,j)
    pigment.wake_lamp(rig['reading'])
    # Two pilot lights share the west lantern and the bookcase, the third
    # sits behind the amber globe. Light the alcove from within the passage.
    pilots=sorted([o for o in scene.objects if o.name.startswith('Pilot light')],key=lambda o:o.name)
    for o,p in zip(pilots,[(-2161,-80,-4003),(-71,7,-2519),(197,278,-2766)]):
        o.location=p
    pilots[0].data.energy=86000+27700*h
    pilots[1].data.energy=114000-37900*d
    pilots[2].data.energy=84000+152000*first
    for o in pilots:
        o.visible_glossy=False
    with section('15 · Window light'):
        panel=lighting.panel
        panel('Bunk lantern',(-2174,-75,-4010),(-2443,-341,-4226),(63,105),
              196000+1327000*first,(1,.446,.113))
        panel('Light through the inner arch',(-1746,202,-3528),(-2290,-299,-4039),(223,199),
              157000+8151000*first,(1,.559,.239))
        panel('Shadow on the quilt',(-2396,96,-4445),(-2370,-303,-4100),(196,248),
              76000+334000*d,(.424,.519,1))
        panel('Lower edge',(-735,88,629),(-315,202,-42),(740,21),
              193000+649000*first,(1,.481,.132))
        panel('Reflection of the high sash',(450,453,-540),(-292,215,42),(49,780),
              428000+4590000*first,(1,.574,.267))
        panel('Glancing light',(-20,867,-997),(-277,84,-10),(1130,115),
              204000+1171000*d,(1,.541,.226))
        panel('Cool return',(-328,508,448),(-314,198,16),(294,416),
              113000+484000*d,(.286,.361,.933))
        panel('Horizon below the glass',(-503,128,-144),(-298,321,-5),(215,41),
              52000+162000*first,(1,.681,.314))
        panel('Winding stem',(-544,560,-580),(-315,202,-42),(472,19),
              436000+1248000*first,(1,.557,.24))
        panel('Copper return',(-421,39,423),(-336,63,117),(14,375),
              41500+207000*first,(1,.488,.177))
        panel('Ivy against the light',(459,1084,-3218),(-210,552,-2630),(136,421),
              239000+1317000*first,(1,.578,.169))
        panel('Leaf sheen',(-196,751,-2243),(-388,639,-2781),(258,177),
              54600+263000*first,(1,.832,.435))
        panel('Reading table',(751,325,-2452),(464,-136,-2047),(105,256),
              563000+1543000*first,(1,.469,.223))
        panel('Sky across the seat',(656,591,-1064),(388,-89,-2305),(484,298),
              895000+2351000*d,(.349,.472,.987))
        panel('Hide edge',(992,314,-1882),(517,-216,-2163),(106,337),
              738000+2034000*first,(.363,.588,1.))
        # A low bounce from the paper and the oblique reflection under
        # the shade belong to the same switch as the reading bulb.
        on=rig['reading']['on']
        panel('Lamp return',(331,56,231),(214,12,113),(235,54),142500 if on else 0,(1,.419,.148))
        panel('Light on the table rim',(521,123,-170),(392,0,86),(211,31),
              574000 if on else 0,(1,.356,.076))
        point('Niche',(267,208,-2624),116500+1372000*first,(1,.415,.098),35)
        panel('Spill from the west arch',(-1498,159,-1614),(-1893,118,-3347),(493,556),
              252000+3530000*d,(.434,.56,1.))
        panel('Day on the page',(-5,527,-184),(301,58,66),(515,313),
              83800+140100*d,(.485,.562,1.))
        shutters(scene,rig,first,d)
        panel('Clasp and tacks',(617,76,-1623),(386,-85,-1997),(125,106),
              171000+2210000*first,(1,.492,.147))
        panel('Light on the tilt',(-178,311,-1871),(-96,65,-2658),(375,324),
              58100+1682000*first,(1,.557,.276))
        panel('Door panels',(-703,221,-2031),(-127,-249,-2591),(496,344),
              127000+2641000*first,(.545,.589,1))
        moon=lighting.lamp('Light from the planet','SUN')
        moon.data.energy=(1-h)**2*1.128
        moon.data.color=(.183,.381,1.)
        moon.data.angle=radians(2.6)
        moon.rotation_euler=V((.629,.34,-1)).to_track_quat('Z','Y').to_euler()
        moon.visible_glossy=False
        night=(1-h)**1.747
        panel('Blue hour',(-17,636,-1031),(-68,34,197),(852,314),
              471000+1481000*first,(.166,.315,1.173))
        panel('Planet veil',(-315,181,-526),(-96,2,91),(613,83),
              65900+132000*first,(.187,.371,1.19))
        panel('Reflected sash',(770,649,-1027),(-159,103,-128),(82,361),
              1150000+2130000*first,(.193,.363,1.13))
        panel('Moon from the stern',(-650,547,-682),(-1524,207,-3304),(1167,677),
              1530000*night+1060000*first,(.398,.454,.778))
        panel('Narrow leaf',(-513,489,-1578),(-229,281,-2650),(42,388),
              366100*night+415000*first,(.36,.452,1))
        panel('Blue edge in glass',(-747,527,-453),(-291,347,-13),(381,78),
              966000+1331000*first,(.411,.516,1))
        panel('Horizon against the armchair',(786,388,-2671),(482,3,-1816),(414,136),
              817000+3101000*first,(1-.664*night,.543-.128*night,.226+.762*night))
        panel('Reflected window',(943,545,-1092),(656,-84,-2254),(341,409),
              1895000+6833000*first,(1-.58*night,.652-.129*night,.404+.558*night))
        panel('Cascade',(-2173,81,-2829),(-2187,-139,-3791),(409,361),
              761000+6535000*first,(1,.541,.281))
        changes={'Bunk lantern':1.39,'Day on the page':1.956,'Linen return':2.13,
                 'Books':1.232,'Desk sky':1.68,'Door panels':2.169,'Light from the planet':1.89,
                 'Light through the inner arch':2.161,'Leaf sheen':2.78,'Shadow on the quilt':2.71,
                 'Spill from the west arch':3.855,'Sky across the seat':2.64,'Ivy against the light':4.094,
                 'Reading table':1.51,'Hide edge':2.54,'Pilot light':1.65,'Pilot light.001':1.59,
                 'Pilot light.002':2.33,'Clasp and tacks':.997,'Light on the tilt':1.08,'Niche':1.649}
        for obj in scene.objects:
            if obj.type=='LIGHT' and obj.data.name=='Reading lamp':
                obj.visible_glossy=False
            if obj.type=='LIGHT' and obj.data.name in changes:
                obj.data.energy*=1+(changes[obj.data.name]-1)*night
    scene.view_settings.exposure=1.
    scene.view_settings.look='AgX - Medium High Contrast'
    for b in scene.compositing_node_group.nodes:
        if b.bl_idname=='CompositorNodeGlare':
            b.inputs['Threshold'].default_value=1.327
            b.inputs['Strength'].default_value=.475
            b.inputs['Size'].default_value=.767
    inventory(scene,rig)
    return distant,rig
