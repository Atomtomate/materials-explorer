"""An optional broken wake for the Tide Gate launch, in metres.

Build immediately after launch.replace. Omit for the original or use restore.
This is a fixed pose following a curved track, without a fluid simulation.
"""
from math import cos, hypot, pi, sin, tau
from random import Random

import bpy

from . import cascade, ferry, spring


_BASE = ferry._PREFIX + "Spray and wake"
_NAME = "Breaking turn"
_OBJ = ferry._PREFIX + _NAME

# The upper sheet is tossed clear of the lower roller. A single mixed
# diffuse/translucent boundary represents the unresolved aerated film.
# Both feet and the two ends of each tongue pierce the moving water.
_LIP = ((-1.,-.17), (-.41,.26), (-.55,.56), (-.45,.89), (-.19,1.))
_ROLL = ((-.41,.26), (.12,.257), (.51,.121), (1.,-.14))


def _opening(front, side, level):
    z = 0.
    for _ in range(7):
        x, y, _ = ferry._runner(front, side, z)
        z = level(x,y)
    return ferry._runner(front, side, z)


def _track(start, front, side):
    # The four foils describe a single turn. A short forward wake joins the
    # after struts. Farther back the two aerated streams drift apart.
    x0, y0, _ = start
    radius = 8.15 + side*.43

    def track(d):
        x = x0-radius*sin(d/radius)
        y = y0-radius*(1.-cos(d/radius))
        y += side*d*(.108 if front else .125)
        return x, y
    return track


def _edge(start, branch, *, crossed=True):
    # Only the outer, windward edge rolls over. The secondary fragments
    # propagate obliquely to the keel and leave a trough behind the wash.
    x0, y0, _ = start
    def wave(d):
        # A crossing swell changes the heading within each short crest.
        # The lower segments no longer all run parallel to the low sun.
        skew = .116*sin(4.38*d+branch*1.35) if crossed else 0.
        return (x0-(.851-.063*branch)*d-skew,
                y0-(.50+.118*branch)*d-.045*d*d+skew)
    return wave


def _turn(level):
    p = ferry._Part()
    rand = Random(1071).uniform
    counts = dict(tongues=0, beads=0, flights=0)
    roots = []

    def tongue(track, a, b, side, width, height, offset=0., spread=0., small=False):
        counts["tongues"] += 1
        # Broader swell determines the normal. Stagger the breaking edge
        # inside it, keeping the small serrations out of the tangent.
        phase = rand(0.,tau)
        sheets = [[],[]]
        # A fixed 7 mm skirt buries the smallest returning rollers. Scale
        # immersion to crest size while keeping the roots below the mesh.
        immersion = min(.007,.18*height)
        steps = max(6, round((b-a)*29))
        for j in range(steps+1):
            t = j/steps
            d = a+(b-a)*t
            x, y = track(d)
            q, r = track(d+.005)
            length = hypot(q-x, r-y)
            nx, ny = (r-y)/length, (x-q)/length
            feather = max(0., sin(pi*t))**.61
            offset_now = (offset+spread*t + width*(.24*sin(12*d+phase)+.087*sin(32*d-phase)))
            x, y = x+nx*offset_now, y+ny*offset_now
            w = width*(.112+.89*feather)*rand(.84,1.20)
            h = height*feather*(.92+.135*sin(22*d+phase))*rand(.8,1.20)
            for rows,profile in zip(sheets,(_LIP,_ROLL)):
                row = []
                for lateral, ratio in profile:
                    run = -side*w*lateral
                    xx, yy = x+nx*run, y+ny*run
                    row.append((xx, yy, level(xx,yy)+ratio*h-immersion))
                rows.append(row if side < 0 else row[::-1])
            if j in (0,steps) or rand(0,1) > (.39 if small else .86):
                continue
            # Lobes detached from the lip. Most still break the surface.
            for k in range(1 if small else 2):
                run = side*w*(rand(.22,.91) if k == 0 else rand(.67,1.68))
                xx, yy = x+nx*run+rand(-.026,.026), y+ny*run
                size = rand(.010,.037)*(.78 if small else 1.)*(.54+.46*feather)
                z = level(xx,yy)+(h*rand(.40,.98) if not k else size*.37)
                p.fleck(xx,yy,z,size*rand(1.05,2.06),size,size*rand(.71,1.18),"ice")
                counts["beads"] += 1
        p.skin(sheets[0], lambda i,j:"froth" if j==(0 if side<0 else 3) else "ice",
               loop=False, caps=False)
        p.skin(sheets[1], lambda i,j:"froth" if j==(0 if side<0 else 2) else "water",
               loop=False, caps=False)

    def air(start, front, side):
        # A family of short backward flights. Sample along the trajectory
        # until the centre passes back through the moving waterline.
        x0,y0,_ = start
        vertical = 1.26 if not front and side > 0 else 1.68
        for _ in range(17 if front else 28):
            x, y = x0-rand(.02,.23), y0+rand(-.084,.084)
            z = level(x,y)+.031
            u,v,w = -rand(1.28,3.68),side*rand(-.61,1.12),rand(.72,vertical)
            size = rand(.009,.025)
            for k in range(4):
                t = (k+rand(.22,.91))*.5*w/9.81
                xx, yy, zz = x+u*t, y+v*t, z+w*t-4.905*t*t
                if zz < level(xx,yy):
                    break
                r = size*(1.-.12*k)
                p.fleck(xx,yy,zz,r*1.41,r,r*.94,"spray" if k%3 else "ice")
                counts["flights"] += 1

    for front in (False, True):
        for side in (-1,1):
            root = _opening(front,side,level)
            roots.append(root)
            track = _track(root,front,side)
            near = side < 0
            if front:
                spans = ((.034,.661),(.687,1.09),(1.17,1.75),(1.84,2.17))
                w0, h0 = (.094,.078) if near else (.081,.049)
            elif near:
                spans = ((.033,.78),(.816,1.66),(1.72,2.60),(2.685,3.47),
                         (3.64,4.10),(4.19,4.65),(4.86,5.25))
                w0, h0 = .175,.134
            else:
                spans = ((.045,.64),(.72,1.35),(1.43,2.01),(2.18,2.86),
                         (2.98,3.44),(3.72,4.17))
                w0, h0 = .108,.063
            for i,(a,b) in enumerate(spans):
                fade = 1.-.47*a/spans[-1][1]
                width = w0*rand(.84,1.21)
                height = h0*fade
                tongue(track,a,b,side,width,height)
                # Tear off a shorter, oblique fork, alternately on the
                # returning and the advancing side of the main roller.
                direction = (-1 if i%2 else 1)*side
                if i < 2 or not front:
                    start = max(.058, a+rand(.19,.37)*(b-a))
                    tongue(track,start,b+rand(.074,.247),side,width*.55,height*.67,
                           direction*.052,direction*rand(.14,.37),True)
                if near and not front:
                    tongue(track,a+.08,b-.047,side,width*.43,height*.56,
                           -direction*rand(.13,.26),-direction*.114,True)
            air(root,front,side)

    # A few much lower crests fan out on the inshore side. The individual
    # crests are shorter as they dissipate, separated by open water.
    for branch,spans in enumerate((
        ((1.76,2.09),(2.37,2.95),(3.12,3.83),(4.06,4.53),(4.95,5.26),(5.63,6.12)),
        ((2.67,3.06),(3.57,3.91),(4.24,4.88),(5.13,5.45),(5.75,6.01)))):
        wave = _edge(roots[2],branch)
        for a,b in spans:
            tongue(wave,a,b,-1,rand(.054,.081),rand(.038,.060),rand(-.108,.108),.052,True)
    return p, counts, roots


def build(scene, water):
    """Keep the contact lips and substitute the longer wake for this assembly."""
    if scene.objects.get(_OBJ) is not None:
        raise ValueError("Restore the previous turn before fitting the next one")
    old = scene.objects[_BASE]
    height, sample = spring._waterline(scene,water)
    c, s = cos(ferry._YAW), sin(ferry._YAW)
    def world(x,y):
        return ferry._ORIGIN[0]+c*x-s*y, ferry._ORIGIN[1]+s*x+c*y
    def level(x,y):
        return height(*world(x,y))
    p, counts, roots = _turn(level)
    white = cascade._finish("Ferry foam",(1.,.992,1.),.247,transmission=.014,scatter=.53)
    white.name = ferry._PREFIX+"Whitecap"
    wet = cascade._finish("Ferry wash",(.371,.696,.888),.175,transmission=.39,scatter=.19)
    wet.name = ferry._PREFIX+"Wash"
    materials = {"ice":white, "water":wet,
                 "froth":bpy.data.materials[ferry._PREFIX+"Aerated crests"],
                 "spray":bpy.data.materials[ferry._PREFIX+"Spindrift"]}
    faces = p.finish(_NAME,old.users_collection[0],materials)
    obj = old.users_collection[0].objects[_OBJ]
    obj["tideCircuit"] = old.get("tideCircuit","Cabin")
    if old.lightgroup:
        obj.lightgroup = old.lightgroup
    obj["previousRender"] = old.hide_render
    obj["previousViewport"] = old.hide_viewport
    old.hide_render = old.hide_viewport = True
    return dict(faces=faces, vertices=len(p.vertices), previousFaces=len(old.data.polygons),
                lights=0, water=sample, roots_m=[[*world(x,y),z] for x,y,z in roots], **counts)


def restore(scene):
    """Return to the original spindrift, retaining all other launch choices."""
    obj = scene.objects.get(_OBJ)
    if obj is None:
        return False
    old = scene.objects[_BASE]
    old.hide_render = bool(obj["previousRender"])
    old.hide_viewport = bool(obj["previousViewport"])
    mesh = obj.data
    finishes = [mat for mat in mesh.materials if mat.name in
                (ferry._PREFIX+"Whitecap",ferry._PREFIX+"Wash")]
    bpy.data.objects.remove(obj,do_unlink=True)
    if not mesh.users:
        bpy.data.meshes.remove(mesh)
    for mat in finishes:
        if not mat.users:
            bpy.data.materials.remove(mat)
    return True
