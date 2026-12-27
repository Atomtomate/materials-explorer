"""One continuous covering, opened into five panels for stable part lookup.

The turned lip shares the board profile, including the two impressed fillets.
A free-standing roll cannot follow both the straight edge and the inner radius.
"""
from math import cos, exp, pi, sin
from mathutils import Vector
from scenes.trial.workshop import mesh


PROFILE = [(2, 0), (1.2, .14), (.57, .54), (.16, 1.2), (0, 2), (0, 2.85),
           (.16, 3.17), (0, 3.49), (0, 5.51), (.16, 5.83), (0, 6.15), (0, 7),
           (.16, 7.8), (.57, 8.46), (1.2, 8.86), (2, 9)]


def perimeter(sign, inset, y):
    """Use the same stations for the seat, its lateral return and the tooling."""
    for x, z, turn in [(178, 145, 0), (23, 145, 1), (23, -145, 2), (178, -145, 3)]:
        for i in range(13):
            a = (turn + i/12) * pi/2
            yield sign * (x + (6 - inset) * cos(a)), y, z + (6 - inset) * sin(a)


def board(sign, name, leather, add):
    # The first ring seats on the walnut, the last seats the endpaper.
    verts = [pt for inset, y in PROFILE for pt in perimeter(sign, inset, y)]
    n = len(verts) // len(PROFILE)
    faces = []
    for j in range(len(PROFILE) - 1):
        for i in range(n):
            # Leave a matching open border for the continuous flexible back.
            if 4 <= j < 11 and 13 <= i < 38:
                continue
            a, b = j*n+i, j*n+(i+1) % n
            faces.append((a, a+n, b+n, b))
    faces.extend((tuple(range(n)), tuple(reversed(range(len(verts) - n, len(verts))))))
    if sign < 0:
        faces = [f[::-1] for f in faces]
    used = sorted({i for face in faces for i in face})
    remap = dict(zip(used,range(len(used))))
    obj = mesh(name.title()+' board', [verts[i] for i in used],
               [tuple(remap[i] for i in f) for f in faces], leather, True)
    obj.data.set_sharp_from_angle(angle=1.04)
    obj['attachmentId'] = 'board.'+name+'.hinge'
    add(obj, 'board.'+name, 'leather')


def case(x):
    t = x/18
    return 4.63 + 1.23*t*t + .92*t**8 + .20*t - .16*sin(3.43*t)**2


def back(leather, add):
    """Pare the covering in the hollow and ease it around the boards.

    At either end a shallow fold rolls back into the opening. The centre
    stays thin. It spreads into the thickness of the board around the bend.
    """
    half = 100
    def station(i, end, j, step):
        # The shoulders match every station in the board's inner quadrant.
        inset, y = PROFILE[j]
        angle = step*pi/24
        x1 = 23 - (6-inset)*cos(angle)
        z1 = 145 + (6-inset)*sin(angle)
        if abs(i)==half:
            return (x1 if i>0 else -x1, y, end*z1)
        s = i/half
        x = x1*s
        s = min(1.,max(-1.,x/17))
        u = abs(s)
        # The bend at the back is shallow. At the ends, tension draws two
        # short creases into the return and the cross section becomes fuller.
        a = sin(angle)
        d = (1-u**6)
        swell = .38*a**3 - .15*exp(-((a-.76)/.125)**2)
        grip = exp(-((u-.849+.025*end*s)/.085)**2)*a*a
        crease = exp(-((u-.781+.018*end*s)/.036)**2)*a**4
        field = case(17*s)
        hi = field + (7-case(17 if i>0 else -17))*u**8
        lo = field - (1.84+.52*(17*s/18)**6)
        lo += (2-case(17 if i>0 else -17)+1.84+.52*(17/18)**6)*u**5
        hi += d*(swell + .68*grip - .32*crease)
        lo += d*(-swell + .25*grip + .37*crease)
        f = (y-2)/5
        level = lo+(hi-lo)*f
        # Keep the transition to the board smooth and turn the two edges
        # inwards. Central creases run around the lip into its inside face.
        curl = ((2*f-1)**4)*.68
        # At a fixed X the return must advance monotonically around the
        # whole radius. Driving its depth by the expanding strip width
        # instead of local X would fold it back over the last two rows.
        taper = d
        pinch = exp(-((abs(x)-14.27+.32*end*s)/.83)**2)
        pinch *= .32 + .035*sin(x*2.15+f+end)
        z = z1 - a*taper*(.53 + curl + pinch - inset*.85)
        z -= 2.64*taper*(a-step/12)
        # The press lifts as the binder pulls the tool off the corner.
        # Release its groove over the same arc, at constant X. Blend the
        # lip gently inwards rather than shearing off a five-mm flat tab.
        fade = min(1., max(0., (23-abs(x))/5.7))
        fade = fade*fade*(3-2*fade)
        z += inset*fade*(1-.85*taper)
        # Only the face can roll forward. The horizontal landings retain
        # their concentric stations all the way to the common boundary.
        z += .14*(1-(2*f-1)**2)*4*fade*(1-fade) if step==12 else 0
        return x, level, end*z

    def panel(rows, positive):
        points,faces = [],[]
        n = 2*half+1
        for r,(end,j,k) in enumerate(rows):
            points.extend(station(i,end,j,k) for i in range(-half,half+1))
            if r:
                for i in range((r-1)*n,r*n-1):
                    face = (i,i+1,i+1+n,i+n)
                    faces.append(face if positive else face[::-1])
        return points,faces

    def emit(label,key,surfaces):
        v,f = [],[]
        for vs,fs in surfaces:
            f.extend(tuple(i+len(v) for i in face) for face in fs)
            v.extend(vs)
        obj = mesh(label, v, f, leather, True)
        if key.startswith('cap.'):
            # On the two outer rows, continue the surface direction of the
            # board into the roll. Separate panels have one-sided normals.
            # The retained vertex orders give identical tangents at each end.
            normals = [(0.,0.,0.)]*len(v)
            n = 2*half+1
            for j in range(4,12):
                row = j+8
                a,b,c = PROFILE[j-1:j+2]
                def tangent(a,b):
                    return Vector((0, b[0]-a[0], b[1]-a[1])).normalized()
                at = (tangent(a,b)+tangent(b,c)).normalized()
                if key=='cap.head':
                    at.z *= -1
                for i in range(row*n,(row+1)*n):
                    x = abs(v[i][0])
                    if x>17.15:
                        p = min(1.,(x-17.15)/5.85)
                        normals[i] = obj.data.vertices[i].normal.lerp(at,p*p*(3-2*p)).normalized()[:]
            obj.data.normals_split_custom_set_from_vertices(normals)
        obj['attachmentId'] = 'flex.'+key
        add(obj,key,'leather')

    surfaces = [panel([(-1,j,0),(1,j,0)],j==4) for j in (4,11)]
    emit('Atlas · Leather back','spine',surfaces)
    for end, name in ((-1,'head'),(1,'tail')):
        rows = ([(end,4,i) for i in range(13)] + [(end,j,12) for j in range(5,11)]
                + [(end,11,i) for i in range(12,-1,-1)])
        emit('Atlas · Turned cap','cap.'+name,[panel(rows,end==1)])
