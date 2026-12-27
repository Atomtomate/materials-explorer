"""An analytic sky dome. The far ocean and ringed world follow one ephemeris.

The procedural maps are evaluated in strips. The wind, cloud billows, ridges,
paint marks and star positions are identical between every pair of exposures.
"""
import numpy as np
from .sky import rgb, fbm, value, sat, mix, outpost


def strip(x,y,field,rig):
    daylight,red,glow=rig['day'],rig['after'],rig['haze']
    horizon=sat((y+96)*.00213)
    # Distant dust above the planet and a low, mauve haze over its dark side.
    eddy=fbm(x*.014-31,y*.014+6,5)
    high=fbm((x+eddy*37)*.009+41,(y+eddy*39)*.012,5)
    nebula=sat(1-abs(y-.63*x+960+high*113)*.008)
    rake=value((x+y*.6)/7,(y-x*.49+high*13)/1.31)
    cut=sat((rake-.58)*6.)*(.25+high)
    cluster=high*high+nebula*high+.18*cut
    space=rgb(.00076,.0016,.009)+rgb(.006,.022,.083)*cluster[...,None]+field*2.06
    day=mix(rgb(.007,.048,.419),rgb(.192,.419,1.52),horizon**2)
    day=day+rgb(.083,.138,.72)*(cluster**2*1.14)[...,None]
    night=mix(space,rgb(.133,.182,.869),glow*horizon**2)
    air=night*(1-daylight)+day*daylight
    # An apricot edge under the colder terminator. At dusk the sky is
    # brightest just above the cloud tops, with blue-violet shade above it.
    edge_light=np.exp(-((y-338-9*high)/51)**2)*red
    air+=rgb(1.59,.231,.059)*(horizon**6*red)[...,None]
    air+=rgb(1.47,.411,.052)*edge_light[...,None]
    u=x-967
    v=y-462
    # The limb is almost out of frame. Pale storm filaments rotate round
    # inclined oval vortices. Same angular velocity, different streamlines.
    dx=(u*.974-.226*v)
    dy=(u*.226+.974*v)
    disc=np.sqrt(dx**2+dy**2)/515
    z=np.sqrt(sat(1-disc**2))
    t=dy/(1+z*.22)
    a=dx+46*z
    b=t+.00048*dx**2
    for cx,cy,r in [(226,-97,84),(405,5,39),(267,-173,81),(54,-235,67)]:
        k=a-cx
        h=(b-cy)*1.8
        theta=np.exp(-(k*k+h*h)/(r*r))*1.63
        a,b=cx+k*np.cos(theta)-h*np.sin(theta),cy+(h*np.cos(theta)+k*np.sin(theta))/1.8
    wind=fbm(a/84+38,b/39-54,5)
    flow=fbm((a+wind*39)/57,(b+wind*54)/14.3,4)
    line=fbm((a+eddy*29)*.052,(b+wind*56+flow*7)*.422,3)
    detail=sat(3.21*(line-.59)+1.2*(flow-.53))
    bands=.47*wind+.51*flow+.16*np.sin(b*.153+wind*15)+.15*detail
    clouds=mix(rgb(.071,.129,.495),rgb(.441,.701,1.641),sat(bands*1.88-.615))
    clouds+=rgb(.752,1.34,1.86)*(detail**1.65)[...,None]
    limb=np.exp(-abs(disc-1)*32)
    light=sat(.66*u/515-.57*v/515+z*(daylight*.64-.71))**2.25
    body=clouds*(.034+.192*daylight+.665*light[...,None])
    body+=rgb(.031,.215,.625)*limb[...,None]
    body+=rgb(.461,1.23,1.65)*(np.exp(-abs(disc-1)*207)*2.1)[...,None]
    body=body*rgb(.556,.709,1.03)+air*daylight*.287+daylight*rgb(.03,.055,.158)
    body+=rgb(.163,.035,.068)*red*horizon[...,None]**3
    body+=rgb(.57,.154,.065)*edge_light[...,None]
    sky=mix(air+rgb(.054,.119,.503)*limb[...,None],body,(1-disc)*519+.5)
    # Two distinct ring planes nearly edge on. The receding arc is occulted.
    v2=y-254
    u2=x-922
    dx2=(u2*.969-.247*v2)
    dy2=(u2*.247+.969*v2)
    orbit=np.sqrt(dx2**2+(dy2/.082)**2)
    rings=sat((orbit-736)*.19)*sat((904-orbit)*.176)
    rings*=1-.96*sat(1-abs(orbit-777)*.075)
    rings*=.561+.165*np.sin(orbit*.201)+.172*np.sin(orbit*.112)+.096*np.sin(orbit*.064)
    rings*=np.where(dy2>0,1,sat((disc-1)*478+.5))
    stardust=rgb(.061,.084,.173)+rgb(1.38,1.17,1.76)*(.21*glow+daylight)+red*rgb(.42,.114,.19)
    sky=mix(sky,stardust,rings)
    # Cirrus. Ragged salt-white slivers, particularly in the wake of the sun.
    wisps=sat((high-.59)*6)*sat((y-176+58*high)*.016)*sat((391-y)*.023)
    wisps*=sat(1.03-abs(y-303+.192*(x-1400)+eddy*45)*.014)
    sky=mix(sky,rgb(.29,.387,.722)+daylight*rgb(1.09,.997,1.3)+red*rgb(1.81,.383,.146),wisps*.89*glow)
    # Each bank has an underbelly and an illuminated boundary. Interleaved
    # small curls break up its edge, including the silvery face of sunlit cloud.
    for i,(base,scale) in enumerate(((384,56),(414,78),(451,84),(490,113),(561,143))):
        if i==1:
            sky=outpost(x-78,y-11,sky,high,daylight,red,glow)
        u=(x+eddy*16)/scale+43*i
        v=(y+high*21)/scale*1.41
        core=fbm(u,v,5)
        fray=fbm(u*3.39+core*3,v*3.45+eddy,4)
        bud=core+.387*(fray-.53)+.14*(rake-.5)
        level=(y-base)+18*np.cos(x/128+i*4.77)
        bank=level+(bud-.52)*scale*1.44
        bank+=29*np.sin(x/367+i*6)
        tip=sat(1-abs(bank)*.07)*sat(.8+fray*.9)
        lit=sat(.49-bank*.021+(bud-.42)*2.21)
        shade=sat(.59*lit+.39*tip+.79*(fray-.46)+.24*(rake-.49))
        cloud=mix(rgb(.005,.019,.083)+daylight*rgb(.081,.128,.473),
                  rgb(.042,.091,.224)+daylight*rgb(.74,.904,1.79),shade)
        edge=sat(1.37*tip-abs(fray-.68))
        cloud+=red*rgb(2.05,.631,.183)*(shade**1.91+.43*edge)[...,None]
        cloud+=rgb(1.53,1.06,.53)*(.91*glow*np.exp(-abs(bank)*.414)*shade)[...,None]
        cloud+=daylight*rgb(.45,.551,1.03)*edge[...,None]
        sky=mix(sky,cloud,sat(.5+.47*bank)*(.008+.973*glow))
    if rig['sunPixel']:
        sx,sy=rig['sunPixel']
        r=np.sqrt((x-sx)**2+(y-sy)**2)
        phi=np.arctan2(y-sy,x-sx)
        rays=(.55+.45*np.cos(19*phi+.45*np.sin(23*phi)))**10
        rays+=.7*(.67+.33*np.cos(31*phi))**5
        intensity=rig['disc']
        haze=sat(intensity*np.exp(-r/138))
        sky*=1-haze[...,None]*rgb(.041,.363,.716)
        sky+=rgb(1,.301,.046)*(intensity*(.07*np.exp(-r/155)+1.13*np.exp(-r/25)
                                     +6.19*np.exp(-r/12)+rays*3.48*np.exp(-r/39)+50*sat(11.4-r)))[...,None]
    return np.maximum(0,sky)
