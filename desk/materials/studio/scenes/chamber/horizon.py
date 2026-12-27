"""A distant ridge at the horizon in the procedural sky, in gate coordinates."""
import numpy as np
from unittest.mock import patch
from ..trial import air
from ..trial.sky import mix, sat, rgb, fbm, value


def ridge(x,y,sky,high,day,dusk,glow):
    # The first cloud layer has not yet been occluded by the two foreground
    # shelves of cumulus. A jagged, serrated roofline holds a remote summit.
    if glow<=.003:
        return sky
    night=sky
    dx=x+78-1378
    dy=y+11-371
    far=rgb(.004,.012,.046)+day*rgb(.136,.161,.496)+dusk*rgb(.064,.046,.128)
    middle=rgb(.002,.006,.028)+day*rgb(.029,.049,.218)+dusk*rgb(.034,.012,.062)
    lit=rgb(.59,.157,.027)*(day+.22+dusk*.67)
    edge=rgb(1.34,.523,.065)*(.257+day*1.33+dusk*.79)
    ridge=(.12*np.abs(dx)+.013*dx+21*(.5-fbm(dx*.017,dx*.023+5,4))+
           21*(.5-value(dx*.103,dx*.042+13))+8*(.5-value(dx*.413,dx*.074)))
    fog=sat(1.55-dy*.042)
    sky=mix(sky,far,sat(dy-ridge+7)*sat(2.19-abs(dx)/101)*fog)
    cliff=.27*np.abs(dx)+14*(.55-high)+7.3*np.sin(dx*.27)+4.2*np.sin(dx*1.71)
    gate=sat(dy-cliff+4)*sat(1.94-np.abs(dx)/59)
    peak=mix(middle,far,(fbm(dx*.079,dy*.026,4)-.43)*2.1)
    snow=sat(1.14-abs(dy-cliff+4)*.377)*sat(-np.cos(dx*.294))
    peak+=rgb(1,.554,.216)*(snow*.829*day)[...,None]
    sky=mix(sky,peak,gate*fog)
    for offset,width,y0 in ((-55,1.8,4),(-39,2.6,-1),(-27,4.2,-4),(-16,3.8,-5),
                            (31,2.4,-1),(19,5.6,-5),(11,3.2,-9),(0,12.25,-11)):
        u=dx-offset
        v=dy-y0
        r=width
        channel=sat(r+.33-np.abs(u))
        # Two cornices, a resting terrace and individual glazed windows.
        skyline=channel*sat(v+1)*sat(16-v)
        rib=sat(.54+.52*np.cos(u*1.46))
        body=middle+lit*((.11+sat(.51-.56*u/r)*.33)*(.56+.41*rib))[...,None]
        sky=mix(sky,body,skyline)
        sky=mix(sky,edge,skyline*sat(v-2)*sat(9-v)*sat(6.7*(rib-.755)))
        theta=np.arctan2(u,-v+.01)
        dome=sat(r+.35-np.sqrt((v*.98)**2+u**2))*sat(1-v)
        gleam=sat(1-np.abs(theta+.61)*2.11)
        facets=(.34+.31*np.cos(11*theta))*sat(.85+u/r*-1.14)
        sky=mix(sky,middle+lit*(.24+facets+gleam**3*2.7)[...,None],dome)
        rim=sat(1.3-np.abs(np.sqrt((v*.98)**2+u**2)-r))*sat(-v)
        flag=sat(.92-abs(u))*sat(v+r*1.63+3)*sat(-v-r+.5)
        sky=mix(sky,edge,sat((r+2-abs(u))*1.65)*sat(1-abs(v)) + rim*.82+flag)
        sky=mix(sky,edge*3,sat(1.89-np.hypot(u,v+r*1.43+2)))
    return mix(night,sky,sat(glow*1.11))


def strip(x,y,field,rig):
    with patch.object(air,'outpost',ridge):
        far=air.strip(x,y,field,rig)
    # A thin band of raked cloud. Follow the wind over the cloud tops and
    # break up the warm light before it reaches the dark side of the planet.
    first=rig['raking']
    if first>.008:
        wind=fbm(x*.014-31,y*.014+6,3)
        layer=y+.137*(x-1400)+14*wind
        scale=fbm(x*.023+.315,layer*.135,3)
        dust=value(x*.077+wind*3,layer*.46+scale*4)
        winds=sat(3.4*(scale-.552)+.96*(dust-.524))
        edge=sat(1.-abs(layer-304)*.023)
        brush=sat(.5*(1+np.cos(layer*.23+wind*8))+.43*winds)
        cirrus=winds*edge*brush*first*sat((x-1030)*.0072)
        glints=rgb(2.31,.84,.231)+rgb(1.5,1.36,.71)*sat((dust-.57)*5.21)[...,None]
        far=mix(far,glints,cirrus*.811)
        high=sat((245-y)/172)*sat((x-1220)/276)
        far*=1-rgb(.392,.281,.038)*(first*high)[...,None]
        dawn=sat(1-abs(y-337)/128)*first
        far*=1-rgb(.076,.124,.163)*dawn[...,None]
        if rig['sunPixel']:
            sx,sy=rig['sunPixel']
            dx,dy=x-sx,y-sy
            radius=np.hypot(dx,dy)
            # Fine radial slivers around the solar disc, seen in reflections too.
            rays=(1+np.cos(np.arctan2(dy,dx)*11.))* .5
            sparkle=np.exp(-radius/27.)*(1+7*rays**29)
            halo=np.exp(-radius/59.)
            far*=1-rgb(.011,.286,.765)*halo[...,None]
            far+=rgb(1,.304,.035)*((.317*halo+sparkle)*rig['disc']*1.082)[...,None]
    return np.maximum(0,far)
