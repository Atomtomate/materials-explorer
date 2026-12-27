"""Solid local-mm profiles and repeated cuts for the reading lamp."""
from math import cos, sin, tau, radians

from mathutils import Vector as V

from library.components.machining import link
from scenes.trial.workshop import FRONT, mesh, wire


def _tag(obj, key, slot, parent, origin, axis):
    obj.parent = parent
    obj['partId'] = key
    obj['slotId'] = slot
    obj.location = origin
    obj.rotation_mode = 'QUATERNION'
    obj.rotation_quaternion = FRONT.rotation_difference(axis.normalized())
    return obj


def edge(obj, radius):
    mod = obj.modifiers.new('Broken edge', 'BEVEL')
    mod.width = radius
    mod.segments = 3
    mod.harden_normals = True
    obj.modifiers.new('Planes', 'WEIGHTED_NORMAL').keep_sharp = True
    return obj


class Shop:
    """One parent per rigid body. Stock coordinates never depend on the arm angle."""
    def __init__(self, parent, origin, mats):
        self.parent = parent
        self.origin = origin
        self.m = mats
        self.density = 0

    def shape(self, key, p, n, verts, faces, slot, smooth=True, name=None):
        overrides = {'stem':'stem','pivot.nut':'knurl','pivot.left':'stop',
                     'pivot.right':'stop','socket.ring':'fitting','socket':'holder',
                     'pivot.screw':'screw','shade.chasing':'gilt','shade':'hem'}
        stock = self.m.get(overrides.get(key))
        obj = mesh(name or 'Lamp · '+key, verts, faces, stock or self.m[slot], smooth)
        if smooth:
            obj.data.set_sharp_from_angle(angle=radians(37))
        return _tag(obj, key, slot, self.parent, p-self.origin, n)

    def lathe(self, key, p, n, profile, slot, *, count=96, hole=False,
              name=None, flute=None, shift=None):
        """Stations are (height, radius[, stock for the run to the next station]).
        A hollow profile returns down the bore, then closes along the first annulus.
        """
        if self.density:
            from .forming import finish_edges
            profile = finish_edges(key,profile,self.density)
            if self.density == 2 and key != 'shade':
                count *= 3 if key in {'pivot.nut','socket.ring','balance.lock'} else 2
        verts, faces, runs, stocks = [], [], [], [slot]
        for j, (h, r, *_) in enumerate(profile):
            d = shift(j) if shift else V((0,0,0))
            for i in range(count):
                a = tau*i/count
                s = r + (flute(j,a) if flute else 0)
                verts.append(V((s*cos(a),s*sin(a),h))+d)
        for j, row in enumerate(profile if hole else profile[:-1]):
            a, b = j*count, ((j+1)%len(profile))*count
            for i in range(count):
                k = (i+1)%count
                faces.append((a+i,a+k,b+k,b+i))
            stock = row[2] if len(row)>2 else slot
            if stock not in stocks:
                stocks.append(stock)
            runs.extend([stocks.index(stock)]*count)
        if not hole:
            faces.extend((tuple(reversed(range(count))),tuple(range(len(verts)-count,len(verts)))))
            runs.extend((0,0))
        obj = self.shape(key,p,n,verts,faces,slot,name=name)
        for stock in stocks[1:]:
            coating = {'pivot.wheel':'dial','shade':'shade_band','socket':'socket_band'}
            extra = self.m.get(coating.get(key)) if stock=='ink' else None
            obj.data.materials.append(extra or self.m[stock])
        obj.data.polygons.foreach_set('material_index',runs)
        return obj

    def ring(self,key,p,n,a,b,r,slot,inside=0,bevel=.18,**options):
        c = min(bevel,.42*(b-a),.41*(r-inside))
        path = [(a,r-c),(a+c,r),(b-c,r),(b,r-c)]
        if inside:
            path.extend(((b,inside),(a,inside)))
        return self.lathe(key,p,n,path,slot,hole=bool(inside),**options)

    def knurl(self,key,p,n,a,b,r,slot,teeth=48,depth=.31,inside=0):
        def cut(j,angle):
            return depth*(.5+.5*cos(angle*teeth)) if j in (1,2) else 0
        return self.ring(key,p,n,a,b,r,slot,inside,.19,count=teeth*4,flute=cut)

    def tube(self,key,points,r,slot):
        # Centreline in the same arm frame as the ferrules, including its end caps.
        obj = wire('Lamp · '+key,[q-points[0] for q in points],r,self.m.get('tube',self.m[slot]))
        if self.density == 2:
            obj.data.bevel_resolution = 30  # 4 + 2n = 64 across each bend
        return _tag(obj,key,slot,self.parent,points[0]-self.origin,FRONT)

    def slabs(self,key,p,n,paths,a,b,slot,bevel=0):
        verts, faces = [], []
        for path in paths:
            if sum(v[0]*w[1]-v[1]*w[0] for v,w in zip(path,path[1:]+path[:1]))<0:
                path = list(reversed(path))
            v, k = len(verts), len(path)
            verts.extend((x,y,z) for z in (a,b) for x,y in path)
            faces.extend((v+i,v+(i+1)%k,v+k+(i+1)%k,v+k+i) for i in range(k))
            faces.extend((tuple(reversed(range(v,v+k))),tuple(range(v+k,v+2*k))))
        obj = self.shape(key,p,n,verts,faces,slot,False)
        if bevel:
            edge(obj,bevel)
            if self.density == 2:
                obj.modifiers[0].segments = 6
        return obj

    def screw(self,key,p,n,r,angle=0):
        """Two cheeks over a blued floor. The slot is open at both ends."""
        self.ring(key+'.seat',p,n,-.16,.19,r+.24,'oxide',bevel=.08,count=56)
        if self.density:
            from .spindle import screw_cap
            return screw_cap(self,p,n,key,r/4.3,.19,angle)
        half = [(r*cos(i*tau/80),r*sin(i*tau/80)) for i in range(2,39)]
        paths = [[(s*(x*cos(angle)-y*sin(angle)),s*(x*sin(angle)+y*cos(angle)))
                  for x,y in half] for s in (-1,1)]
        return self.slabs(key,p,n,paths,.19,.19+r*.19,'steel',r*.047)


def bezier(a,b,c,d,steps=40):
    return [a*(1-t)**3 + b*3*t*(1-t)**2 + c*3*t*t*(1-t) + d*t**3
            for t in (i/steps for i in range(steps+1))]


def arc(lo,hi,r1,r2):
    return [(-r*sin(a),r*cos(a)) for r,i0,i1 in ((r1,lo,hi),(r2,hi,lo))
            for a in (radians(i0+(i1-i0)*i/16) for i in range(17))]
