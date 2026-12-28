"""An analytic sky. All directions are in world space, including reflections."""
from math import cos, sin, radians, pi
import bpy
from mathutils import Vector
from .paint import Nodes

# Surface-to-source azimuth and altitude, irradiance, angular diameter, linear tint.
KEY = {
    'dawn': (22.5, 8.2, 6.35, .65, (1.,.68,.385)),
    'day': (38., 37., 10.4, .59, (1.,.916,.743)),
    'night': (119., 29., 1.75, 1.56, (.217,.376,1.)),
}

# Radiance gradients. A separate directional light supplies the direct component.
SKY = {
    'dawn': [(0,(1.22,.508,.47)),(.055,(1.19,.483,.363)),(.119,(.40,.233,.606)),
             (.202,(.058,.145,.992)),(.36,(.027,.073,.726)),(.65,(.04,.086,.328)),(1,(.04,.069,.18))],
    'day': [(0,(1.52,1.98,2.59)),(.093,(.552,1.134,2.11)),(.19,(.097,.459,1.826)),
            (.32,(.016,.218,1.064)),(.59,(.015,.113,.532)),(1,(.03,.095,.34))],
    'night': [(0,(.041,.083,.231)),(.087,(.013,.036,.13)),(.169,(.004,.009,.05)),
              (.298,(.001,.002,.013)),(.52,(.008,.021,.082)),(1,(.016,.031,.087))],
}
GAS = {
    'dawn': ((.028,.045,.244),(.125,.22,.932),(1.655,1.102,2.067)),
    'day': ((.014,.077,.359),(.067,.465,1.32),(1.68,2.39,3.54)),
    'night': ((.001,.002,.011),(.009,.027,.154),(.216,.414,1.41)),
}


def planet(g,d,alt,sky,mood,sun=None,storm=False):
    """Intersect the celestial sphere's rays with a remote ball and equatorial plane.

    The scale is arbitrary, so the small parallax across the bay is negligible.
    This is the background over the entire hemisphere, also seen from the glass.
    """
    v, op = g.vec,g.op
    c,r = Vector((-.084,1.,.087)),.243
    tilt,pitch = .49,-.039
    n = (-sin(tilt)*cos(pitch),sin(pitch),cos(tilt)*cos(pitch))
    b = v('DOT_PRODUCT',d,c)
    discriminant = op('MULTIPLY_ADD',b,b,r*r-c.length_squared,label='Ray through the planet')
    h = op('SQRT',op('MAXIMUM',discriminant,0.))
    t = op('SUBTRACT',b,h)
    surface = v('NORMALIZE',v('SUBTRACT',v('SCALE',d,t),c))
    rim = op('DIVIDE',h,r)
    on = op('MULTIPLY',op('GREATER_THAN',b,0.),g.smooth(discriminant,0.,.00024))
    # Wind-stretched zonal bands on the visible hemisphere.
    lat = v('DOT_PRODUCT',surface,n)
    coords = v('ADD',surface,v('SCALE',n,op('MULTIPLY',lat,6.)))
    roll = g.noise(coords,6.4,6.,.643,.245,'Banded cloud tops')
    fractal = op('MULTIPLY_ADD',roll,1.52,-.72)
    edge = op('POWER',op('SUBTRACT',1.,rim,clamp=True),2.3)
    side = v('DOT_PRODUCT',surface,(.799,-.09,.593))
    half = op('MULTIPLY_ADD',side,.343,.142)
    value = op('ADD',fractal,op('MULTIPLY_ADD',edge,.76,half),clamp=True)
    lo,mid,hi = GAS[mood]
    cloud = g.ramp(value,[(0.,lo),(.63,mid),(1.,hi)],'Illuminated gas and limb')
    veil = g.smooth(alt,.012,.29)
    amount = op('MULTIPLY',on,op('MULTIPLY_ADD',veil,.445,.495 if mood!='night' else .554))
    if sun is not None:
        from . import limb
        body = limb.surface(g,d,alt,sun,mood,sky,surface,lat,roll,on,rim,discriminant,b,r,storm=storm)
    else:
        body = g.mix(amount,sky,cloud)

    # Annuli. Test distance to the plane against distance to the near surface.
    dot = v('DOT_PRODUCT',d,n)
    tr = op('DIVIDE',c.dot(Vector(n)),dot)
    radial = v('DISTANCE',v('SCALE',d,tr),c)
    active = op('MULTIPLY',op('GREATER_THAN',tr,0.),
                op('SUBTRACT',1.,op('MULTIPLY',on,op('GREATER_THAN',tr,t))))
    q = op('MULTIPLY_ADD',radial,10.,-3.13)
    ink = [(0.,0.),(.116,0.),(.136,.17),(.15,.06),(.212,.09),(.218,.8),(.24,.57),
           (.246,.055),(.264,.085),(.285,.33),(.36,.63),(.381,.23),(.403,.5),(.47,.37),
           (.48,.67),(.49,.04),(.555,.033),(.57,.98),(.595,.82),(.62,.044),(.649,.11),
           (.669,.47),(.694,.21),(.733,.82),(.748,.084),(.761,.13),(.793,.045),
           (.811,.565),(.825,.07),(.884,0.),(1.,0.)]
    bands = g.ramp(q,[(a,(f,f,f)) for a,f in ink],'Gaps in the rings','LINEAR')
    light = op('MULTIPLY',bands,op('MULTIPLY',active,op('MULTIPLY_ADD',veil,.745,.092)))
    return g.mix(light,body,hi,'Foreground ring')


def sky(scene, mood, axis, high=False, west=False,slivers=False,azure=False,limb=False,openings=0.):
    world = bpy.data.worlds.new('T0 · Sky over the outer harbour')
    scene.world = world
    g = Nodes(world)
    v,op = g.vec,g.op
    # Incoming points back along the ray. Look up the opposite direction.
    d = v('SCALE',g.add('NewGeometry','Incoming',0).outputs['Incoming'],-1.)
    z = v('DOT_PRODUCT',d,(0,0,1))
    alt = op('MAXIMUM',z,0.)
    if high:
        from . import high_air
        if azure:
            sky = high_air.east(g,mood,d,alt,axis)
        else:
            sky = g.ramp(alt,high_air.COLOURS[mood],'Air above the horizon')
            sky = high_air.filaments(g,mood,d,alt,axis,sky)
    else:
        sky = g.ramp(alt, SKY[mood],'Air above the horizon')
    seen = op('GREATER_THAN',z,-.006)
    sky = g.mix(seen, (.016,.029,.059) if mood!='night' else (.0005,.001,.005), sky)
    if mood == 'night':
        for scale,strength in ((83,2.2),(249,.67)):
            cells = g.add('TexVoronoi','Stars at infinity')
            g.link(d,cells.inputs['Vector'])
            cells.inputs['Scale'].default_value = scale
            dist = g.place(cells).outputs['Distance']
            pts = op('POWER',g.smooth(dist,.164,0.),2.75)
            flares = op('MULTIPLY',g.smooth(alt,.05,.22),op('MULTIPLY',pts,strength))
            sky = v('ADD',sky,v('SCALE',(.62,.823,1.),flares))
    background = planet(g,d,alt,sky,mood,axis if limb else None,storm=limb=='belts')
    # Light from a break in the overcast behind the observer fills the shadow
    # side of the observatory. This sky is reflected in the brass and the sea.
    shoulder = v('DOT_PRODUCT',d,(-.565,-.645,.513))
    gap = g.smooth(shoulder,.481,.967)
    tint = {'dawn':(2.49,1.587,.838),'day':(2.1,2.38,2.65),'night':(.056,.085,.189)}[mood]
    if high:
        background = high_air.breaks(g,mood,d,background,openings)
        if west or slivers:
            background = high_air.offing(g,mood,d,alt,background,slivers=slivers)
    else:
        background = v('ADD',background,v('SCALE',tint,gap))
    # The disk shows on the lens and in reflections. One SUN supplies irradiance.
    delta = v('DISTANCE',d,axis)
    if mood == 'dawn':
        aureole = op('MULTIPLY',op('EXPONENT',op('MULTIPLY',delta,-14. if high else -11.)),1.28 if high else 2.32)
        background = v('ADD',background,v('SCALE',(1.,.479,.174),aureole))
    if mood == 'night':
        # The moon lies to the camera's right. Its high sky is reflected by
        # polished metal and the wet boards even where the disk is out of shot.
        falloff = op('EXPONENT',op('MULTIPLY',delta,-1.92))
        background = v('ADD',background,v('SCALE',(.122,.198,.408),falloff))
    path = g.add('LightPath','Single direct sun',0)
    show = op('MAXIMUM',path.outputs['Is Camera Ray'],path.outputs['Is Glossy Ray'])
    show = op('MULTIPLY',op('SUBTRACT',1.,path.outputs['Is Shadow Ray']),show)
    extent = radians(KEY[mood][3]/2)
    disk = op('MULTIPLY',g.smooth(delta,extent*1.07,extent*.85),show)
    col = v('SCALE',KEY[mood][-1],op('MULTIPLY',disk,6. if mood == 'night' else 43.))
    radiance = v('ADD',background,col)
    bg = g.add('Background')
    g.link(radiance,bg.inputs[0])
    out = g.add('OutputWorld')
    g.link(g.place(bg).outputs[0],out.inputs[0])
    g.place(out)


def build(scene,*,high=False,west=False,slivers=False,azure=False,dawn=None,limb=False,openings=0.):
    mood = scene['tideMood']
    a,e,energy,diameter,colour = KEY[mood]
    if dawn is not None and mood=='dawn':
        a,e=dawn
        assert -180.<=a<=180. and 1.<e<88.
    az,el = radians(a),radians(e)
    axis = Vector((sin(az)*cos(el),cos(az)*cos(el),sin(el))).normalized()
    high = high or west or slivers or azure or bool(openings)
    sky(scene,mood,axis,high,west,slivers,azure,limb,openings)
    data = bpy.data.lights.new('T0 · '+('Moon' if mood=='night' else 'Sun'),'SUN')
    data.angle,data.energy,data.color = radians(diameter),energy,colour
    key = bpy.data.objects.new(data.name,data)
    scene.collection.objects.link(key)
    key.location = axis*40
    key.rotation_euler = (-axis).to_track_quat('-Z','Y').to_euler()
    return dict(azimuth=a,elevation=e,energy=energy,angle=diameter,colour=colour,
                source=key.name,direction=list(axis),environment=('Analytic sky, '+('clear east, ' if azure else '')+
                   ('broken western light, ' if slivers else 'wide western opening, ' if west else '')+
                   'RGB' if azure or slivers else 'Analytic world with western cloud and high streaks, RGB' if west else
                   'Analytic world with high streaks, RGB' if high else 'Analytic world, RGB'))
