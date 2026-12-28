"""Centres of pixel rays in the actual housing, in local metres (U,V,Z).

The BVH uses Blender's loop triangulation. Interpolate the same smooth shell
normals, retaining the actual flat cuts. This is a geometric reference before
microfacet scattering, diffraction, filtering, glass reflections or sensor blur.
"""
from collections import Counter, namedtuple
from math import acos, degrees, hypot, sqrt, cos, sin, tau

from mathutils import Vector
from mathutils.bvhtree import BVHTree

from . import rig

SHELL = 'Glass · Hollow crown'
ROSE = 'Signal · Wind rose'
IVORY = 'Signal · Witness'
POLES = 'Signal · Polar wires'
RIM = 'Signal · Tidal divisions'
COLLAR = 'T0 · Polar mounts'
HOOPS = 'T0 · Meridians'
SELECT = (SHELL,'Glass · Dew',ROSE,IVORY,POLES,RIM,
          'Signal · Tensioners',COLLAR,HOOPS,'T0 · Enamel stand')
EPS = 2.e-6
F = rig.W*32/36
BARE_F = 576*140/36
R = 8.64*F/BARE_F    # Same physical patches as the first study
POINTS = {'near':(-.174,.121,0.), 'far':(-.224,.121,0.)}
Hit = namedtuple('Hit', 'p n obj mat')
Path = namedtuple('Path', 'hit entry exit last dirGlass dirIn')


class Tree:
    def __init__(self, scene, names=SELECT):
        ref = scene.objects[ROSE].matrix_world.inverted()
        self.xyz, self.faces, self.tags, self.smooth = [], [], [], {}
        for name in names:
            ob = scene.objects[name]
            assert not ob.modifiers
            tr = ref @ ob.matrix_world
            mesh = ob.data
            mesh.calc_loop_triangles()
            start = len(self.xyz)
            self.xyz.extend(tr @ v.co for v in mesh.vertices)
            slots = [m.name for m in mesh.materials]
            for t in mesh.loop_triangles:
                if name == SHELL and mesh.polygons[t.polygon_index].use_smooth:
                    self.smooth[len(self.faces)] = tuple(
                        (tr.to_3x3() @ mesh.corner_normals[k].vector).normalized() for k in t.loops)
                self.faces.append(tuple(k+start for k in t.vertices))
                self.tags.append((name,slots[t.material_index]))
        self.tree = BVHTree.FromPolygons(self.xyz,self.faces,all_triangles=True)

    def first(self, p, d):
        point,n,k,_ = self.tree.ray_cast(p,d)
        if k is None:
            return None
        if k in self.smooth:
            a,b,c = (self.xyz[i] for i in self.faces[k])
            u,v,w = b-a,c-a,point-a
            # Barycentric weights for 3D triangles, including the polar fans.
            cross = u.cross(v)
            inv = 1./cross.length_squared
            f = w.cross(v).dot(cross)*inv
            g = u.cross(w).dot(cross)*inv
            x,y,z = self.smooth[k]
            n = (x*(1-f-g)+y*f+z*g).normalized()
        return Hit(point,n,*self.tags[k])

    def through(self,p,d,index=1.52):
        a = self.first(p,d)
        if not a or a.obj != SHELL:
            return Path(a,None,None,d,None,d)
        t = refract(d,a.n,1./index)
        b = self.first(a.p+EPS*t,t)
        if b is None or b.obj != SHELL:
            return Path(b,a,None,t,t,d)
        out = refract(t,b.n,index)
        if out is None:
            return Path(None,a,b,None,t,d)
        return Path(self.first(b.p+EPS*out,out),a,b,out,t,d)


def refract(d,n,eta):
    if n.dot(d)>0:
        n = -n
    c = -n.dot(d)
    det = 1.-eta*eta*(1.-c*c)
    if det < 0:
        return None
    return (eta*d+(eta*c-sqrt(det))*n).normalized()


class Sensor:
    def __init__(self,s):
        cam = s.objects[ROSE].matrix_world.inverted() @ s.camera.matrix_world
        self.o = cam.translation
        self.rot = cam.to_3x3()
        self.inv = self.rot.transposed()

    def project(self,p):
        u,v,w = self.inv @ (Vector(p)-self.o)
        return Vector((rig.W/2-F*u/w,rig.H/2+F*v/w))

    def ray(self,x,y):
        return (self.rot @ Vector((x-rig.W/2,rig.H/2-y,-F))).normalized()

    def bare(self,pix,v):
        d = self.ray(*pix)
        return self.o+d*((v-self.o.y)/d.y)

    def solve(self, shell, target):
        """Trace via both interfaces and invert at constant local V."""
        target = Vector(target)
        q = self.project(target)

        def miss(pix):
            hit = shell.through(self.o,self.ray(*pix))
            if not hit.exit or not hit.last:
                raise ValueError(f'No transmitted ray at {pix}')
            p,d = hit.exit.p,hit.last
            delta = p + d*((target.y-p.y)/d.y) - target
            return Vector((delta.x,delta.z))

        for _ in range(12):
            e = miss(q)
            if e.length<2e-6:
                break
            u,v = (miss(q+off)-e for off in (Vector((.1,0)),Vector((0,.1))))
            det = u.x*v.y-u.y*v.x
            q -= .1*Vector(((v.y*e.x-v.x*e.y)/det,(u.x*e.y-u.y*e.x)/det))
        assert miss(q).length<1e-5
        return q

    def spot(self,target,depth=.12095):
        # Trace the ORIGINAL bare image circle to the 50 µm high black ink.
        c = self.project(target)
        return [self.bare(c+R*Vector((cos(i*tau/96),sin(i*tau/96))),depth)
                for i in range(96)]


def path_info(path):
    d = dict(hit=path.hit.obj if path.hit else None, material=path.hit.mat if path.hit else None)
    if path.exit:
        c = min(1.,abs(path.entry.n.dot(path.dirIn)))
        d.update(incidenceDeg=degrees(acos(c)), pathMm=(path.exit.p-path.entry.p).length*1000,
                 surface=path.entry.mat)
    return d


def housing(s,camera,all_parts,shell):
    evidence={}
    for sign,label in [(-1.,'lower'),(1.,'upper')]:
        z = Vector((0,0,sign))
        tip = .373*z
        assert min((v.co-tip).length for v in s.objects[POLES].data.vertices)<1.e-7
        a = all_parts.first(tip+EPS*z,z)
        b = all_parts.first(a.p+EPS*z,z)
        m = all_parts.first(b.p+EPS*z,z)
        assert a.obj==b.obj==SHELL and m.obj==COLLAR
        p = camera.solve(shell,tip)
        ray = all_parts.through(camera.o,camera.ray(*p))
        evidence[label] = dict(tipMm=list(tip*1000),innerMm=1000*a.p.dot(z),
            outerMm=1000*b.p.dot(z),metalMm=1000*m.p.dot(z),
            airGapMm=(a.p-tip).length*1000,outerGapMm=(m.p-b.p).length*1000,
            pixel=list(p),view=path_info(ray))
    return evidence


def marks(camera,all_parts,shell):
    """Save exact centre-pixel membership, plus an eroded core for the ink test."""
    rows={}
    for name,p in POINTS.items():
        centre = camera.solve(shell,p)
        bare = camera.project(p)
        ray = all_parts.through(camera.o,camera.ray(*centre))
        assert ray.hit.obj==IVORY and (ray.hit.p-Vector(p)).length<1.e-5
        pixels, core = [], []
        for j in range(int(centre.y)-12,int(centre.y)+13):
            for i in range(int(centre.x)-12,int(centre.x)+13):
                q = Vector((i+.5,j+.5))
                ray2 = all_parts.through(camera.o,camera.ray(*q))
                if (q-centre).length<=R+1:
                    assert ray2.hit and ray2.hit.obj==IVORY
                if not ray2.hit or ray2.hit.obj!=IVORY:
                    continue
                distance = (camera.project(ray2.hit.p)-bare).length
                if distance<=R:
                    assert abs(ray2.hit.p.y-.121)<.00001
                    pixels.append([i,j])
                    if distance<=R-2.25:
                        core.append([i,j])
        assert len(pixels)>130 and len(core)>58
        rows[name] = dict(worldLocalM=p, visible=path_info(ray), pixel=list(centre),
                          bare=list(bare), shift=list(centre-bare), pixels=pixels,core=core)
    return rows


def material_masks(camera,all_parts):
    """Physical marks, distinct metal surfaces and a clear sector outside the housing."""
    cx,cy = camera.project((0,0,0))
    sets = {k:[] for k in ('gilt','hoop','sky','stone')}
    facets={}
    for j in range(int(cy)-119,int(cy)+90):
        for i in range(int(cx)-116,int(cx)+96):
            ray = all_parts.through(camera.o,camera.ray(i+.5,j+.5))
            hit = ray.hit
            if not hit:
                continue
            if hit.obj==ROSE:
                sets['stone'].append([i,j])
                facets.setdefault(hit.mat.split(' · ')[-1],[]).append([i,j])
            if hit.obj==RIM and hit.mat.endswith('Fire gilt') and abs(hit.p.z)<.043 and abs(hit.p.x)<.16:
                sets['gilt'].append([i,j])
            if hit.obj==HOOPS and hit.p.y<-.31 and abs(hit.p.x)<.103 and 'Burnished' in hit.mat:
                sets['hoop'].append([i,j])
    for j in range(96,114):
        for i in range(696,724):
            if hypot(i-710,j-105)<8:
                assert all_parts.first(camera.o,camera.ray(i+.5,j+.5)) is None
                sets['sky'].append([i,j])
    for name,ids in sets.items():
        assert len(ids)>18,(name,len(ids))
    return sets,facets


def extra_marks(camera,parts):
    observed={}
    for label,x,y,r in [('warm',395,508,6),('glint',387,282,3)]:
        counts=Counter()
        for i in range(x-r,x+r):
            for j in range(y-r,y+r):
                if hypot(i+.5-x,j+.5-y)>r:
                    continue
                hit=parts.through(camera.o,camera.ray(i+.5,j+.5)).hit
                counts[hit.obj+' / '+hit.mat if hit else 'miss']+=1
        observed[label]=counts
    return observed


def aperture(sensor,parts):
    """First hits of centre rays in a fixed projected 382 mm nominal aperture.

    A clear path reaches the back wall. No inference about subsequent exit
    transmission, reflections or what is visible beyond the housing.
    """
    count=Counter()
    x,y,w,h=rig.BOX
    for j in range(y,y+h):
        for i in range(x,x+w):
            d=sensor.ray(i+.5,j+.5)
            if sensor.o.cross(d).length>.382:
                continue
            assert i!=x and i!=x+w-1 and j!=y and j!=y+h-1
            q=parts.through(sensor.o,d)
            if q.hit and q.hit.obj==SHELL and q.exit:
                count['backWall']+=1
            elif q.hit and q.hit.obj.startswith('Signal · '):
                count['stone' if q.hit.obj==ROSE else 'supportAndScale']+=1
            elif q.hit and q.hit.obj.startswith('T0 · '):
                count['frame']+=1
            else:
                count['otherOrTIR']+=1
    return dict(counts=count,openFraction=count['backWall']/sum(count.values()))
