"""A tapered four-foil wake for Tide Gate, in launch-local metres.

Install on the breaking turn. Keep the four contact lips made by launch.
The distant breaker and the spray are a single pose, as in turnwake.
"""
from math import cos, exp, hypot, pi, sin, tau
from random import Random

import bpy
from mathutils import Vector

from . import ferry as F, spring, turnwake


_EARLIER = "tideEarlierWake"
_NAME = "Trailing foam"
# Outside foot, steep aerated face, torn edge and low wet return.
_EDGE = ((1.,-.16),(.46,.24),(.56,.56),(.43,.88),(.16,1.))
_FINE = ((1.,-.16),(.46,.24),(.45,.70),(.13,1.))
_RETURN = ((.46,.24),(-.18,.21),(-1.,-.17))


def _outer(start):
    # A pulse sheds from the inshore forward foil. Spreading slows as
    # the wave leaves the bow. Short crossing waves turn the breaking edge.
    x,y,_ = start
    def wave(d):
        fan = .80*(1.-exp(-1.3*d))+.560*d+.0158*d*d
        bend = .119*sin(2.84*d+.33)+.037*sin(5.7*d-.72)+.009*sin(10.43*d)
        return x-d+.07*bend, y-fan+bend
    return wave


def _drop(p, centre, velocity, r, stretch, material):
    # A slender bead of spray travelling tangent to its flight.
    u = velocity.normalized()
    v = u.orthogonal().normalized()
    w = u.cross(v)
    i = len(p.vertices)
    p.vertices.extend(centre+axis*r for axis in (v,w,-v,-w,u*stretch,-u*stretch))
    for j in range(4):
        k = (j+1)%4
        p.face((i+j,i+k,i+4),material)
        p.face((i+k,i+j,i+5),material)


def _foam(level):
    p = F._Part()
    rand = Random(26081).uniform
    roots = []
    count = dict(strips=0,beads=0,airborne=0)

    def crest(track,a,b,side,width,height,*,offset=0.,drift=0.,fine=False,
              steep=0.,pulse=False):
        phase = rand(0.,tau)
        sheets = [[],[]]
        steps = max(6,round((b-a)*(45 if pulse else 36)))
        shape = _FINE if fine else _EDGE
        # The local water mesh can miss the sampled bilinear height by
        # a fraction of a millimetre. Both feet pierce it at every station.
        for j in range(steps+1):
            t = j/steps
            d = a+(b-a)*t
            x,y = track(d)
            xx,yy = track(d+.003)
            norm = hypot(xx-x,yy-y)
            nx,ny = (yy-y)/norm,(x-xx)/norm
            bend = .016*sin(11*d+phase)+.009*sin(27*d-phase)+rand(-.006,.006)
            shift = offset+drift*t+bend
            x,y = x+nx*shift,y+ny*shift
            # The long wash dies away behind its moving origin. Only the
            # first few decimetres clear the water by the full splash height.
            ends = min(1.,(d-a)/.085,(b-d)/.119)**.55
            comb = .87+.21*sin(14*d+phase)+.13*sin(36*d-phase)
            swell = 1.+steep*exp(-2.87*d)
            w = width*(.10+.90*ends)*comb*rand(.78,1.21)*(1.+.21*(swell-1.))
            h = height*ends*comb*swell*rand(.73,1.24)
            for rows,profile in zip(sheets,(shape,_RETURN)):
                row = []
                for lateral,ratio in profile:
                    run = side*w*lateral
                    xx,yy = x+nx*run,y+ny*run
                    row.append((xx,yy,level(xx,yy)+ratio*h-.0017))
                rows.append(row if side<0 else row[::-1])
            if j==0 or j==steps:
                continue
            # Dots of broken foam on both sides of the crest, denser at
            # the advancing edge. Most straddle the local waterline.
            if rand(0.,1.) < (.20 if fine else .51 if pulse else .57):
                run = side*w*rand(-1.67,1.83)
                xx,yy = x+nx*run+rand(-.012,.012),y+ny*run
                r = rand(.005,.016)*(.82 if fine else 1.)
                z = level(xx,yy)+(h*rand(.60,1.20) if .05<run*side/w<.93 else .40*r)
                p.fleck(xx,yy,z,r*rand(1.15,2.52),r,r*rand(.66,.96),"ice")
                count["beads"] += 1
        # Bright, diffuse bubbles along the edge. A wet, partly transmitting
        # shoulder returns the sky in small facets along the trough.
        for rows,keys in zip(sheets,(("froth",)+("ice",)*(len(shape)-2),("froth","wet"))):
            if side>0:
                keys = keys[::-1]
            p.skin(rows,lambda i,j:keys[j],loop=False,caps=False)
            count["strips"] += 1

    def scatter(root,front,side):
        x0,y0,_ = root
        # Each stream begins at the strut and is swept back. The airborne
        # particles follow gravity to the first descending water contact.
        for _ in range(16 if front else 21):
            x,y = x0+rand(-.13,.052),y0+side*rand(-.048,.081)
            z = level(x,y)+rand(.017,.033)
            u,v = -rand(1.48,3.49),side*rand(-.39,1.13)
            peak = (1.36 if front else 1.55) if side<0 else (1.12 if front else 1.22)
            w = rand(.79,peak)
            size = rand(.007,.017)
            for k in range(3):
                t = (k+rand(.08,.95))*(2*w/9.81)/3.
                xx,yy,zz = x+t*u,y+t*v,z+t*w-4.905*t*t
                if zz < level(xx,yy):
                    break
                velocity = Vector((u,v,w-9.81*t))
                r = size*(1.-.18*k)
                _drop(p,Vector((xx,yy,zz)),velocity,r,rand(1.52,2.44),
                      "spray" if rand(0.,1.)<.28 else "ice")
                count["airborne"] += 1

    for front in (False,True):
        for side in (-1,1):
            root = turnwake._opening(front,side,level)
            roots.append(root)
            track = turnwake._track(root,front,side)
            near = side<0
            if front:
                spans = ((.006,.853),(.887,1.47),(1.57,2.30))
                w,h = (.067,.034) if near else (.055,.025)
            elif near:
                spans = ((.006,1.29),(1.34,2.67),(2.71,3.44),(3.56,4.23),(4.38,4.82))
                w,h = .112,.045
            else:
                spans = ((.008,.94),(.978,1.96),(2.05,2.91),(3.07,3.84),(3.97,4.34))
                w,h = .062,.026
            for i,(a,b) in enumerate(spans):
                fade = 1.-.51*a/spans[-1][1]
                crest(track,a,b,side,w*fade**.64,h*fade,steep=(.120/h-1.) if not i else 0.)
            # A feathered rail unfurls from the same contact. Dark water
            # remains between it and the main crests farther down the turn.
            if front:
                forks = ((.048,.48,.050,.150),(.62,1.42,.156,.051))
            elif near:
                forks = ((.041,.59,.041,.134),(.625,1.36,.174,.059),(1.43,2.72,.229,.101),
                         (2.79,3.81,.293,.074),(3.94,4.45,.338,.041),
                         (.42,1.45,-.099,-.155),(1.75,2.34,-.204,-.120),(2.57,3.64,-.292,-.111))
            else:
                forks = ((.044,.57,.046,.115),(.74,1.36,.131,.066),(1.67,2.49,.136,.096))
            for a,b,off,drift in forks:
                fade = 1.-.42*a/spans[-1][1]
                crest(track,a,b,side,w*.43*fade,h*.74*fade,offset=side*off,
                      drift=side*drift,fine=True,steep=1.27)
            scatter(root,front,side)

    # Dissipation and crossing swells separate the inshore pulse into
    # uneven lengths. Broad blue water remains between it and the stern.
    outside = _outer(roots[2])
    for a,b in ((1.17,1.55),(1.79,2.11),(2.29,2.96),(3.12,4.14),
                (4.39,4.89),(5.07,5.77),(5.95,6.51),(6.78,7.10)):
        fade = .80+.23*sin((a-1.)*.61)
        crest(outside,a,b,-1,.047*fade,.024*fade,pulse=True)
    for a,b,off in ((2.34,2.85,.102),(3.55,4.09,-.119),(4.75,5.26,.105),
                    (5.64,6.04,-.144),(6.29,6.72,.120)):
        crest(outside,a,b,-1,.021,.014,offset=off,drift=.043,fine=True,pulse=True)
    return p,roots,count


def build(scene, water):
    """Replace the visible turn mesh and retain its original data for restore."""
    obj = scene.objects[turnwake._OBJ]
    if _EARLIER in obj:
        raise ValueError("Restore the fitted wake before installing another one")
    previous = obj.data
    height,sample = spring._waterline(scene,water)
    c,s = cos(F._YAW),sin(F._YAW)
    def world(x,y):
        return F._ORIGIN[0]+c*x-s*y,F._ORIGIN[1]+s*x+c*y
    def level(x,y):
        return height(*world(x,y))
    p,roots,count = _foam(level)
    palette = {key:previous.materials[F._PREFIX+name] for key,name in
               (("ice","Whitecap"),("froth","Aerated crests"),("wet","Wash"),("spray","Spindrift"))}
    col = obj.users_collection[0]
    faces = p.finish(_NAME,col,palette)
    fresh = col.objects[F._PREFIX+_NAME]
    obj[_EARLIER] = previous
    obj.data = fresh.data
    bpy.data.objects.remove(fresh,do_unlink=True)
    return dict(faces=faces,vertices=len(p.vertices),previousFaces=len(previous.polygons),
                lights=0,water=sample,roots_m=[[*world(x,y),z] for x,y,z in roots],**count)


def restore(scene):
    """Put the previous turn back before using turnwake.restore if desired."""
    obj = scene.objects.get(turnwake._OBJ)
    if obj is None or _EARLIER not in obj:
        return False
    fresh = obj.data
    obj.data = obj[_EARLIER]
    del obj[_EARLIER]
    if not fresh.users:
        bpy.data.meshes.remove(fresh)
    return True
