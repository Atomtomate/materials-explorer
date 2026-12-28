"""Re-sample the original ephemeris in gate pixels on a private HDR backdrop."""
import bpy
import numpy as np
from scenes.trial.sky import SIZE, X0, Y1, fbm, value, mix, rgb, sat


def _stars(image):
    """Same catalogue, colours and integrated flux, including both old spike axes."""
    rng = np.random.default_rng(495)
    x = (np.arange(-16, 16, dtype='f') + .5) / 2
    r2 = x**2 + x[:, None]**2

    def kernel(a):
        return (a * (4 / a.sum()))[..., None]  # Four samples per original pixel.

    core = kernel((1 + r2[10:22, 10:22] / .66)**-3.1)
    skirt = kernel((1 + r2 / 2.8)**-2.6)
    spike = np.exp(-x**2 / .16) * np.exp(-abs(x[:, None]) / 2.1)
    flare = 7 * skirt + (1.26 * sum(2 + 1/j for j in range(1, 7))) * kernel(spike + spike.T)
    for _ in range(12400):
        x, y = 2 * rng.integers(10, SIZE-10, 2) + 1
        r = rng.random()
        color = rgb(.67+rng.random()*.42, .81, 1)
        image[y-6:y+6, x-6:x+6, :3] += core * ((.018+.67*r**9)*color)
        if r > .936:
            light = 9*.115*skirt
            if r > .993:
                light += flare
            image[y-16:y+16, x-16:x+16, :3] += light * color


def _outpost(x, y, sky, high, day, red):
    # Keep the five original roof centres. Erode the ridge on two length scales.
    region = (x[0] > 1110) & (x[0] < 1468)
    dx, dy = x[:, region]-1289, y-389
    air, high = sky[:, region], high[:, region]
    rock = fbm(dx/12+32, dy/22+3, 3)
    ridge = dy+22-.37*abs(dx)+33*(high-.52)+8*(rock-.5)
    dark = rgb(.004,.012,.044)+day*rgb(.116,.179,.421)+red*rgb(.132,.043,.099)
    gold = rgb(.72,.263,.054)*(day+.12+red*.57)
    cliff = dark+rgb(.14,.211,.34)*(day*sat((dx+53)*.018)*high*(.76+.45*rock))[...,None]
    air = mix(air, cliff, sat(ridge)*sat(1-dy*.043))
    for pos, r, level in ((-32,4,0),(30,5,4),(-19,7,8),(15,6,6),(0,14,20)):
        u, h = dx-pos, dy+level+24
        wall = sat(r-abs(u))*sat(h+3)*sat(-dy-14)
        dome = sat(r-np.hypot(.94*h,u))*sat(1-h)
        lit = sat(.5-u/r)
        crown = np.sqrt(sat(1-(u/r)**2-(.94*h/r)**2))
        air = mix(air, dark+gold*(lit*.46)[...,None], wall)
        air = mix(air, dark+gold*(.08+lit*(1.15+.93*crown))[...,None], dome)
        air = mix(air, gold*.77, wall*sat(1.2-abs(h-1)))
        air = mix(air, gold*3.1, wall*sat(1.7-abs(h-4))*sat(np.cos(u*.81)*3))
        air = mix(air, gold, sat(1.27-abs(u))*sat(h+r*1.7)*sat(-h))
    sky[:, region] = air


def _planet(x, y, sky, horizon, day, red, glow):
    u, v = x-1068, y-266
    dx, dy = .974*u-.226*v, .226*u+.974*v
    disc = np.hypot(dx, dy)/394
    # Evaluate expensive weather only on the disc. Grazing paths veil the belts.
    mask = disc < 1.002
    z = np.sqrt(sat(1-disc[mask]**2))
    t = dy[mask]/(1+.09*z)
    a = dx[mask]
    wind = fbm((a+46*z)/88, t/39, 5)
    flow = fbm((a+wind*51)/77, (t+wind*34)/9.3, 5)
    bands = .44*wind+.32*flow+.14*np.sin(t*.153+wind*12)+.045*np.sin(t*1.72+flow*14)
    bands += .054*(value(a/22, t*.49+flow*5)-.5)
    clouds = rgb(.093,.248,.618)+sat(bands*.99-.227)[:,None]*rgb(.51,.68,.77)
    light = sat(((.87*u-.44*v)/394)[mask]+z*(day*.64-.57))**1.55
    limb = np.exp(-abs(disc-1)*32)
    body = clouds*(.035+1.44*light[:,None])*(.91+.09*z[:,None])
    body += rgb(.021,.162,.52)*limb[mask,None]
    body += rgb(.12,.27,.54)*(2.1*np.exp(-207*abs(disc[mask]-1)))[:,None]
    body = body*rgb(.68,.76,1.08)*(1-day*.21)+sky[mask]*day*.48+day*rgb(.042,.039,.127)
    body += rgb(.31,.049,.043)*red*np.broadcast_to(horizon, disc.shape)[mask,None]**2
    sky += rgb(.043,.106,.337)*limb[...,None]
    sky[mask] = mix(sky[mask], body, (1-disc[mask])*519+.5)
    if abs(v).min() > 265:
        return sky
    orbit = np.hypot(dx, dy/.102)
    rings = sat((orbit-523)*.09)*sat((723-orbit)*.076)*(1-.86*sat(1-abs(orbit-651)*.076))
    # Attenuate the finest strands where inclination compresses their spacing.
    footprint = .5*orbit / np.maximum(orbit, 1) * np.hypot(dx, dy/.102**2) / np.maximum(orbit, 1)
    rings *= .77+.16*np.sin(orbit*.229)+.066*np.sin(orbit*.69)*np.sinc(.69*footprint/(2*np.pi))+.057*np.sin(orbit*.079)
    rings *= np.where(dy>0, 1, sat((disc-1)*478+.5))
    dust = rgb(.036,.076,.193)+rgb(.69,.78,1.31)*(.25*glow+day)+red*rgb(.58,.236,.09)
    return mix(sky, dust, rings)


def _strip(x, y, stars, rig):
    day, red, glow = rig['day'], rig['after'], rig['haze']
    high = fbm(x*.009+41, y*.012, 6)
    horizon = sat((y+126)*.00202)
    veil = sat(horizon**2+.045*horizon*(1-horizon)*(high-.5))
    nebula = sat(1-abs(y-.63*x+960+high*113)*.008)
    dust = high**2+nebula*high*(.74+.48*value(x*.043, (y-.63*x)*.09+high*4))
    space = rgb(.0015,.004,.014)+rgb(.012,.029,.098)*dust[...,None]+stars*2.9
    sky = mix(space, rgb(.11,.166,.494), glow*veil)*(1-day)
    sky += mix(rgb(.008,.04,.392), rgb(.159,.512,1.48), veil)*day
    sky += rgb(1.33,.327,.137)*(horizon**4*red)[...,None]
    if abs(y-266).min() < 620:
        sky = _planet(x, y, sky, horizon, day, red, glow)
    if glow and y.max() > 26:
        wisps = sat((high-.54)*3)*sat((y-102+58*high)*.007)
        wisps *= .79+.39*value(x/39, y/4+.018*x+high*4)
        sky = mix(sky, rgb(.25,.419,.8)+day*rgb(.83,.88,1.2)+red*rgb(1,.129,.054), wisps*.47*glow)
    for i, (base, scale) in enumerate(((329,71),(409,87),(443,104),(507,121))):
        if i == 1 and y.max() > 305 and y.min() < 417:
            _outpost(x, y, sky, high, day, red)
        if y.max() < base-scale*.78-42:
            continue
        noise = fbm(x/scale+43*i, y/scale*1.27, 6)
        bank = y-base+(noise-.53)*scale*1.46+38*np.sin(x/340+i*8)
        # Cover a similar *screen* distance on both steep and shallow faces.
        slope = np.hypot(*np.gradient(bank)) * 2
        edge = sat(.5+bank/np.hypot(2.1, slope*(1.8-.22*i)))
        edge = edge*edge*(3-2*edge)
        curl = value(x/(scale*.12)+noise*3, y/(scale*.085)+i*17)
        shade = sat(.83-bank*.013+(noise-.48)*1.9+(.055+.019*i)*(curl-.5))
        cloud = mix(rgb(.016,.038,.102)+day*rgb(.21,.331,.62),
                    rgb(.061,.098,.21)+day*rgb(1.35,1.48,1.7), shade)
        cloud += red*rgb(1.75,.569,.193)*(shade**3)[...,None]
        cloud += rgb(1,.685,.473)*(.88*glow*np.exp(-abs(bank)*.183)*(.88+.24*curl))[...,None]
        sky = mix(sky, cloud, edge*(.154+.81*glow))
    if rig['sunPixel']:
        sx, sy = rig['sunPixel']
        r = np.hypot(x-sx,y-sy)
        disc = sat(9.4-r)*(.88+.18*np.sqrt(sat(1-(r/9.4)**2)))
        solar = .088*np.exp(-r/188)+.96*np.exp(-r/52)+13*np.exp(-r/21)+48*disc
        sky += rgb(1,.425,.087)*(rig['disc']*solar)[...,None]
    return sky


def apply(scene, materials):
    rig = materials['_sky']
    plane = scene.objects['Outer sky']
    dim = 2*SIZE
    data = np.zeros((dim, dim, 4), dtype='f')
    _stars(data)
    data[:,:,3] = 1
    offset = (np.arange(dim, dtype='f')+.5)/2
    x, y = X0+offset[None,:], Y1-offset[:,None]
    # One row of overlap on each side for centred cloud gradients. Keep the
    # original star input in the overlap until the next strip has consumed it.
    for j in range(0, dim, 64):
        a, b = max(0, j-1), min(dim, j+65)
        strip = _strip(x, y[a:b], data[a:b,:,:3], rig)
        data[j:j+64,:,:3] = strip[j-a:j-a+64]
    image = bpy.data.images.new('Observatory sky', dim, dim, alpha=False, float_buffer=True)
    image.colorspace_settings.name = 'Linear Rec.709'
    image.use_half_precision = True
    image.pixels.foreach_set(data.ravel())
    image.update()
    mat = plane.active_material.copy()
    tex = next(n for n in mat.node_tree.nodes if n.type == 'TEX_IMAGE')
    tex.image, tex.interpolation, tex.extension = image, 'Cubic', 'EXTEND'
    plane.active_material = mat
    changed = ['sky-plane','sky-gradient','stellar-dust','star-field','planet',
               'planet-belts','planet-rings','cloud-banks','ridge','distant-observatory']
    if rig['haze']:
        changed.append('high-cloud')
    if rig['sunPixel']:
        changed.append('sun-disc')
    return {key: [plane.name] for key in changed}
