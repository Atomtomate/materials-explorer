"""An optional rain-darkened facing and a brass seat for the inner turn.

Call build(scene) after the reader bracket and quay are fitted. No changes to
the bare planks, the locker, its lamp, the shutter or the light sources.
"""
from math import atan2, cos, radians, sin, tau
from random import Random

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from .frame import cast
from .joinery import Z, collection
from .paint import finish, material
from .inventory.metal import screw

_TITLE = 'Wetfoot · '
_COORD = 'stave_metres'
_CORD = 'laid_hemp'
_N = 494
_SIDES = 7
_WRAP = _N*_SIDES
_HEMP = .4912
_NUMBER = 7


def _oak():
    """One local grain field carries colour, open pores, wear and wetness."""
    m,g = material(_TITLE+'Quartered oak')
    wood = g.add('BsdfPrincipled')
    attr = g.add('Attribute','Metres across each stave, height, cut',0)
    attr.attribute_name = _COORD
    pt = attr.outputs['Vector']
    xyz = g.add('SeparateXYZ','Sapwood')
    g.link(pt,xyz.inputs[0])
    x,z,tone = g.place(xyz).outputs
    op,vec = g.op,g.vec
    width = op('ABSOLUTE',x)
    edge = g.smooth(width,.030,.039,'Worn beading')
    plank = op('FRACT',tone)
    turn = g.noise(vec('MULTIPLY',pt,(1.,.317,1.)),15.8,3.8,.58,.44,'Growth')
    warp = op('MULTIPLY_ADD',turn,.022,x)
    fibre = vec('ADD',vec('MULTIPLY',pt,(1.,.094,1.)),
                vec('SCALE',(1.,0.,0.),op('MULTIPLY',turn,.015)))
    vein = g.noise(fibre,57.,4.7,.564,.34,'Grain')
    pore = g.noise(vec('MULTIPLY',pt,(1.,.13,1.)),226.,2.8,.63,.41,'Capillaries')
    ring = op('SINE',op('MULTIPLY_ADD',warp,485.,op('MULTIPLY',vein,3.77)))
    cut = op('MULTIPLY_ADD',ring,.061,op('MULTIPLY_ADD',vein,.54,
             op('MULTIPLY_ADD',pore,.26,op('MULTIPLY',turn,.20))))
    timber = g.ramp(cut,[(.201,(.053,.014,.006)),(.377,(.166,.047,.016)),
                    (.515,(.339,.125,.043)),(.588,(.267,.087,.033)),
                    (.681,(.48,.224,.082)),(.82,(.647,.36,.15))],'Heartwood')
    oak = vec('SCALE',timber,op('MULTIPLY_ADD',plank,.611,.694))
    oak = g.mix(op('MULTIPLY',edge,.21),oak,(.441,.239,.116),'Worn arris')
    # The wet heel creeps highest where runoff follows grain and joints.
    film = g.noise(vec('MULTIPLY',pt,(1.,.34,1.)),34.,3.4,.613,.53,'Rain tracks')
    height = op('MULTIPLY_ADD',turn,-.118,op('MULTIPLY_ADD',film,-.084,z))
    wet = op('MAXIMUM',g.smooth(height,.088,.012,'Wet heel'),
             g.smooth(op('MULTIPLY_ADD',edge,.111,film),.538,.718,'Damp runs'))
    bloom = op('MULTIPLY',g.smooth(height,-.029,.025),g.smooth(height,.09,.034))
    bloom = op('MULTIPLY',op('MULTIPLY',edge,bloom),g.smooth(pore,.469,.702))
    dry = g.mix(wet,oak,vec('SCALE',oak,.476),'Water in the grain')
    g.link(g.mix(bloom,dry,(.768,.681,.502),'Salt caught in the joint'),wood.inputs['Base Color'])
    rough = op('MULTIPLY_ADD',pore,.257,op('MULTIPLY_ADD',wet,-.241,.393))
    g.link(op('MULTIPLY_ADD',bloom,.17,rough),wood.inputs['Roughness'])
    g.link(op('MULTIPLY_ADD',op('MULTIPLY',wet,op('SUBTRACT',1.,bloom)),.731,.074),wood.inputs['Coat Weight'])
    g.link(op('MULTIPLY_ADD',wet,-.157,.232),wood.inputs['Coat Roughness'])
    wood.inputs['Coat IOR'].default_value = 1.333
    bump = g.add('Bump','Raised summer growth')
    g.link(op('MULTIPLY_ADD',pore,.32,cut),bump.inputs['Height'])
    bump.inputs['Distance'].default_value = .0027
    bump.inputs['Strength'].default_value = .391
    normal = g.place(bump).outputs[0]
    g.link(normal,wood.inputs['Normal'])
    coat = g.add('Bump','Water rounds the upper edges')
    coat.inputs['Strength'].default_value = .214
    coat.inputs['Distance'].default_value = .00135
    g.link(cut,coat.inputs['Height'])
    g.link(g.place(coat).outputs[0],wood.inputs['Coat Normal'])
    g.finish(g.place(wood))
    return m


def _line():
    m,g = material(_TITLE+'Soaked hemp')
    flax = g.add('BsdfPrincipled')
    attr = g.add('Attribute','Fibre and lay',0)
    attr.attribute_name = _CORD
    q = attr.outputs['Vector']
    xyz = g.add('SeparateXYZ')
    g.link(q,xyz.inputs[0])
    x,y,tone = g.place(xyz).outputs
    twist = g.op('SINE',g.op('MULTIPLY_ADD',x,153.,
                   g.op('MULTIPLY',y,361.)))
    strand = g.noise(g.vec('MULTIPLY',q,(.127,1.,1.)),213.,3.1,.671,.28,'Hemp')
    scuff = g.noise(q,44.,3.5,.51,.51,'Damp bundles')
    grain = g.op('MULTIPLY_ADD',strand,.522,g.op('MULTIPLY_ADD',twist,.112,
              g.op('MULTIPLY',scuff,.478)))
    raw = g.ramp(grain,[(.17,(.118,.041,.016)),(.43,(.431,.194,.069)),
                 (.623,(.81,.49,.234)),(.845,(.936,.772,.466))],'Bleached and rubbed')
    g.link(g.vec('SCALE',raw,g.op('MULTIPLY_ADD',tone,.124,.789)),flax.inputs['Base Color'])
    g.link(g.op('MULTIPLY_ADD',scuff,-.337,.652),flax.inputs['Roughness'])
    flax.inputs['Sheen Weight'].default_value = .215
    flax.inputs['Coat Weight'].default_value = .13
    flax.inputs['Coat Roughness'].default_value = .183
    bump = g.add('Bump','Strands under tension')
    g.link(grain,bump.inputs['Height'])
    bump.inputs['Distance'].default_value = .0011
    bump.inputs['Strength'].default_value = .425
    g.link(g.place(bump).outputs[0],flax.inputs['Normal'])
    g.finish(g.place(flax))
    return m


def _palette():
    def metal(name,base,rough,low,patina=None,relief=.00025):
        return finish(_TITLE+name,base,rough,.937,low=low,patina=patina,
                      pattern=27.3,relief=relief,coat=.19)
    return dict(
        timber=_oak(), hemp=_line(),
        brass=metal('Drawn brass',(.74,.367,.117),.274,(.147,.038,.007),(.025,.121,.092)),
        gold=metal('Lapped rim',(.96,.596,.226),.171,(.502,.198,.049),relief=.000106),
        oxide=metal('Old bronze',(.289,.097,.023),.397,(.046,.012,.007),(.032,.128,.088)),
        copper=metal('Copper tally',(.586,.164,.052),.227,(.177,.032,.011),(.087,.216,.139)),
        inset=finish(_TITLE+'Countersunk face',(.022,.056,.067),.294,.405,coat=.27),
        salt=finish(_TITLE+'Sheltered salt',(.796,.74,.669),.687,low=(.398,.326,.219),
                    pattern=208.,relief=.00062),
        fibre=finish(_TITLE+'Light hemp',(.72,.441,.197),.571,low=(.261,.096,.043),
                     pattern=177.,relief=.00032),
    )

def _rad(a):
    return Vector((sin(a),-cos(a),0.))


def _arc(h,key,a,b,profile,count,rounded=False):
    """Clockwise radius and height profiles around a part of the drum."""
    h.stack(key,[[r*_rad(a+(b-a)*j/count)+z*Z for r,z in profile]
                 for j in range(count+1)],soft=rounded)


def _boards(group,m):
    h = cast(group,m,_TITLE+'Staves')
    coords = []
    rng = Random(53479)
    for i in range(-9,9):
        # The lower access rebate and the stationary foot of the reader stay
        # exposed. The far side and the whole sun slot keep their old surface.
        a,b = i*10.,(i+1)*10.
        cuts = [a]+[v for v in (-43.05,-33.5,-22.18,22.18) if a<v<b]+[b]
        phase = i+10+rng.uniform(.09,.91)
        r = rng.uniform(.46215,.46347)
        for start,end in zip(cuts,cuts[1:]):
            middle = .5*(start+end)
            spans = ((.844,1.159),)
            if abs(middle)<22.18:
                spans = ((.844,.9015),(1.1367,1.159))
            if -43.05<middle< -33.5:
                spans = ((.844,1.033),(1.129,1.159))
            for z0,z1 in spans:
                rings = []
                lo,hi = radians(start+.103),radians(end-.103)
                for f in (0.,.018,.047,.29,.51,.73,.955,.982,1.):
                    t = lo+(hi-lo)*f
                    edge = min(f,1.-f)
                    radius = r-.00141*max(0.,1.-edge/.047)**2
                    radius += .00024*sin(49.*t+phase)
                    profile = ((.45924,z0),(.45924,z1),(radius-.0006,z1),
                               (radius,z1-.00103),(radius,z0+.0011),(radius-.0006,z0))
                    rings.append([size*_rad(t)+z*Z for size,z in profile])
                    coords.extend(val for _,z in profile
                                  for val in ((t-radians(a+5.))*.46,z-.844,phase))
                h.stack('timber',rings,soft=False)
    obj = h.finish()
    obj.data.attributes.new(_COORD,'FLOAT_VECTOR','POINT').data.foreach_set('vector',coords)
    obj.data.update()
    return obj


def _seat(group,m):
    """A sloping bronze shelf with a scarf at each end and a lighter rolled edge."""
    h = cast(group,m,_TITLE+'Rope seat')
    cross = ((.459,.844),(.459,.8625),(.465,.8625),(.47,.8566),(.482,.8541),
             (.499,.8538),(.507,.856),(.513,.86),(.517,.86),(.519,.857),
             (.519,.848),(.514,.843),(.503,.842),(.491,.842),(.473,.844))
    rows = []
    for i in range(97):
        a = radians(i-48.)
        end = min(i,96-i)
        scale = .22+.78*min(1.,end/4.)
        rows.append([(.459+(r-.459)*scale)*_rad(a)+(.842+(z-.842)*scale)*Z
                     for r,z in cross])
    h.stack('brass',rows,soft=True)
    for r,z,width,key in ((.5172,.8581,.00255,'gold'),(.5171,.8471,.00148,'oxide')):
        h.wire(key,[_rad(radians(i))*r+z*Z for i in range(-44,45)],width,10)
    for sign in (-1,1):
        a = radians(sign*27.4)
        n = _rad(a)
        # Chamfered ears and a turned seating washer, proud of the damp oak.
        _arc(h,'oxide',a-.045,a+.045,((.46,.850),(.46,.93),(.467,.93),(.467,.850)),7)
        _arc(h,'brass',a-.038,a+.038,((.465,.852),(.465,.93),(.469,.93),(.469,.852)),7)
        c = .466*n+.9265*Z
        h.pin('brass',c-.004*n,c+.0036*n,.0225,32,bevel=.00185)
        h.pin('oxide',c+.0034*n,c+.0059*n,.0177,32,bevel=.00065)
        h.band('gold',c+.004*n,.0196,.00175,n,32,8)
        screw(h,c+.0052*n,n,.0135,.0067,sign*.59+.17,18,.51)
    return h.finish()


def _tally(group,m):
    """A small rolled copper identification plate. The raised characters read 07."""
    h = cast(group,m,_TITLE+'Copper register')
    a = radians(36.1)
    def plate(key,length,depth,bottom,top):
        _arc(h,key,a-length/.928,a+length/.928,
             ((bottom,1.017-depth/2),(bottom,1.017+depth/2),
              (top,1.017+depth/2),(top,1.017-depth/2)),25)
    plate('oxide',.117,.058,.4606,.464)
    plate('copper',.113,.054,.4637,.466)
    plate('inset',.102,.045,.4659,.467)
    # A two-digit cast number, following the radius of the plate.
    def p(x,y):
        return .4678*_rad(a+x/.467)+(1.017+y)*Z
    h.wire('gold',[p(-.014+.0097*cos(tau*j/24),.0144*sin(tau*j/24))
                   for j in range(24)],.00252,8,loop=True)
    h.wire('gold',[p(.003,.010),p(.003,.014),p(.024,.014),
                   p(.016,.0008),p(.011,-.014)],.00255,8)
    for side in (-1,1):
        n = _rad(a+side*.0432/.467)
        h.pin('brass',.4668*n+1.017*Z,.47*n+1.017*Z,.00387,12,bevel=.0013)
    return h.finish()

def _smooth(x):
    x = min(1.,max(0.,x))
    return x*x*(3.-2.*x)


def _path(j):
    angle = .352+tau*j/(_N-1)
    n = Vector((cos(angle),sin(angle),0.))
    a = atan2(n.x,-n.y)
    factor = _smooth((radians(87.)-abs(a))/radians(39.))
    old = .499*n+(.832+.0023*sin(7.*angle))*Z
    offset = .0047*_smooth(1.-abs(abs(a)-radians(27.4))/.156)
    # A shallow set between the fasteners. The helix settles on its lowest ply.
    crest = .87948+.0013*sin(2.94*a)**2+.00044*sin(9.*a)
    seat = (_HEMP+offset)*n+crest*Z
    return old,old.lerp(seat,factor),factor


def _rope(group,m,original):
    line = original.copy()
    mesh = original.data.copy()
    line.data = mesh
    line.name = mesh.name = 'T0 · '+_TITLE+'Lifted turn'
    group.objects.link(line)
    coords = [0.]*(3*len(mesh.vertices))
    h = cast(group,m,_TITLE+'Hemp fibres')
    index = len(mesh.materials)
    mesh.materials.append(m['hemp'])
    per_strand = (_N-1)*_SIDES+2
    distance = 0.
    traces = [[] for _ in range(3)]
    centres = []
    for j in range(_N):
        old,centre,f = _path(j)
        if j:
            distance += (centre-prev).length
        prev = centre
        offset = centre-old
        if offset.length_squared==0:
            continue
        centres.append(list(centre))
        for strand in range(4):
            first = strand*_WRAP+j*_SIDES
            for k in range(_SIDES):
                idx = first+k
                point = mesh.vertices[idx]
                point.co += offset
                # Continuous circular coordinates on each of the three plies.
                angle = tau*k/_SIDES
                coords[3*idx:3*idx+3] = [distance,.013*sin(angle),strand+.013*cos(angle)]
                if strand and j<_N-1 and f>.061:
                    mesh.polygons[strand*per_strand+j*_SIDES+k].material_index = index
            if strand and f>.8:
                mid = sum((mesh.vertices[first+k].co for k in range(_SIDES)),Vector())/_SIDES
                radial = (mid-centre).normalized()
                tangent = Vector((centre.x,centre.y,0.)).normalized()
                across = Z.cross(tangent).cross(radial).normalized()
                yarn = .36*sin(j*.437+strand*2.)+.5
                traces[strand-1].append(mid+.01205*(radial*cos(yarn)+across*sin(yarn)))
    for i,points in enumerate(traces):
        # Broken, pale bundles lie along the lay rather than crossing the plies.
        for start in range(4+i*6,len(points)-9,21+i*3):
            piece = points[start:start+14+i*2]
            h.wire('fibre',piece,[.00025+.00071*sin(tau*.5*j/(len(piece)-1))
                                  for j in range(len(piece))],5)
    mesh.attributes.new(_CORD,'FLOAT_VECTOR','POINT').data.foreach_set('vector',coords)
    mesh.update()
    return line,h.finish(),len(centres)


def _salt(group,m,oak):
    """Sheltered deposits in three joints and two corners above the rope."""
    rng = Random(32205)
    h = cast(group,m,_TITLE+'Crystals at the joints')
    seat = BVHTree.FromPolygons([v.co for v in oak.data.vertices],
                                [f.vertices[:] for f in oak.data.polygons])
    for a,z,scale in ((-30.,.97,.91),(-50.,1.037,.61),(30.,.956,.76),
                      (50.,.929,1.),(20.,1.147,.30)):
        for _ in range(24):
            size = rng.uniform(.00057,.00337)*scale
            r = rng.uniform(.464,.465)
            t = radians(a+rng.triangular(-.72,.72,0.))
            p = r*_rad(t)+Z*(z+rng.triangular(-.029,.023,0.)*scale)
            anchor = seat.find_nearest(p)[0]
            h.sphere('salt',anchor,size,6,3,(1.,.88,rng.uniform(.7,1.46)),False)
    return h.finish()


def _rain(group,m):
    """Brine collecting on the circular cap and running down a few joints."""
    m['brine'] = finish(_TITLE+'Brine',(.984,.994,1.),.031,transmit=1.,ior=1.335)
    h = cast(group,m,_TITLE+'Runoff')
    rng = Random(8295)
    def bead(p,n,x,y,r,length):
        foot = [(x*cos(tau*j/9)+y*(length*sin(tau*j/9)))*r for j in range(9)]
        h.stack('brine',[[p+v*size+n*z*r for v in foot]
                         for size,z in ((.89,-.18),(1.,.04),(.79,.39),(.41,.56))])
    for angle in (-58.,-31.,25.,43.,61.):
        for i in range(4):
            n = _rad(radians(angle+rng.uniform(-1.6,1.6)))
            height = .969+.043*i+rng.uniform(-.011,.011)
            bead(.46224*n+height*Z,n,Z.cross(n),Z,rng.uniform(.0028,.0051),rng.uniform(1.,2.15))
    for i in range(28):
        angle = rng.uniform(-77.,76.)
        if -47.<angle< -29.:
            continue
        n = _rad(radians(angle))
        p = n*rng.uniform(.409,.447)+1.197*Z
        bead(p,Z,n,Z.cross(n),rng.uniform(.0026,.0072),rng.uniform(.86,1.24))
    return h.finish()


def build(scene):
    """Add the facing and seat. The original loop remains in the host, hidden."""
    name = _TITLE+'Rubbing rail'
    if 'T0 · '+name in scene.collection.children:
        raise ValueError('Fit the landing once in a fresh scene')
    old = scene.objects.get('T0 · Mooring lines')
    if not old or old.hide_render or not scene.objects.get('Dust · Oak'):
        raise ValueError('Fit the quay and dust cabinet before wetfoot.build')
    if len(old.data.vertices)!=35728 or len(old.data.polygons)!=35648:
        raise ValueError('Check the local layout of the original quay lines')
    group = collection(scene,name)
    m = _palette()
    oak = _boards(group,m)
    parts = [oak,_seat(group,m),_tally(group,m),_salt(group,m,oak)]
    line,fibre,moved = _rope(group,m,old)
    parts.extend((line,fibre,_rain(group,m)))
    old.hide_render = old.hide_viewport = True
    return dict(collection=group.name,objects=[o.name for o in parts],original=old.name,
                lights=0,materials=len(m),fasteners=2,register=f'{_NUMBER:02d}',
                lifted=moved,extraFaces=sum(len(o.data.polygons) for o in parts)-len(old.data.polygons))



# The free end behind the locker has 161 stations in quay.lines. Preserve
# station 35 onward, including the first glints between the blades of grass.
# Values are station number, radius, elevation and angle in the locker frame.
_REST = (
    (0,.690,.8257,-116.7), (9,.639,.826,-109.), (15,.610,.8264,-104.),
    (21,.600,.832,-99.), (25,.600,.836,-96.), (30,.598,.841,-92.5),
    (33,.592,.844,-90.5), (34,.591,.845,-89.87), (35,.593576,.845723,-89.33),
)


def _rest(j):
    """Cubic interpolation of the lay on the boards beside the outside coil."""
    i = next(k for k in range(len(_REST)-1) if _REST[k+1][0]>=j)
    a,b = _REST[i],_REST[i+1]
    lo,hi = _REST[max(i-1,0)],_REST[min(i+2,len(_REST)-1)]
    span = b[0]-a[0]
    t = (j-a[0])/span
    def value(key):
        left = (b[key]-lo[key])/(b[0]-lo[0])
        right = (hi[key]-a[key])/(hi[0]-a[0])
        return (a[key]+(b[key]-a[key])*_smooth(t)
                +span*t*(1.-t)*((1.-t)*left-t*right))
    return _rad(radians(value(3)))*value(1)+value(2)*Z


def _binding(group,cord,path):
    """Six turns of tarred twine secured with a raised crossing at the crown."""
    h = cast(group,dict(cord=cord),_TITLE+'End binding')
    origin = path[0]
    t = (path[3]-origin).normalized()
    y = t.cross(Z).normalized()
    z = y.cross(t)
    def turn(station,angle,r=.01955):
        return origin+t*station+r*(z*cos(angle)+y*sin(angle))
    string = [turn(.008+.021*i/192,.47+(6*tau-.94)*i/192) for i in range(193)]
    for u,a,r in ((.030,-.35,.021),(.0309,-.21,.0235),(.029,-.10,.0241),
                  (.024,-.06,.0239),(.018,0.,.0237),(.012,.06,.0239),
                  (.008,.10,.0241),(.0061,.21,.0235),(.007,.35,.021)):
        string.append(turn(u,a,r))
    h.wire('cord',string,.00142,7,loop=True)
    return h.finish()


def seat_tail(scene):
    """Optional repair of the hidden cut end, called after build(scene)."""
    base = scene.objects.get('T0 · '+_TITLE+'Lifted turn')
    if not base or base.hide_render or len(base.data.vertices)!=35728:
        raise ValueError('Seat the free end once after wetfoot.build')
    from .joinery import cubic
    group = collection(scene,_TITLE+'Seated end')
    line = base.copy()
    line.data = base.data.copy()
    line.name = line.data.name = 'T0 · '+_TITLE+'Bound line'
    group.objects.link(line)
    old = cubic((-.399,.264,.871),(-.677,-.283,.819),(-1.04,-.178,.836),
                (-1.478,.042,.821),160)
    count = _REST[-1][0]
    path = [_rest(j) for j in range(count)]+old[count:]
    start = len(line.data.vertices)-len(old)*4*_SIDES
    for j in range(count):
        a,b = max(j-1,0),j+1
        tangent = (old[b]-old[a]).normalized()
        target = (path[b]-path[a]).normalized()
        # Relax the final bend into the existing lay at the undisturbed end.
        direction = tangent.lerp(target,_smooth((34.-j)/8.)).normalized()
        rotation = tangent.rotation_difference(direction)
        scale = .824+.176*_smooth((j-3.)/2.)
        for k in range(4):
            first = start+(k*len(old)+j)*_SIDES
            for index in range(first,first+_SIDES):
                v = line.data.vertices[index]
                v.co = path[j]+scale*(rotation@(v.co-old[j]))
    line.data.update()
    binding = _binding(group,base.data.materials[0],path)
    base.hide_render = base.hide_viewport = True
    return dict(collection=group.name,objects=[line.name,binding.name],original=base.name,
                moved=count*4*_SIDES,extraFaces=len(binding.data.polygons),
                lights=0,materials=0)



def _outside_path():
    """Drape the free end over the outer coil, then let it lie on the planks."""
    from .joinery import cubic
    path = cubic((.274,-.478,0.),(.512,-.410,0.),(.628,-.541,0.),
                 (.887,-.963,0.),126)
    length = 0.
    heights = []
    for j,p in enumerate(path):
        if j:
            length += (p-path[j-1]).length
        # The whipping adds a little height at the point of contact.
        roll = 1.-_smooth((length-.039)/.170)
        heel = 1.-_smooth((length-.031)/.044)
        heights.append(.82876+.0474*roll+.0016*heel)
    for p,z in zip(path,heights):
        p.z = z
    return path


def _whipping(group,line,path):
    """Seven snug turns with two pale markers and a raised locking crossover."""
    h = cast(group,dict(cord=line.data.materials[0],flax=line.data.materials[2]),
             _TITLE+'Whipping')
    def at(j,a,r=.0221):
        i = int(j)
        p = path[i].lerp(path[i+1],j-i)
        t = (path[i+1]-path[i]).normalized()
        y = t.cross(Z).normalized()
        z = y.cross(t)
        return p+r*(z*cos(.97+a)+y*sin(.97+a))
    per_turn = 34
    n = 7*per_turn
    string = [at(1.58+5.68*i/n,.54+(7*tau-1.08)*i/n) for i in range(n+1)]
    for j,a,r in ((7.58,-.40,.0231),(7.7,-.24,.0255),(7.52,-.13,.0274),
                  (6.88,-.08,.0278),(5.45,-.04,.0276),(3.60,.04,.0276),
                  (1.98,.08,.0278),(1.28,.13,.0274),(1.11,.24,.0255),(1.24,.40,.0231)):
        string.append(at(j,a,r))
    h.wire('cord',string,.00192,8,loop=True)
    flax = h.lookup.setdefault('flax',len(h.lookup))
    for i in range(len(h.ids)):
        if (i//8+2)//per_turn in (1,5):
            h.ids[i] = flax
    return h.finish()


def lay_end(scene):
    """Replace only the forward loose end. Works with or without seat_tail."""
    from .quay import hawser
    prefix = 'T0 · '+_TITLE
    base = next((ob for name in ('Bound line','Lifted turn')
                 if (ob:=scene.objects.get(prefix+name)) and not ob.hide_render),None)
    if not base or len(base.data.vertices)!=35728 or _CORD not in base.data.attributes:
        raise ValueError('Lay the outer end once after wetfoot.build')
    group = collection(scene,_TITLE+'Whipped end')
    line = base.copy()
    mesh = base.data.copy()
    line.data = mesh
    line.name = mesh.name = prefix+'Laid line'
    group.objects.link(line)
    # Generate the same four strands as the original quay. Keep the two
    # low turns, their finishes and the entire rear free end byte for byte.
    path = _outside_path()
    stock = cast(group,{},_TITLE+'Lay')
    hawser(stock,path,.023)
    offset = 2*4*_WRAP
    length = 0.
    attrs = mesh.attributes[_CORD].data
    for j,p in enumerate(path):
        if j:
            length += (p-path[j-1]).length
        # The fibres compress under the twine. Over three stations the
        # individual plies regain the diameter of the rest of the line.
        scale = .837+.163*_smooth((j-7.)/3.)
        for strand in range(4):
            for k in range(_SIDES):
                idx = (strand*len(path)+j)*_SIDES+k
                mesh.vertices[offset+idx].co = p+scale*(Vector(stock.pts[idx])-p)
                a = tau*k/_SIDES
                attrs[offset+idx].vector = (length,.013*sin(a),strand+.013*cos(a))
    first = 2*4*((_N-1)*_SIDES+2)
    span = (len(path)-1)*_SIDES+2
    hemp = mesh.materials.find(prefix+'Soaked hemp')
    if hemp<0:
        raise ValueError('The wet hemp finish is missing')
    for index in range(first+span,first+4*span):
        mesh.polygons[index].material_index = hemp
    mesh.update()
    tag = _whipping(group,line,path)
    base.hide_render = base.hide_viewport = True
    return dict(collection=group.name,objects=[line.name,tag.name],original=base.name,
                moved=len(stock.pts),extraFaces=len(tag.data.polygons),
                lights=0,materials=0)

