"""Recess the two rules in place, using the original Cinzel side outlines.

Work in arc length and axial height. A constrained triangulation cuts the
surface itself, including islands inside closed figures. No Boolean modifiers,
intermediate cutter objects, or reliance on the font's planar fill triangles.
"""
from math import atan2, hypot, radians
from collections import defaultdict
import bpy
import numpy as np
from mathutils.geometry import delaunay_2d_cdt
from .parts import direction, profile

FLOOR = .115
INK = .035
BEVEL = .03


def _boundary(triangles):
    """Oriented edges of a region of the planar triangulation."""
    edges = set()
    for i,j,k in triangles:
        for a,b in ((i,j),(j,k),(k,i)):
            if (b,a) in edges:
                edges.remove((b,a))
            else:
                edges.add((a,b))
    return sorted(edges)


def _loops(points, edges):
    """Outer contours turn counterclockwise, holes clockwise."""
    following = dict(edges)
    if len(following) != len(edges):
        raise ValueError('Touching engraving contours')
    while following:
        i = start = next(iter(following))
        loop = []
        while True:
            p = points[i]
            if not loop or (loop[-1]-p).length > .006:
                loop.append(p)
            i = following.pop(i)
            if i == start:
                break
        if (loop[0]-loop[-1]).length < .006:
            loop.pop()
        if len(loop) >= 3:
            yield loop


def _outlines(obj, zero, east, axis, centre, radius):
    # Only the quads along the extruded vertical walls carry the outlines.
    # On a glyph's front rim they run clockwise around positive ink.
    points = []
    ids = {}
    for v in obj.data.vertices:
        q = v.co-centre
        x,y = q.dot(zero), q.dot(east)
        if x*x+y*y > radius*radius:
            ids[v.index] = len(points)
            points.append((atan2(y,x)*radius,q.dot(axis)))
    edges = []
    for face in obj.data.polygons:
        if len(face.vertices) == 4:
            a,b,c,d = face.vertices
            for i,j in ((a,b),(b,c),(c,d),(d,a)):
                if i in ids and j in ids:
                    edges.append((ids[i],ids[j]))
    # The compound 4 and the offset joins in 2, 3 and 8 have crossings.
    # Split the edges there, then retain only the positive ink winding.
    if '4' in obj['pieceId']:
        # Cinzel's four has three overlapping positive strokes. The long
        # upright has reversed winding, unlike the enclosed counters of zero.
        following = dict(edges)
        edges = []
        while following:
            i = start = next(iter(following))
            loop = []
            while True:
                j = following.pop(i)
                loop.append((i,j))
                i = j
                if i == start:
                    break
            area = sum(points[a][0]*points[b][1]-points[a][1]*points[b][0] for a,b in loop)
            # The only other reversed contour in 40/140/240/340 is the
            # enclosed counter of the trailing 0 (over 6 square mm).
            if 0 < area*.5 < 2:
                loop = [(b,a) for a,b in loop]
            edges.extend(loop)
    v,_,tri,_,_,_ = delaunay_2d_cdt(points,edges,[],0,.0003,False)
    x,y = np.asarray(v)[tri].mean(axis=1).T
    winding = np.zeros(len(x),dtype=int)
    for i,j in edges:
        a,b = points[i]
        c,d = points[j]
        if b == d:
            continue
        inside = ((y>=b)!=(y>=d)) & (x < a+(c-a)*(y-b)/(d-b))
        winding[inside] += 1 if d < b else -1
    interior = [t for t,w in zip(tri,winding) if w>0]
    return list(_loops(v,_boundary(interior)))


def rise(y):
    """Crest on the numbered strip, in mm. Zero on both flat lands."""
    a = np.clip((np.asarray(y)+1.4)/5.6,0.,1.)
    b = np.clip((np.asarray(y)-4.2)/2.4,0.,1.)
    return .183*(np.cos(np.pi*b)-np.cos(np.pi*a))


def slope(y):
    a = np.clip((y+1.4)/5.6,0.,1.)
    b = np.clip((y-4.2)/2.4,0.,1.)
    return .183*np.pi*(np.sin(np.pi*a)/5.6-np.sin(np.pi*b)/2.4)


def rule_rise(y):
    """The pale insert returns to its cylindrical datum below the red point."""
    a = np.clip((np.asarray(y)+17.30)/2.70,0.,1.)
    b = np.clip((np.asarray(y)+14.60)/1.25,0.,1.)
    return .089*(np.cos(np.pi*b)-np.cos(np.pi*a))


def rule_slope(y):
    a = np.clip((y+17.30)/2.70,0.,1.)
    b = np.clip((y+14.60)/1.25,0.,1.)
    return .089*np.pi*(np.sin(np.pi*a)/2.70-np.sin(np.pi*b)/1.25)


class _Stock:
    """Positions on an unrolled cylinder. Weld neighbouring patches at the seam."""
    def __init__(self, circumference=None):
        self.ids = {}
        self.faces = []
        self.circumference = circumference

    def vertex(self, x, y, r):
        if self.circumference and abs(x-self.circumference) < .00001:
            x = 0.
        return self.ids.setdefault((round(x,4),round(y,4),round(r,5)),len(self.ids))

    def attach(self, obj, zero, east, axis, centre, radius, start, roll=False):
        x,y,r = np.asarray(list(self.ids)).T
        t = x/radius+radians(start)
        if roll:
            nominal = r.copy()
            travelling = radius>166.1
            r = r+(rule_rise(y) if travelling else rise(y))*(r>radius-.14)
        xyz = np.stack((r*np.cos(t),r*np.sin(t),y),axis=1)
        vertices = xyz @ np.asarray([zero,east,axis])+np.asarray(centre)
        mesh = obj.data
        mesh.clear_geometry()
        mesh.from_pydata(vertices.tolist(),[],self.faces)
        mesh.update()
        mesh.polygons.foreach_set('use_smooth',[True]*len(self.faces))
        mesh.set_sharp_from_angle(angle=radians(30))
        if roll:
            # Give irregular CDT triangles the same local polish as their
            # neighbours. Keep walls, chamfers and hidden floors independent.
            radial = np.outer(np.cos(t),zero)+np.outer(np.sin(t),east)
            normal = radial-np.outer(rule_slope(y) if travelling else slope(y),axis)
            normal /= np.linalg.norm(normal,axis=1)[:,None]
            outer = radius if obj['pieceId'] in ('equator.face','vernier.register') else radius-INK
            ids = np.empty(len(mesh.loops),dtype='i')
            mesh.loops.foreach_get('vertex_index',ids)
            starts = np.empty(len(mesh.polygons),dtype='i')
            mesh.polygons.foreach_get('loop_start',starts)
            top = np.logical_and.reduceat(abs(nominal[ids]-outer)<.00001,starts)
            mask = np.repeat(top,np.diff(np.append(starts,len(ids))))
            normals = np.zeros((len(ids),3),dtype='f')
            normals[mask] = normal[ids[mask]]
            mesh.normals_split_custom_set(normals.tolist())


def _tick(stock, ink, x, a, b, w, radius):
    """An eased mouth, a short vertical wall and a rectangular enamel fill."""
    def corners(e):
        return [(x-w-e,a-e),(x+w+e,a-e),(x+w+e,b+e),(x-w-e,b+e)]
    mouth = corners(BEVEL)
    land = corners(0)
    previous = [stock.vertex(*v,radius) for v in mouth]
    for depth in (INK,FLOOR):
        at = [stock.vertex(*v,radius-depth) for v in land]
        for i in range(4):
            stock.faces.append((previous[i-1],previous[i],at[i],at[i-1]))
        previous = at
    stock.faces.append(tuple(at))
    base = [ink.vertex(*v,radius-FLOOR) for v in land]
    top = [ink.vertex(*v,radius-INK) for v in land]
    for i in range(4):
        ink.faces.append((base[i-1],base[i],top[i],top[i-1]))
    ink.faces.extend((tuple(reversed(base)),tuple(top)))
    return mouth


def _index(stock, red, x, radius):
    """Seat the pointer separately, leaving 0.25 mm to the black zero line."""
    half, bottom, tip = 1.56,-13.25,-10.55
    depth, bevel = .01,.045
    height = tip-bottom
    inradius = half*height/(half+hypot(height,half))
    cy = bottom+inradius
    corners = [(-half,bottom),(half,bottom),(0,tip)]
    # Subdivide all three sides before rolling the insert onto the cylinder.
    # The inset about the incentre gives the same bevel width on each edge.
    def contour(inset):
        scale = 1-inset/inradius
        return [(x+scale*(a+(c-a)*t/8),cy+scale*(b-cy+(d-b)*t/8))
                for (a,b),(c,d) in zip(corners,corners[1:]+corners[:1]) for t in range(8)]
    mouth = contour(0)
    rim = [stock.vertex(*v,radius) for v in mouth]
    bed = [stock.vertex(*v,radius-FLOOR) for v in mouth]
    foot = [red.vertex(*v,radius-FLOOR) for v in mouth]
    edge = [red.vertex(*v,radius-depth-bevel) for v in mouth]
    face = [red.vertex(*v,radius-depth) for v in contour(bevel)]
    for i in range(len(mouth)):
        stock.faces.append((rim[i-1],rim[i],bed[i],bed[i-1]))
        stock.faces.append((stock.vertex(x,cy,radius-FLOOR),bed[i-1],bed[i]))
        red.faces.append((red.vertex(x,cy,radius-FLOOR),foot[i],foot[i-1]))
        red.faces.append((foot[i-1],foot[i],edge[i],edge[i-1]))
        red.faces.append((edge[i-1],edge[i],face[i],face[i-1]))
        red.faces.append((red.vertex(x,cy,radius-depth),face[i-1],face[i]))
    return mouth


def _cut(stock, ink, pts, tris, radius):
    """Sink a closed pocket and share the floor's tessellation with the fill."""
    for tri in tris:
        stock.faces.append(tuple(stock.vertex(*pts[i],radius-FLOOR) for i in tri))
        ink.faces.append(tuple(ink.vertex(*pts[i],radius-FLOOR) for i in reversed(tri)))
        ink.faces.append(tuple(ink.vertex(*pts[i],radius-INK) for i in tri))
    for i,j in _boundary(tris):
        a,b = pts[i],pts[j]
        stock.faces.append((stock.vertex(*a,radius),stock.vertex(*b,radius),
                            stock.vertex(*b,radius-FLOOR),stock.vertex(*a,radius-FLOOR)))
        ink.faces.append((ink.vertex(*a,radius-FLOOR),ink.vertex(*b,radius-FLOOR),
                          ink.vertex(*b,radius-INK),ink.vertex(*a,radius-INK)))


def _plate(objects, moving, roll):
    from .study import ZERO, EAST, AXIS, CENTER, START
    key = 'vernier.' if moving else 'equator.'
    plate = objects[key+('register' if moving else 'face')]
    marks = objects[key+'ticks']
    if moving:
        section = profile(165.81,166.22,-17.45,-8.44,.15)
        start, span, tiles, steps = -.93,10.98,1,70
    else:
        section = profile(164.96,166,-8,7.65,.18)
        start, span, tiles, steps = START-4.5,10,36,32
    radius, low = section[1]
    high = section[2][1]
    width = radians(span)*radius
    stock, tick_ink = _Stock(None if moving else width*tiles), _Stock()
    ticks = {}
    # Keep the original division order even across the 360° seam. The test
    # measures the centroid of each successive group of eight fill vertices.
    for i in range(11 if moving else 360):
        w = .34 if i%10==0 else .233 if i%5==0 else .146
        if moving:
            x = radians(i*.9-start)*radius
            a,b = (-10.30 if i==0 else -13.1 if i%5==0 else -11.33),-8.67
        else:
            x = radians((i+4.5)%360)*radius
            a,b = -7.52,(-1.55 if i%10==0 else -2.95 if i%5==0 else -4.65)
        ticks[i] = _tick(stock,tick_ink,x,a,b,w,radius)

    knots = ([-17.30+2.7*i/15 for i in range(1,16)]+[-14.60+1.25*i/12 for i in range(1,13)]
             if moving else [-1.4+5.6*i/14 for i in range(15)]+[4.2+2.4*i/16 for i in range(1,17)])
    for tile in range(tiles):
        left = width*tile
        points, contours, labels = [],[],[]
        def loop(coords, label):
            contours.append(list(range(len(points),len(points)+len(coords))))
            points.extend(coords)
            labels.append(label)
        for i in ([0,5,10] if moving else [10*tile]):
            label = objects[key+'number'+str(i)]
            angle = i*.9 if moving else i+START
            front = direction(ZERO,EAST,angle)
            x = radians(angle-start)*radius-left
            for path in _outlines(label,front,AXIS.cross(front),AXIS,CENTER,radius):
                if sum(a.x*b.y-b.x*a.y for a,b in zip(path,path[1:]+path[:1]))<0:
                    path.reverse()
                loop([(x+p.x,p.y) for p in path],label)
        tile_ticks = [ticks[i%360] for i in (range(11) if moving else range(10*tile-4,10*tile+6))]
        for path in tile_ticks:
            loop([(x-left,y) for x,y in path],None)
        if moving:
            index = objects['vernier.index']
            red = _Stock()
            pointer = _index(stock,red,radians(-start)*radius,radius)
            loop(pointer,None)
            index.modifiers.clear()
            red.attach(index,ZERO,EAST,AXIS,CENTER,radius,start)
        # The grid limits chord error when the developed surface is rolled up.
        # Keep the graduation pockets clear to preserve their simple topology.
        for j in range(steps+1):
            x = width*j/steps
            points.extend(((x,low),(x,high)))
            if roll:
                # Add the very same knots on both sides of each 10° seam.
                # The last 2.4 mm turn through the steepest angle.
                for y in knots:
                    points.append((x,y))
            if 0 < j < steps and j%2==1:
                for y in np.linspace(low,high,11)[1:-1]:
                    if roll and (y<=-13.34 if moving else y>=-1.42):
                        continue
                    if not any(abs(x+left-(path[0][0]+path[1][0])*.5)<.44 and
                               path[0][1]-.01<y<path[2][1]+.01
                               for path in tile_ticks):
                        points.append((x,y))
        v,_,tri,sources,_,owners = delaunay_2d_cdt(points,[],contours,0,.0005,True)
        # Use the double-precision inputs at the panel borders. The CDT's
        # float output can otherwise straddle a weld boundary at the seam.
        xy = [points[src[0]] if src else p for p,src in zip(v,sources)]
        pts = [(left+x,y) for x,y in xy]
        groups = defaultdict(list)
        for f,ids in zip(tri,owners):
            if len(ids)%2==0:
                stock.faces.append(tuple(stock.vertex(*pts[i],radius) for i in f))
            elif labels[ids[0]] is not None:
                groups[labels[ids[0]]].append(f)
        for label, region in groups.items():
            ink = _Stock()
            _cut(stock,ink,pts,region,radius)
            ink.attach(label,ZERO,EAST,AXIS,CENTER,radius,start,roll)

    # Reconnect the original chamfers, back and ends to the incised face.
    previous = None
    for i in range(tiles*steps+1):
        x = i*width/steps
        row = [stock.vertex(x,h,r) for r,h in section]
        if previous is not None:
            for j in range(8):
                if j != 2:
                    stock.faces.append((previous[j-1],row[j-1],row[j],previous[j]))
        if i==0:
            first = row
        previous = row
    if moving:
        if roll:
            # Join every added vertex along both ends of the open rule.
            first[2:2] = [stock.vertex(0,y,radius) for y in knots]
            row[2:2] = [stock.vertex(width,y,radius) for y in knots]
        stock.faces.extend((tuple(first),tuple(reversed(row))))
        plate.modifiers.clear()
    stock.attach(plate,ZERO,EAST,AXIS,CENTER,radius,start,roll)
    tick_ink.attach(marks,ZERO,EAST,AXIS,CENTER,radius,start)


def engrave(root, roll=False, rule=False):
    """Replace the two smooth plate faces and their original raised numerals."""
    objects = {o['pieceId']:o for o in root.children_recursive if 'pieceId' in o}
    for moving in (False,True):
        _plate(objects,moving,rule if moving else roll)
