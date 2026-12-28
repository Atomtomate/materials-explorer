"""An enamel bell with a continuous turned seat and a chart fitted to its shell."""
from math import cos, sin, tau

from mathutils import Vector
from mathutils.bvhtree import BVHTree

from ..joinery import X, Y, Z, cubic
from .metal import screw

STARS = [(-.242,1.30), (-.172,1.328), (-.159,1.35), (-.088,1.37), (-.067,1.405),
         (-.11,1.413), (-.143,1.396), (-.082,1.439), (-.037,1.463)]
ROUTES = ((0,1,2,3,4,5,6), (5,7,8))
EDGE = -.2138


def enamel(h):
    # The receiver just clears the flat at the front. Preserve both the base
    # height on the drum and the width of the saddle under the lower cup.
    h.mark("stand")
    def skirt(mat, profile):
        h.stack(mat, [[(r*cos(t),max(EDGE,r*sin(t)),z)
                       for k in range(144) for t in (tau*k/144,)] for z,r in profile])
    skirt("iron", [(1.197,.371),(1.2,.392),(1.211,.394),(1.215,.39),(1.22,.381)])
    skirt("brass", [(1.217,.381),(1.22,.394),(1.224,.399),(1.229,.399),
                    (1.236,.397),(1.239,.391),(1.241,.379),(1.242,.363)])
    skirt("gold", [(1.223,.397),(1.224,.401),(1.227,.401),(1.228,.397)])
    skirt("blue", [(1.24,.354),(1.243,.357),(1.25,.354),(1.257,.346),
                   (1.278,.332),(1.304,.312),(1.343,.281),(1.386,.241),
                   (1.411,.221),(1.423,.212),(1.438,.202),(1.452,.195),
                   (1.464,.189),(1.48,.182),(1.495,.177),(1.515,.176),
                   (1.524,.18),(1.53,.189)])
    # Only this geometry receives the inlay. The pressure pipes are separate.
    shell = BVHTree.FromPolygons(h.pts, h.faces)
    skirt("gold",[(1.25,.352),(1.251,.355),(1.254,.355),(1.256,.349)])
    for i in range(32):
        a = tau*(i+.5)/32
        if sin(a) < -.5:
            continue
        p = .371*(X*cos(a)+Y*sin(a))+1.240*Z
        h.pin("oxide", p-.001*Z, p+.002*Z, .011, 14)
        screw(h, p+.001*Z, Z, .0088, .0046, i*.51, 6)
    for i in range(12):
        t = i*tau/12
        if sin(t)<-.4:
            continue
        d = X*cos(t)+Y*sin(t)
        path = cubic(.344*d+1.25*Z, .32*d+1.311*Z, .18*d+1.41*Z, .176*d+1.52*Z, 22)
        h.wire("brass",path,.007,10)
    h.band("gold",(0,0,1.478),.184,.0029,Z,80,7)
    h.band("gold",(0,0,1.508),.177,.0029,Z,80,7)
    h.lathe("turn",(0,0,0),[(1.526,.181),(1.529,.193),(1.535,.201),(1.539,.21),
                            (1.543,.214),(1.55,.214),(1.554,.21),(1.557,.192),
                            (1.565,.186),(1.569,.179),(1.575,.177),(1.58,.176),
                            (1.583,.185),(1.588,.185),(1.591,.176),(1.595,.154)],96)
    h.drum("seal",(0,0),1.558,1.564,.194,80,bevel=.0012)
    h.drum("blue",(0,0),1.594,1.605,.16,80,.134,.001)
    h.drum("gold",(0,0),1.604,1.612,.141,80,.133,.0018)
    h.drum("brass",(0,0),1.61,1.624,.104,72,.089)
    h.mark("mount")
    h.box("blue",(.18,-.171,1.381),(.249,.086,.324))
    h.box("brass",(.1775,-.206,1.381),(.249,.02,.323))
    h.box("brass",(.204,-.102,1.476),(.168,.147,.059))
    h.box("copper",(.221,-.077,1.337),(.14,.213,.063))
    return shell


def set_chart(h, shell):
    h.mark("chart")
    def seat(u,z):
        pt,n,_,_ = shell.ray_cast(Vector((u,-.6,z)),Y)
        if pt is None or n.dot(-Y)<=0:
            raise ValueError(f"No seat under the chart at {u}, {z}")
        return pt,n

    for route in ROUTES:
        path = []
        for i,j in zip(route, route[1:]):
            a,b = Vector(STARS[i]), Vector(STARS[j])
            steps = max(6,round((b-a).length/.002))
            for k in range(steps):
                point,normal = seat(*a.lerp(b,k/steps))
                path.append(point+.00046*normal)
        p,n = seat(*STARS[route[-1]])
        h.wire("inlay", path+[p+n*.00046], .00143, 8)

    # Cut the eight tips into the actual skirt. Project every point individually
    # at the change from the flat apron to the turned shoulder.
    for i,(u,z) in enumerate(STARS):
        p,n = seat(u,z)
        if i not in (0,3,5,7):
            h.pin("gold",p-.002*n,p+.0037*n,.0039,14,.00245,.00075)
            continue
        star = [p+.0041*n, p-.002*n]
        faces = []
        for j in range(16):
            t = j*tau/16
            r = (.0155 if j%4==0 else .0091) if j%2==0 else .0036
            q,d = seat(u+r*cos(t),z+r*sin(t))
            star.append(q-.00035*d)
            k,b = 2+j,2+(j+1)%16
            faces.extend(((0,k,b),(1,b,k)))
        h.mesh("inlay",star,faces)
        h.pin("gold",p-.0002*n,p+.0047*n,.0033,16,.0021,.00046)
    for u,z in ((-.143,1.364),(-.118,1.335),(-.03,1.387),(.008,1.425),(-.048,1.341),
                (-.183,1.355),(-.067,1.458),(-.104,1.391),(-.077,1.368),(-.023,1.444)):
        p,n = seat(u,z)
        h.sphere("gold",p,.0023,9,5)


def pedestal(h):
    set_chart(h,enamel(h))
