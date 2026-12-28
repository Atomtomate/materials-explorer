"""Directional skylight and a thin high veil. No local illumination or 2D layers."""
from math import sin,cos,radians
from mathutils import Vector

COLOURS = {
    'dawn': [(0.,(.34,.228,.685)),(.04,(.974,.374,.442)),(.084,(.582,.244,.421)),
             (.138,(.106,.151,.706)),(.215,(.024,.103,.974)),(.318,(.029,.11,.866)),
             (.6,(.032,.082,.513)),(1.,(.033,.063,.335))],
    'day': [(0.,(.956,1.51,2.1)),(.082,(.185,.68,1.984)),(.167,(.027,.276,1.56)),
            (.27,(.009,.154,1.12)),(.487,(.008,.122,.844)),(1.,(.019,.065,.593))],
    'night': [(0.,(.032,.059,.237)),(.065,(.01,.023,.131)),(.136,(.002,.005,.041)),
              (.232,(.0004,.001,.012)),(.392,(.002,.007,.062)),(1.,(.008,.028,.113))],
}


def filaments(g,mood,d,alt,source,colour):
    """Sun-facing high streaks in the environment. Volume billows are separate."""
    op,v=g.op,g.vec
    # Spherical samples follow a tilted wind, not the image plane.
    warp=v('ADD',d,v('SCALE',(0.,0.,1.),v('DOT_PRODUCT',d,(-.196,.021,0.))))
    q=v('MULTIPLY',warp,(1.28,1.44,11.3))
    curls=g.noise(q,3.8,5.3,.582,.713,'Streaks high in the east')
    patches=g.noise(v('MULTIPLY',warp,(1.65,1.44,3.78)),3.45,3.75,.612,.485,'Clear intervals')
    streak=g.smooth(curls,.542,.735)
    amount=op('MULTIPLY',streak,g.smooth(patches,.414,.657))
    light=op('MULTIPLY',g.smooth(alt,.009,.071),g.smooth(alt,.49,.224))
    if mood=='night':
        haze=(.009,.026,.097)
        strength=.231
    elif mood=='dawn':
        haze=(1.788,.639,.346)
        strength=.693
    else:
        haze=(.652,1.021,1.781)
        strength=.346
    distance=v('DISTANCE',d,source)
    if mood=='dawn':
        belt=op('MULTIPLY',g.smooth(distance,.71,.036),g.smooth(alt,.326,.136))
        colour=v('ADD',colour,v('SCALE',(.93,.221,.111),belt))
    veil=op('MULTIPLY',g.smooth(distance,1.67,.28),light)
    return g.mix(op('MULTIPLY',amount,op('MULTIPLY',strength,veil)),colour,haze)


def breaks(g,mood,d,colour,amount=0.):
    """Narrow openings behind the viewer produce short reflections on metal."""
    v,op=g.vec,g.op
    cool,amber= {
        'dawn': ((1.24,2.01,4.76),(7.22,4.039,1.161)),
        'day': ((2.308,3.35,5.881),(5.143,4.518,2.632)),
        'night': ((.401,.699,1.911),(.298,.267,.372)),
    }[mood]
    # The wide opening keeps the shadow side of the cliff legible.
    base={'dawn':(.92,1.114,1.776),'day':(1.29,1.577,2.12),'night':(.092,.152,.398)}[mood]
    if amount:
        from . import cloudlight
        colour=cloudlight.sky(g,d,base,colour,amount)
    fixed=((-75,21,.176,cool),(-117,24,.149,amber),(124,47,.229,cool))
    lobes=fixed if amount else ((-134,32,.75,base),)+fixed
    for angle,high,wide,ink in lobes:
        a,b=radians(angle),radians(high)
        p=Vector((cos(b)*sin(a),cos(b)*cos(a),sin(b)))
        r=v('DISTANCE',d,p)
        # Gaussian rather than a hard studio flag. All scene paths sample it.
        shape=op('EXPONENT',op('MULTIPLY',op('MULTIPLY',r,r),-1.583/(wide*wide)))
        colour=v('ADD',colour,v('SCALE',ink,shape))
    return colour


def offing(g,mood,d,alt,colour,*,slivers=False):
    """High cloud beyond the observer. No change to bearing or the solar disc.

    Compare against 'high' with the same crowns, local lighting and seed.
    The second opening is intentionally warm at sunrise. Changing the
    angular support moves the reflected boundary on brass and glass.
    """
    v,op=g.vec,g.op
    cool,am,white = {
        'dawn': ((1.227,2.25,4.731),(4.622,2.737,.981),(9.892,8.411,6.972)),
        'day': ((1.394,2.195,3.713),(2.318,2.084,1.687),(10.647,11.8,12.338)),
        'night': ((.07,.135,.443),(.024,.043,.115),(.71,1.345,3.427)),
    }[mood]
    # The patch occupies a wind-sheared part of the far sky. A brighter
    # scalloped boundary produces narrower strokes on polished fittings.
    cloud=g.noise(v('MULTIPLY',d,(1.,1.,1.62)),7.13,4.57,.56,.63,'Edge of the western bank')
    if slivers:
        # Keep a bright rim to reflect in polished metal while reducing
        # the sky's projected solid angle on the shaded walls.
        amber,blue,rim = {
            'dawn': ((2.859,2.079,1.173),(.737,2.113,5.592),(15.92,12.631,9.731)),
            'day': ((1.38,1.354,1.198),(1.318,2.018,3.349),(16.24,17.42,19.1)),
            'night': ((.026,.038,.118),(.083,.159,.59),(1.03,1.86,5.45))
        }[mood]
        openings=((-156,38,.503,amber,.565),(133,36,.309,blue,.56),
                  (-66,36,.217,rim,.266),(152,34,.156,rim,.384))
    else:
        openings=((-150,41,.774,am,.715),(136,43,.458,cool,.74),
                  (-67,34,.291,white,.482),(161,31,.176,white,.744))
    for az,el,wide,ink,tall in openings:
        a,b=radians(az),radians(el)
        centre=Vector((cos(b)*sin(a),cos(b)*cos(a),sin(b)))
        dist=v('MULTIPLY',v('SUBTRACT',d,centre),(1.,1.,1./tall))
        dist=op('DIVIDE',v('LENGTH',dist),wide)
        edge=op('MULTIPLY_ADD',cloud,.57,op('SUBTRACT',dist,.285))
        sky=g.smooth(edge,1.21,.17)
        lip=op('MULTIPLY',g.smooth(edge,.713,.89),g.smooth(edge,.976,.917))
        strength=op('MULTIPLY_ADD',lip,.341,sky)
        strength=op('MULTIPLY',strength,g.smooth(alt,.01,.095))
        colour=v('ADD',colour,v('SCALE',ink,strength))
    return colour


def east(g,mood,d,alt,source):
    """Cool air away from the rising sun and fine, tilted filaments.

    Angular distances determine both pink scattering in the east and the
    clear intervals. The same field illuminates water, foliage and mist.
    """
    if mood=='night':
        return filaments(g,mood,d,alt,source,g.ramp(alt,COLOURS[mood],'Night air'))
    v,o=g.vec,g.op
    table={
        'dawn':((0.,(.095,.183,.66)),(.05,(.251,.225,.677)),
                (.109,(.087,.125,.489)),(.152,(.039,.094,.653)),
                (.246,(.014,.097,.958)),(.433,(.014,.076,.719)),(1.,(.033,.063,.335))),
        'day':((0.,(.62,1.118,1.73)),(.093,(.138,.516,1.934)),(.174,(.024,.253,1.457)),
               (.292,(.011,.168,1.223)),(.491,(.009,.122,.844)),(1.,(.019,.065,.593)))
    }[mood]
    base=g.ramp(alt,table,'Eastern air')
    delta=v('DISTANCE',source,d)
    glow=g.smooth(delta,.462,.027)
    if mood=='dawn':
        band=o('MULTIPLY',glow,g.smooth(alt,.287,.043))
        base=v('ADD',base,v('SCALE',(1.643,.421,.123),band))
        # A coral edge follows the solar elevation through a smaller span.
        veil=o('MULTIPLY',g.smooth(alt,.13,.046),g.smooth(delta,.614,.198))
        base=v('ADD',base,v('SCALE',(.329,.094,.031),veil))
    # Shear at two angular scales. The independent mask stops individual
    # streaks, including through the brighter interval above the sun.
    wind=v('ADD',d,v('SCALE',(0.,0.,1.),v('DOT_PRODUCT',d,(-.236,.008,0.))))
    warp=g.noise(v('MULTIPLY',wind,(1.,1.,1.61)),8.,4.7,.58,.52,'Cirrus drift')
    wind=v('ADD',wind,v('SCALE',(0,0,.038),warp))
    patches=g.noise(v('MULTIPLY',wind,(1.93,2.103,4.087)),3.236,4.3,.617,.87,'Openings between wisps')
    edge=g.noise(v('MULTIPLY',wind,(2.217,2.364,15.417)),6.523,5.93,.693,.587,'Narrow streaks')
    phase=o('MULTIPLY',g.smooth(alt,.018,.118),g.smooth(alt,.55,.207))
    phase=o('MULTIPLY',phase,o('MULTIPLY',g.smooth(patches,.409,.655),g.smooth(edge,.487,.717)))
    phase=o('MULTIPLY',phase,g.smooth(delta,1.08,.281))
    if mood=='dawn':
        tint=g.mix(glow,(.461,.349,1.04),(2.675,.676,.223))
        strength=.87
    else:
        tint=(1.34,1.63,2.64)
        strength=.36
    return g.mix(o('MULTIPLY',phase,strength),base,tint)
