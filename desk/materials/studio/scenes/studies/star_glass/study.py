"""An alternative upper assembly for 02 · Star glass. Units are mm and degrees."""
from math import cos, sin, tau, pi, radians, degrees, asin, acos, isfinite
from random import Random

from mathutils import Vector as V, Matrix
from studio import solid
from scenes.trial.instrument import CENTER, BASE
from scenes.trial.workshop import UP, FRONT, RIGHT
from library.trial.window import Finish, alloy
from scenes.studies.star_glass.parts import Parts, link, direction, profile
from scenes.studies.star_glass.celestial import paints, cut_glass, celestial_chart
from scenes.studies.star_glass.trunnion import bearings

DEFAULTS = {'readingDeg': 34.6, 'scale': 'ink', 'cut': 'table'}
AXIS = V((-.26,.903,.365)).normalized()
ZERO = (FRONT-AXIS*FRONT.dot(AXIS)).normalized()
EAST = AXIS.cross(ZERO)
ARBOR = V((-.723,.083,.681)).normalized()
LEFT = V((-.723,0,.681)).normalized()
FACE = UP.cross(LEFT)
START = -26


def resolve(settings=None):
    if settings is None:
        settings = {}
    if not isinstance(settings,dict):
        raise ValueError('Expected a flat settings object')
    for k in settings:
        if k not in DEFAULTS:
            raise ValueError('Unknown star glass setting '+str(k))
    values = {**DEFAULTS,**settings}
    a = values['readingDeg']
    if (type(a) not in (int,float) or not 0 <= a <= 50 or
            not isfinite(a) or round(a,1) != a):
        raise ValueError('readingDeg must be 0 to 50 in tenths of a degree')
    for k,options in [('scale',('ink','brass')),('cut',('table','prism'))]:
        if values[k] not in options:
            raise ValueError(f'{k} must be one of {options}')
    return values


def finishes(m, settings):
    s = dict(m)
    s['ivory'] = solid('SG · bone inlay',(.94,.77,.45),.09,.34)
    s['oxide'] = solid('SG · black oxide',(.004,.009,.018),.21,.41)
    s['red'] = solid('SG · garnet',(.43,.006,.003),.26,.19,.56)
    s['satin'] = alloy('SG · turned brass',(.79,.456,.144),(.38,.178,.035),.31)
    s['plate'],s['figures'] = (s['oxide'],s['ivory']) if settings['scale']=='ink' else (s['satin'],s['oxide'])
    # Two faces of a closed wall. Keep the low-angle flash at the rim and suppress
    # secondary images of the pair at normal incidence.
    g = Finish('SG · blue flint')
    pane = g.node('BsdfTransparent',(.866,.937,1,1)).outputs[0]
    silver = g.node('BsdfAnisotropic',(.59,.83,1,1),.065).outputs[0]
    lens = g.node('BsdfGlass',(.68,.87,1,1),.022,1.49).outputs[0]
    # The visible cut uses a symmetric grazing ramp. It also works on the inward
    # skin, where treating a transparent ray as refracted gave duplicate stars.
    cosine = g.math('ABSOLUTE',g.dot(g.geo['Incoming'],g.geo['Normal']))
    f = g.math('POWER',g.linear(cosine,-1,1,True),2.45)
    mix = g.node('MixShader',g.linear(f,.4,.009,True),pane,lens).outputs[0]
    result = g.node('MixShader',g.linear(f,.92,.006,True),mix,silver).outputs[0]
    # The rear cap has a translucent blue wash. It attenuates the back half of
    # the equator behind the two luminous reticles without coating the front.
    depth = g.add(g.dot(g.object,(0,0,-1)),CENTER.z)
    wash = g.mul(g.linear(depth,1/45,-.58,True),.40)
    backing = g.node('BsdfDiffuse',(.022,.065,.187,1),.29).outputs[0]
    g.wire(g.out.inputs['Surface'],g.node('MixShader',wash,result,backing).outputs[0])
    s['cover'] = g.material
    return s





def binary(p):
    def route(t):
        # The lead comes through the seat behind each opal. Keep the end
        # fittings clear in projection and curve forward between the two.
        rise = 12*sin(pi*t)
        if 'pearl' in p.m:
            rise = rise*sin(pi*t)-3*sin(tau*t)
        return CENTER + V((-27+86*t,-2+31*t+7*sin(pi*t),30+rise))
    p.line('ephemeris',[route(i/72) for i in range(73)],.083,'dust')
    for t in (0,1):
        star = route(t)
        bead = p.bead('binary'+str(t),star,5.95,'star',96 if 'pearl' in p.m else 48)
        if 'primary' in p.m:
            bead.data.materials[0] = p.m['secondary' if t else 'primary']
        if 'pearl' in p.m:
            from .optics import collet
            collet(p,star,t)
            continue
        for i,(axis,r) in enumerate([(UP,14),(RIGHT,23)]):
            p.line('ray%d.%d'%(t,i),[(*(star-axis*r),.02),(*star,1),(*(star+axis*r),.02)],.39,'star')
        # Open gold reticles bracket the original luminous positions.
        for j in range(4):
            path = [star+direction(RIGHT,UP,11+j*90+k*68/18)*(10.8 if not t else 9.3) for k in range(19)]
            p.line('reticle%d.%d'%(t,j),path,.37,'gold')
    for i in range(1,26):
        detail = 'pearl' in p.m
        t = .103+.794*i/26 if detail else i/26
        marker = p.bead('minute%d'%i,route(t),.74 if i%5 else 1.33,'dust',40 if detail else 12)
        if detail:
            marker.data.materials[0] = p.m['pearl']
    rng = Random(344)
    for i in range(173):
        q = V(tuple(rng.uniform(-1,1) for _ in range(3)))
        if q.length < 1:
            p.bead('dust%d'%i,CENTER+q*94,rng.uniform(.25,.68),'dust',24 if 'pearl' in p.m else 8)


def seat(p):
    """Receiving sleeve over the press spindle and a flattened underside on the crystal."""
    p.band('socket',UP,[(25.5,204),(26,204.5),(26,207),(24.4,208.3),(23.7,210),
                         (23.7,224),(23.1,226),(22,229),(18.4,229),(18.4,204)],'bronze',BASE,128)
    p.ring('rim',BASE+UP*206.9,UP,25.9,.68,'gold')
    p.ring('lip',BASE+UP*226,UP,23,.88,'gold')
    p.turn('cap',UP,[(229,22),(230,22),(231,21)],'satin',BASE)
    p.turn('pad',UP,[(231,21),(232,21),(233,19.5)],'satin',BASE+RIGHT*16)
    p.pin('gasket',BASE+RIGHT*16+UP*233,BASE+RIGHT*16+UP*234,18.75,'black',.15)
    p.prism('saddle',BASE,RIGHT,FRONT,[(-20,-8),(-12,-19),(21,-19),(32,-13),
                                      (34,0),(32,13),(21,19),(-12,19),(-20,8)],-231.7,-229.6,'brass',.6)
    # Fork carries the lower end of the blue arc out past the escapement.
    outline = [(30.5,-116),(42,-117),(56,-115),(64,-109),(75,-119),(68,-134),
               (60,-136),(43,-130),(30.5,-129)]
    p.prism('fork',CENTER,LEFT,UP,outline,-9,9,'satin',1.25)
    leaf = [(32,-119),(46,-120),(59,-116),(64,-126),(60,-132),(43,-127),(32,-126)]
    p.prism('fork-inlay',CENTER,LEFT,UP,leaf,-9.36,-8.7,'blue',.21)
    p.line('rolled-edge',[CENTER+LEFT*x+UP*y+FACE*9.31 for x,y in leaf],.47,'gold',True)
    p.arc('shoe',LEFT,UP,-62.2,-59,profile(141.4,157.5,-11.4,11.4,.95),'satin',.48)
    for i,t in enumerate([-61.9,-59.4]):
        p.arc('lip%d'%i,LEFT,UP,t,t+.3,profile(141.3,157.6,-11.7,11.7,.98),'gold',.09,.12)
    for i,(x,y) in enumerate([(37,-123),(59,-124)]):
        p.screw('bolt%d'%i,CENTER+LEFT*x+UP*y+FACE*9.36,FACE,2.52,25+61*i)


def yoke(p):
    def span(t,r=149.5):
        return CENTER+direction(LEFT,UP,t)*r
    p.arc('web',LEFT,UP,-61,98,profile(142.35,156.55,-9.6,9.6,.84),'satin')
    for sign in (-1,1):
        z = sign*9.6
        p.arc('enamel'+str(sign),LEFT,UP,-60.8,97.8,profile(144.35,154.65,z-.48,z+.48,.24),'blue')
    p.arc('spine',LEFT,UP,-60.7,97.7,profile(156.4,156.8,-7.45,7.45,.14),'blue')
    for i,r in enumerate([143.46,155.45]):
        p.arc('moulding%d'%i,LEFT,UP,-61,98,profile(r-1.11,r+1.11,-11.02,-8.4,.51),'gold')
        samples = 720 if p.fine else 240
        p.line('reveal%d'%i,[span(-61+159*j/samples,r)+FACE*11 for j in range(samples+1)],.266,'bronze')
    # A string of punched diamonds on the crown-facing land. On the outside
    # edge the bright cuts alternate with the darker cobalt between the rails.
    for sign in (-1,1):
        p.arc('gilt-edge'+str(sign),LEFT,UP,-60.7,97.7,
              profile(156.2,157.15,sign*6.33-.65,sign*6.33+.65,.28),'gold')
    spine = []
    for t in range(-58,97,5):
        if -33<t<-19 or -6<t<15:
            continue
        spine.append([span(t+s,156.77)+FACE*z for s,z in [(-1.6,0),(0,3.8),(1.6,0),(0,-3.8)]])
    p.strokes('rope',spine,.45,'gold',True)
    cuts = []
    for t in range(-58,97):
        if -33<t<-19 or -9<t<18:
            continue
        a = direction(LEFT,UP,t)
        length = 4 if t%10==0 else 2.95 if t%5==0 else 1.25
        cuts.append([span(t,154.1)+FACE*10.08,span(t,154.1-length)+FACE*10.08])
    p.strokes('divisions',cuts,.163,'ivory')
    for t in [-51,-40,24,46,68,90]:
        p.screw('rivet'+str(t),span(t,148)+FACE*10.09,FACE,2.16,18+t*2)
    for t in [35,57,79]:
        # Eight-point echo of the gold-leaf stars on the press below.
        outline = [(cos(i*pi/8)*r,sin(i*pi/8)*r)
                   for i in range(16) for r in [1.01 if i%2 else 3.65 if i%4==0 else 2.1]]
        a = direction(LEFT,UP,t)
        p.prism('inlay%d'%t,span(t,148.8),a,FACE.cross(a),outline,10.06,10.23,'gold',.052)
    axis = direction(LEFT,UP,98)
    p.turn('pole',axis,[(141,8),(142,10),(155,11),(157,10.5),(159,7),(163,6),(164,9.2),
                        (165,10),(170,10),(172,8),(173,4)],'satin')
    p.turn('pole-skirt',axis,[(147,10.7),(149,13),(154,14),(156,13.2),(157,10.3)],'bronze')
    p.ring('pole-roll',CENTER+axis*154.2,axis,13.89,.88,'gold')
    p.wheel('polar-ring',CENTER+axis*165,axis,12.5,5,32,'gold')
    p.ring('fillet',CENTER+axis*160,axis,6.85,.64,'gold')
    p.bead('pole-stone',CENTER+axis*174,4.2,'red')


def hoops(parts):
    """The elevation hoop is a pierced box with opposed tongues into the sockets.
    Two narrow runners and one blued strap complete the inner cage.
    """
    for i,(normal,r,width,depth) in enumerate([((.62,.42,.83),139,14.4,4.9),
            ((.07,.42,.71),132,7.8,3.8),((.55,.62,.18),126,4.7,3.3),((.11,.48,-.96),120,5.1,3.5)]):
        p = parts('hoop.'+str(i+1))
        normal = V(normal)
        n = (normal-ARBOR*normal.dot(ARBOR)).normalized()
        h = width/2
        q = n.cross(ARBOR)
        recess = degrees(asin(5.15/r))
        for start in [0,180]:
            lo,hi = start+recess,start+180-recess
            if i==0:
                # Deep viewing slots are actual openings between two lathed rails.
                for j in (-1,1):
                    edge = sorted([j*h,j*(h-3.6)])
                    p.arc(('rim%d' if j==1 else 'rail%d')%start,ARBOR,q,lo,hi,
                          profile(r-depth,r,*edge,.55),'satin',pitch=1.1)
                    p.arc('line%d.%d'%(start,j),ARBOR,q,lo,hi,
                          profile(r-3.15,r-1.6,*sorted([j*(h-.17),j*(h+.19)]),.15),'oxide',pitch=1.1)
                    samples = 24 if p.fine else 12
                    lip = [(r-.24+.67*cos(tau*k/samples),j*(h-.84)+.67*sin(tau*k/samples)) for k in range(samples)]
                    p.arc('lip%d.%d'%(start,j),ARBOR,q,lo,hi,lip,'gold',pitch=1.1)
                for k in range(19):
                    t = start+k*10
                    a,b = max(lo,t-(4.8 if k==18 else 1.56)), min(hi,t+(4.8 if k==0 else 1.56))
                    p.arc('bridge%d.%d'%(start,k),ARBOR,q,a,b,profile(r-depth+.1,r+.1,-4,4,.27),
                          'satin',.19)
                    if 0<k<18:
                        d = direction(ARBOR,q,t)
                        p.pin('button%d'%t,CENTER+d*138.7,CENTER+d*139.65,2.4,'bronze')
                        p.pin('pin%d'%t,CENTER+d*139.5,CENTER+d*140.13,1.52,'gold')
                continue
            p.arc('rim%d'%start,ARBOR,q,lo,hi,profile(r-depth,r,-h,h,.48),
                  ('','satin','gold','brass')[i],pitch=1.2)
            if i==1:
                p.arc('stripe%d'%start,ARBOR,q,lo,hi,profile(r-.13,r+.23,-2.62,2.62,.12),'oxide',pitch=1.2)
                for j in (-1,1):
                    p.arc('lip%d.%d'%(start,j),ARBOR,q,lo,hi,profile(r-.36,r+.51,
                          j*3.2-.44,j*3.2+.44,.25),'gold',pitch=1.2)
            elif i==3:
                p.arc('recess%d'%start,ARBOR,q,lo,hi,profile(r-.16,r+.18,-1,1,.14),'blue',pitch=1.2)
        if i==1:
            paths = [[CENTER+direction(ARBOR,q,t)*132.26+n*z for z in (-2.15,2.15 if t%10==0 else .03)]
                     for t in range(0,360,2) if 2<t%180<178]
            p.strokes('cuts',paths,.215,'ivory')


def attachment(p):
    # The only intersection of the blue frame and the equatorial plane on this arc.
    d = FACE.cross(AXIS).normalized()
    pos = CENTER + d*150
    p.turn('sleeve',d,[(141,8),(142.4,11),(154,11),(155,10),
                      (157,9),(158,8),(159.65,8)],'satin')
    p.turn('face',FACE,[(7,9),(9.5,10.5),(11,10.5),(12.3,9),(13,8)],'bronze',pos)
    p.ring('surround',pos+13*FACE,FACE,7.2,.74,'gold')
    p.screw('bolt',pos+13*FACE,FACE,4.25,74)


def ticks(p, moving=False):
    verts,faces = [],[]
    for i in range(11 if moving else 360):
        d = direction(ZERO,EAST, i*.9 if moving else i+START)
        tangent = AXIS.cross(d)
        w = .34 if i%10==0 else .233 if i%5==0 else .146
        if moving:
            a = -13.1 if i%5==0 else -11.33
            b = -8.67
        else:
            a = -7.52
            b = -1.55 if i%10==0 else -2.95 if i%5==0 else -4.65
        k = len(verts)
        for r in ((166.15,166.32) if moving else (165.93,166.101)):
            verts.extend(CENTER+d*r+tangent*x+AXIS*y for x,y in [(-w,a),(w,a),(w,b),(-w,b)])
        faces.extend((k+j,k+(j+1)%4,k+4+(j+1)%4,k+4+j) for j in range(4))
        faces.extend([(k+3,k+2,k+1,k),(k+4,k+5,k+6,k+7)])
    p.solid('ticks',verts,faces,'oxide' if moving else 'figures')


def equator(p, guide, roll=False):
    p.band('rim',AXIS,profile(159,165,-8,9,.48),'satin',steps=512)
    p.band('face',AXIS,profile(164.96,166,-8,7.65,.18),'plate',steps=512)
    p.band('shoulder',AXIS,[(159.1,7.9),(166.2,7.9),(166.2,10.1),(165.85,10.6),
                           (164.5,10.6),(164.2,10.3),(160.1,10.3),(159.1,9.71)],'satin',steps=448)
    p.ring('wire',CENTER+AXIS*8.08,AXIS,165.99,.64,'gold',448)
    if roll:
        # A continuous hollow-ground channel between the rolled beads.
        cove = [(166.225+.115*(2*i/16-1)**2,8.56+1.57*i/16) for i in range(17)]
        section = [(166.06,8.48),(166.27,8.48),*cove,(166.26,10.19),(166.06,10.19)]
    else:
        section = profile(166.06,166.3,8.52,10.13,.09)
    p.band('recess',AXIS,section,'bronze',steps=448)
    p.ring('top-wire',CENTER+AXIS*10.4,AXIS,165.8,.58,'gold',448)
    # A continuous alternating engine-turned line on the exposed upper land.
    for i in (-1,1):
        step = 2 if p.fine else 1
        points = [CENTER+direction(ZERO,EAST,k*.25/step)*(162.18+i*1.35*sin(tau*k/(24*step)))+AXIS*10.31
                  for k in range(1440*step)]
        p.line('engine'+str(i),points,.225,'bronze',True)
    p.band('line',AXIS,profile(165.94,166.09,6.65,6.95,.055),'figures',steps=512)
    # Underside guide. The slider has both a return lip and a closed bottom.
    guide.band('track',AXIS,[(160.7,-11.6),(164.3,-11.6),(164.3,-10),(163.4,-10),
                           (163.4,-8),(161.6,-8),(161.6,-10),(160.7,-10)],'bronze',steps=512)
    # The travel limits leave .65 degree of overrun before the safety abutments.
    for sign,ang in [(-1,-31.2),(1,38.2)]:
        guide.arc('stop'+str(sign),ZERO,EAST,ang-1.25,ang+1.25,profile(159.5,165.6,-16.5,-11.35,.4),
                  'satin',.12,.3)
        d = direction(ZERO,EAST,ang)
        guide.screw('anchor'+str(sign),CENTER+d*165.6-AXIS*14,d,1.3,21)
    ticks(p)
    for i in range(0,360,10):
        d = direction(ZERO,EAST,START+i)
        p.legend('number%d'%i,str(i),CENTER+AXIS*2.35,AXIS.cross(d),AXIS,166.019,8.45,'figures')
        d = direction(ZERO,EAST,START+i+5)
        if roll:
            from .lettering import rise, slope
            y = (AXIS+d*float(slope(2.1))).normalized()
            datum = CENTER+d*(166+float(rise(2.1)))+AXIS*2.1
            p.prism('diamond%d'%i,datum,AXIS.cross(d),y,[(0,-2.06),(1.05,0),(0,2.06),(-1.05,0)],
                    -.19,.092,'gold',.03)
        else:
            p.prism('diamond%d'%i,CENTER+d*166,AXIS.cross(d),AXIS,[(0,.04),(1.05,2.1),(0,4.16),(-1.05,2.1)],
                    -.035,.087,'gold',.03)


def slider(p):
    # Model at the zero direction. One rigid transform moves the entire carriage.
    section = [(159,-18.5),(165.5,-18.5),(166,-18),(166,-8.35),(163.7,-8.35),
               (163.7,-9.7),(164.6,-9.7),(164.6,-11.9),(160.4,-11.9),(160.4,-9.7),
               (161.3,-9.7),(161.3,-8.35),(159,-8.35)]
    p.arc('carriage',ZERO,EAST,-3.3,12.3,section,'satin',.12,.35)
    p.arc('register',ZERO,EAST,-.93,10.05,profile(165.81,166.22,-17.45,-8.44,.15),'ivory',.054,.32)
    ticks(p,True)
    p.arc('foot',ZERO,EAST,-3.1,12.1,profile(165.8,166.33,-18.2,-17.64,.12),'gold')
    for i in [0,5,10]:
        d = direction(ZERO,EAST,i*.9)
        p.legend('number%d'%i,str(i),CENTER-AXIS*15.3,AXIS.cross(d),AXIS,166.24,4.44,'oxide')
    for i in [-2,11]:
        d = direction(ZERO,EAST,i)
        p.screw('bolt%d'%i,CENTER+d*166-AXIS*13.4,d,1.92,23+i*3)
    index = p.prism('index',CENTER+ZERO*166.22,EAST,AXIS,[(-1.88,-13.1),(0,-8.49),(1.88,-13.1)],-.03,.29,'red',.052)
    if 'register-red' in p.m:
        index.data.materials[0] = p.m['register-red']
    pos = CENTER+ZERO*162.55
    p.turn('lock',-AXIS,[(18.5,3),(19.55,3.23),(20.15,4.3),(23.1,4.3),(24,3.74)],'satin',pos)
    p.wheel('knob',pos-AXIS*20.2,-AXIS,4.87,2.9,18,'gold')
    p.bead('ruby',pos-AXIS*24,2.68,'red')


def build(m, settings=None):
    """Drop-in for instrument.mount inside the caller's 02 · Star glass section."""
    return _assemble(m,settings)


def _assemble(m, settings, *, omit=None, fine=True, crown=True, coated=True, opal=True, turned=True,
              detail=True, feed=False, finish_test='final'):
    """The plate runner can omit one treatment for a matched design trial."""
    values = resolve(settings)
    s = finishes(m,values)
    paints(s)
    if crown:
        from .optics import dielectric
        dielectric(s,coated)
    if opal:
        from .optics import stars
        stars(s,detail)
    if turned:
        from .machined import finish
        finish(s, rubbed=omit!='wear', detail=detail or feed)
        if detail:
            from .optics import cabochon
            s['cabochon'] = cabochon()
            from .enamel import bind
            bind(s,AXIS,values)
    root = link('SG · Transit')
    root['componentId'] = 'nocturne.star-glass.transit@1'
    for k,value in values.items():
        root[k] = value
    def part(key):
        return Parts(s,root,key,CENTER,fine=fine)
    cut_glass(part('globe'),values['cut'],omit!='facets')
    binary(part('stars'))
    if omit!='chart':
        celestial_chart(part('stars'),quiet=omit!='quiet')
    seat(part('seat'))
    yoke(part('yoke'))
    hoops(part)
    bearings(part('bearing'),part('crown'),part('poise'),rubbed=omit!='wear')
    attachment(part('clamp'))
    roll = detail and finish_test in ('rolled','glaze','pins','final')
    equator(part('equator'),part('guide'),roll)
    joint = link('SG · Transit carriage')
    joint.parent = root
    joint['jointId'] = 'equator.slide'
    joint['readingDeg'] = values['readingDeg']
    slider(Parts(s,joint,'vernier',CENTER,fine=fine))
    if detail:
        from .lettering import engrave
        engrave(root,roll,finish_test=='final')
        if finish_test in ('glaze','pins','final'):
            from .glaze import apply
            apply(root,values)
            if finish_test in ('pins','final'):
                from .glaze import highlights
                highlights(root,values,finish_test=='final')
    rotation = Matrix.Rotation(radians(values['readingDeg']+START),4,AXIS)
    joint.matrix_basis = Matrix.Translation(CENTER) @ rotation @ Matrix.Translation(-CENTER)
    return root
