"""Small machining operations shared by the transit and its reading carriage."""
from math import cos, sin, tau, radians, ceil, pi
import bpy
from mathutils import Vector as V
from studio import mesh, soften, ball
from scenes.trial.workshop import axial, wire, many
from library.components.machining import FONT
from library.trial.window import basis
from .machined import turned


def direction(a, b, deg):
    t = radians(deg)
    return a*cos(t) + b*sin(t)


def profile(r, R, z, Z, e=.25):
    """Chamfered annulus section in radial, axial order."""
    return [(R-e,z),(R,z+e),(R,Z-e),(R-e,Z),(r+e,Z),(r,Z-e),(r,z+e),(r+e,z)]


def link(name):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.empty_display_size = 3
    return obj


class Parts:
    """Two sampling levels on the same tool paths. Keep the sky drawing fixed."""
    def __init__(self, m, root, group, center, fine=True):
        if type(fine) is not bool:
            raise ValueError('fine must be boolean')
        self.m, self.root, self.group, self.c = m, root, group, center
        self.fine = fine and group != 'stars'

    def turned(self, obj, p, n):
        """Record the lathe centre and axis only for the local finishing pass."""
        return turned(obj, p, n) if 'gilt' in self.m else obj

    def add(self, obj, key, slot):
        obj['partId'] = self.group
        obj['pieceId'] = self.group + '.' + key
        obj['slotId'] = slot
        obj.parent = self.root
        obj.name = 'SG · ' + obj['pieceId']
        return obj

    def turn(self, key, axis, section, slot, p=None, hollow=False, steps=80):
        p = self.c if p is None else p
        # Bisect each angular interval. The shoulder stations, bores, and
        # machined flats of the supplied profile stay exactly where they were.
        obj = axial(key,p,axis,section,self.m[slot],steps*2 if self.fine else steps,hollow)
        return self.turned(self.add(obj,key,slot),p,axis)

    def band(self, key, axis, section, slot, p=None, steps=256):
        return self.turn(key,axis,[(z,r) for r,z in section],slot,p,True,steps)

    def pin(self, key, a, b, radius, slot, e=.25, steps=48):
        h = (b-a).length
        e = min(e, h*.44, radius*.45)
        return self.turn(key,b-a,[(0,radius-e),(e,radius),(h-e,radius),(h,radius-e)],slot,a,steps=steps)

    def bead(self, key, p, radius, slot, steps=32):
        if self.fine:
            steps *= 2
        return self.add(ball(key,p,radius,self.m[slot],steps),key,slot)

    def line(self, key, pts, r, slot, loop=False):
        obj = wire(key,pts,r,self.m[slot],loop)
        if self.fine:
            obj.data.bevel_resolution = 5
        return self.add(obj,key,slot)

    def strokes(self, key, paths, r, slot, loop=False):
        return self.add(many(key,paths,r,self.m[slot],loop,3 if self.fine else 1),key,slot)

    def ring(self, key, p, n, r, w, slot, steps=100):
        sides = 24 if self.fine else 12
        return self.band(key,n,[(r+w*cos(tau*i/sides),w*sin(tau*i/sides)) for i in range(sides)],
                         slot,p,steps)

    def solid(self, key, vertices, faces, slot, bevel=0, smooth=False):
        o = mesh(key,vertices,faces,self.m[slot],smooth)
        if smooth:
            o.data.set_sharp_from_angle(angle=radians(32))
        if bevel:
            soften(o,bevel,5 if self.fine else 3)
            o.modifiers.new('Face normals','WEIGHTED_NORMAL').keep_sharp = True
        return self.add(o,key,slot)

    def arc(self, key, u, v, lo, hi, section, slot, bevel=0, pitch=.7):
        """Sweep a closed, counterclockwise (r, z) section along part of a circle."""
        n = u.cross(v)
        k = ceil((hi-lo)/pitch)*(2 if self.fine else 1)
        size = len(section)
        path = [direction(u,v,lo+(hi-lo)*i/k) for i in range(k+1)]
        vertices = [self.c+r*d+z*n for d in path for r,z in section]
        faces = [(a+j,a+j+size,a+(j+1)%size+size,a+(j+1)%size)
                 for a in range(0,k*size,size) for j in range(size)]
        faces.extend([tuple(range(size)),tuple(reversed(range(k*size,(k+1)*size)))])
        return self.turned(self.solid(key,vertices,faces,slot,bevel,True),self.c,n)

    def prism(self, key, p, x, y, outline, start, end, slot, bevel=0):
        n = x.cross(y)
        if sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(outline,outline[1:]+outline[:1]))<0:
            outline = outline[::-1]
        vertices = [p+x*i+y*j+n*k for k in (start,end) for i,j in outline]
        count = len(outline)
        faces = [(i,(i+1)%count,(i+1)%count+count,i+count) for i in range(count)]
        faces.extend([tuple(reversed(range(count))),tuple(range(count,count*2))])
        return self.solid(key, vertices, faces, slot, bevel)

    def screw(self, key, p, n, r, angle=35):
        """Blued screw, two eased half-heads over a recessed dark slot."""
        self.turn(key+'.setting',n,[(-.33,r*1.4),(.16,r*1.4),(.42,r*1.22),(.44,r)],'gold',p,steps=36)
        self.pin(key+'.sink',p+n*.43,p+n*.58,r*1.13,'black',.04)
        _,a,b = basis(n)
        x = direction(a,b,angle)
        y = n.cross(x)
        steps = 36 if self.fine else 18
        for side in (-1,1):
            arc = [(r*cos(.128+(pi-.256)*j/steps), r*sin(.128+(pi-.256)*j/steps)) for j in range(steps+1)]
            cheek = self.prism(key+'.cheek'+str(side),p,x*side,y*side,arc,.56,.58+r*.27,'steel',r*.065)
            if 'cabochon' in self.m:
                self.turned(cheek,p,n)

    def wheel(self, key, p, n, r, h, count, slot):
        """Reeded grip with milled valleys and raised, chamfered lands."""
        _,u,v = basis(n)
        # Resolve the curved crest without subdividing a flat cutter flank.
        section = [(.05,.82),(.32,0),(.68,0),(.95,.82)]
        if self.fine:
            section.insert(2,(.5,0))
        rays = [(direction(u,v,360*(i+f)/count), r-depth)
                for i in range(count) for f,depth in section]
        k = len(rays)
        verts = [p+d*(R-cut)+n*z for z,cut in [(0,.45),(.55,0),(h-.55,0),(h,.45)] for d,R in rays]
        faces = [(a+j,a+(j+1)%k,a+k+(j+1)%k,a+k+j) for a in range(0,k*3,k) for j in range(k)]
        faces.extend([tuple(reversed(range(k))),tuple(range(k*3,k*4))])
        return self.turned(self.solid(key,verts,faces,slot,.065),p,n)

    def legend(self, key, body, p, x, y, radius, size, slot):
        """Bend the bundled Cinzel outlines onto the rail. No font objects left in the scene."""
        data = bpy.data.curves.new('Type','FONT')
        data.font = bpy.data.fonts.load(str(FONT),check_existing=True)
        data.body = body
        data.align_x = data.align_y = 'CENTER'
        data.size = size
        data.offset = size*.006
        data.extrude = .047
        data.resolution_u = 8 if self.fine else 4
        obj = bpy.data.objects.new('Type',data)
        bpy.context.collection.objects.link(obj)
        glyph = bpy.data.meshes.new_from_object(obj)
        bpy.data.objects.remove(obj,do_unlink=True)
        bpy.data.curves.remove(data)
        normal = x.cross(y)
        for point in glyph.vertices:
            a,b,z = point.co
            t = a/radius
            point.co = p + (x*sin(t)+normal*cos(t))*(radius+z) + y*b
        glyph.update()
        glyph.materials.append(self.m[slot])
        label = bpy.data.objects.new(key,glyph)
        bpy.context.collection.objects.link(label)
        return self.add(label,key,slot)
