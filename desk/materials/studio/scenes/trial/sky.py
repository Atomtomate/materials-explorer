"""Procedural distant sky on a camera-aligned emissive cyclorama.

The body, ring orbits, star catalogue and all noise seeds stay put. Atmosphere,
sun and planet light are the only inputs from the mood track. No image input.
"""
import numpy as np
import bpy
from .workshop import FOCAL, HORIZON, WIDTH, EYE, mesh, solid

X0, X1, Y0, Y1 = 686, 2222, -448, 1088
SIZE=1536


def value(x,y):
    # Bilinear value noise from a periodic, seeded lattice. Integer positions
    # are stable even if the image dimensions change.
    ix,iy=np.floor(x).astype('int32'),np.floor(y).astype('int32')
    fx,fy=(x-ix).astype('f'),(y-iy).astype('f')
    fx,fy=fx*fx*(3-2*fx),fy*fy*(3-2*fy)
    a=noise_table[iy%512,ix%512]
    b=noise_table[iy%512,(ix+1)%512]
    c=noise_table[(iy+1)%512,ix%512]
    d=noise_table[(iy+1)%512,(ix+1)%512]
    return a+(b-a)*fx+(c-a+(a-b-c+d)*fx)*fy


noise_table=np.random.default_rng(216).random((512,512),dtype='f')


def fbm(x,y,octaves):
    gain=.57
    field=0.
    for i in range(octaves):
        field=field+gain*value(x,y)
        gain*=.499
        x,y=1.69*x-1.17*y+65,1.17*x+1.69*y-44
    return field


def sat(v):
    return np.clip(v,0,1)


def mix(a,b,x):
    return a+(b-a)*sat(x)[...,None]


def rgb(*v):
    return np.array(v,dtype='f')


def stars(dim):
    v=np.zeros((dim,dim,3),'f')
    rng=np.random.default_rng(495)
    # A thin band of fine stars and a few bright ones with diffraction spikes.
    for i in range(round(12400*(dim/SIZE)**.77)):
        x,y=rng.integers(10,dim-10,2)
        r=rng.random()
        a=.018+.67*r**9
        b=rgb(.67+rng.random()*.42,.81,1)
        v[y,x]+=a*b
        if r>.936:
            v[y-1:y+2,x-1:x+2]+=.115*b
        if r>.993:
            v[y,x]+=7*b
            for j in range(1,7):
                v[y-j:y+j+1,x]+=.63*b/j
                v[y,x-j:x+j+1]+=.63*b/j
    return v


def outpost(x,y,sky,high,day,red,glow):
    """A fixed observatory on a distant ridge between banks of cloud."""
    dx=x-1289
    dy=y-389
    ridge=dy+22-.37*abs(dx)+33*(high-.52)+4*np.sin(x*.31)*np.sin(x*5.7)
    dark=rgb(.004,.012,.044)+day*rgb(.116,.179,.421)+red*rgb(.132,.043,.099)
    gold=rgb(.72,.263,.054)*(day+.12+red*.57)
    cliff=dark+rgb(.14,.211,.34)*(day*sat((dx+53)*.018)*high)[...,None]
    sky=mix(sky,cliff,sat(ridge)*sat(1-dy*.043))
    for pos,r,level in ((-32,4,0),(30,5,4),(-19,7,8),(15,6,6),(0,14,20)):
        u=dx-pos
        h=dy+level+24
        body=sat(r-abs(u))*sat(h+3)*sat(-dy-14)
        dome=sat(r-np.sqrt((h*.94)**2+u**2))*sat(-h+1)
        lit=sat(.5-u/r)
        sky=mix(sky,dark+gold*(lit*.46)[...,None],body)
        sky=mix(sky,gold*(lit*1.94+.08)[...,None]+dark,dome)
        sky=mix(sky,gold*3.1,sat(body)*sat(1.7-abs(h-4))*sat(np.cos(u*.81)*3))
        sky=mix(sky,gold,sat(1.27-abs(u))*sat(h+r*1.7)*sat(-h))
    return sky


def strip(x,y,field,rig):
    daylight,red,glow=rig['day'],rig['after'],rig['haze']
    horizon= sat((y+126)*.00202)
    # High, fine cloud and a faint rift of luminous dust among the stars.
    high=fbm(x*.009+41,y*.012,6)
    nebula=sat(1-abs(y-.63*x+960+high*113)*.008)
    space=rgb(.0015,.004,.014)+rgb(.012,.029,.098)*(high**2+nebula*high)[...,None]
    space+=field*2.9
    day=mix(rgb(.008,.04,.392),rgb(.159,.512,1.48),horizon**2)
    night=mix(space,rgb(.11,.166,.494),glow*horizon**2)
    air=night*(1-daylight)+day*daylight
    air+=rgb(1.33,.327,.137)*(horizon**4*red)[...,None]
    u=x-1068
    v=y-266
    # Orbits inclined 13 degrees, seen at 5.85 degrees elevation.
    dx=(u*.974-.226*v)
    dy=(u*.226+.974*v)
    radius=np.sqrt(dx**2+dy**2)
    disc=radius/394
    z=np.sqrt(sat(1-disc**2))
    t=dy/(1+z*.09)
    wind=fbm((dx+z*46)/88,t/39,5)
    flow=fbm((dx+wind*51)/77,(t+wind*34)/9.3,5)
    bands=.44*wind+.32*flow+.14*np.sin(t*.153+wind*12)+.045*np.sin(t*1.72+flow*14)
    clouds=rgb(.093,.248,.618)+sat(bands*.99-.227)[...,None]*rgb(.51,.68,.77)
    # Keep one cool rim in the small hours, with shadow toward the desk.
    limb=np.exp(-abs(disc-1)*32)
    light=sat(.87*u/394-.44*v/394+z*(daylight*.64-.57))**1.55
    body=clouds*(.035+1.44*light[...,None])
    body+=rgb(.021,.162,.52)*limb[...,None]
    body+=rgb(.12,.27,.54)*(np.exp(-abs(disc-1)*207)*2.1)[...,None]
    body=body*rgb(.68,.76,1.08)*(1-daylight*.21)+air*daylight*.48+daylight*rgb(.042,.039,.127)
    body+=rgb(.31,.049,.043)*red*horizon[...,None]**2
    sky=mix(air+rgb(.043,.106,.337)*limb[...,None],body,(1-disc)*519+.5)
    orbit=np.sqrt(dx**2+(dy/.102)**2)
    rings=sat((orbit-523)*.09)*sat((723-orbit)*.076)
    rings*=1-.86*sat(1-abs(orbit-651)*.076)
    rings*=.77+.16*np.sin(orbit*.229)+.066*np.sin(orbit*.69)+.057*np.sin(orbit*.079)
    rings*=np.where(dy>0,1,sat((disc-1)*478+.5))
    stardust=rgb(.036,.076,.193)+rgb(.69,.78,1.31)*(.25*glow+daylight)+red*rgb(.58,.236,.09)
    sky=mix(sky,stardust,rings)
    # Thin bands over the rings and a stratified, low bank of cumulus.
    wisps=sat((high-.54)*3)*sat((y-102+58*high)*.007)
    sky=mix(sky,rgb(.25,.419,.8)+daylight*rgb(.83,.88,1.2)+red*rgb(1,.129,.054),wisps*.47*glow)
    for i in range(4):
        if i==1:
            sky=outpost(x,y,sky,high,daylight,red,glow)
        base=(329,409,443,507)[i]
        scale=(71,87,104,121)[i]
        noise=fbm(x/scale+43*i,y/scale*1.27,6)
        bank=(y-base)+(noise-.53)*scale*1.46+38*np.sin(x/340+i*8)
        shade=sat(.83-bank*.013+(noise-.48)*1.9)
        cloud=mix(rgb(.016,.038,.102)+daylight*rgb(.21,.331,.62),
                  rgb(.061,.098,.21)+daylight*rgb(1.35,1.48,1.7),shade)
        cloud+=red*rgb(1.75,.569,.193)*(shade**3)[...,None]
        cloud+=rgb(1,.685,.473)*(.88*glow*np.exp(-abs(bank)*.183))[...,None]
        sky=mix(sky,cloud,sat(.5+.47*bank)*(.154+.81*glow))
    # Solar image and aerial scattering use the projected direction of the same key.
    if rig['sunPixel']:
        sx,sy=rig['sunPixel']
        r=np.sqrt((x-sx)**2+(y-sy)**2)
        intensity=rig['disc']
        sky+=rgb(1,.425,.087)*(intensity*(.088*np.exp(-r/188)+.96*np.exp(-r/52)
                                    +13*np.exp(-r/21)+48*sat(9.4-r)))[...,None]
    return np.maximum(0,sky)


def image(rig, dim):
    x=np.linspace(X0,X1,dim,endpoint=False,dtype='f')[None,:]+.5*(X1-X0)/dim
    y=np.linspace(Y1,Y0,dim,endpoint=False,dtype='f')[:,None]-.5*(Y1-Y0)/dim
    data=np.ones((dim,dim,4),dtype='f')
    catalogue=stars(SIZE)
    if dim!=SIZE:
        # Preserve the same real stars and positions in draft renders.
        k=SIZE//dim
        catalogue=catalogue.reshape(dim,k,dim,k,3).mean(axis=(1,3))
    for j in range(0,dim,128):
        span=slice(j,j+128)
        data[span,:,:3]=strip(x,y[span],catalogue[span],rig)
    return data


def build(rig, draft):
    # The backdrop does not occlude the analytic key. It is seen by the camera,
    # glass and specular paths. Large area lights provide the sky contribution.
    dim=SIZE//2 if draft else SIZE
    data=image(rig,dim)
    sky=bpy.data.images.new('The rings',dim,dim,alpha=False,float_buffer=True)
    sky.colorspace_settings.name='Linear Rec.709'
    sky.pixels.foreach_set(data.ravel())
    sky.update()
    mat=solid('Open sky',(0,0,0))
    tree=mat.node_tree
    tex=tree.nodes.new('ShaderNodeTexImage')
    tex.image=sky
    light=tree.nodes.new('ShaderNodeEmission')
    light.inputs['Strength'].default_value=rig['strength']
    tree.links.new(tex.outputs['Color'],light.inputs['Color'])
    tree.links.new(light.outputs[0],tree.nodes['Material Output'].inputs['Surface'])
    mat.cycles.emission_sampling='NONE'
    depth=70500
    pts=[((x-WIDTH/2)*depth/FOCAL,EYE.y+(HORIZON-y)*depth/FOCAL,EYE.z-depth)
         for x,y in [(X0,Y1),(X1,Y1),(X1,Y0),(X0,Y0)]]
    back=mesh('Outer sky',pts,[(0,1,2,3)],mat)
    uv=back.data.uv_layers.new()
    for i,p in enumerate([(0,0),(1,0),(1,1),(0,1)]):
        uv.data[i].uv=p
    back.visible_shadow=False
    back.visible_diffuse=False
    return sky
