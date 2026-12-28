"""Direct T5 sight and illumination through the original glass. Geometry only."""
from collections import Counter
import json
from math import acos,cos,degrees,radians,sin,sqrt,tan
import sys

import check as c
from check import bpy,Vector,BVHTree,bow,ROOT

C = Vector((-.98,-.25,2.025))
Z = Vector((0,0,1))
GLASS = "Glass · Hollow crown"
ROSE = "Signal · Wind rose"
METER = {"Signal · Witness","Signal · Tidal divisions"}
CUT = .00002


def direction(azimuth,altitude):
    a,e = radians(azimuth),radians(altitude)
    return Vector((sin(a)*cos(e),cos(a)*cos(e),sin(e)))


SUN = direction(21,8.2)
MOON = direction(119,29)
DAY = direction(38,37)
# Angular supports of high_air.breaks and high_air.offing(slivers=True).
# Use the actual widths and ignore the noise at the edge of each opening.
OPENINGS = [(direction(az,el),w,h,kind) for az,el,w,h,kind in (
    (-134,32,.75,1.,"broad"),(-75,21,.176,1.,"narrow"),(-117,24,.149,1.,"narrow"),
    (124,47,.229,1.,"narrow"),(-156,38,.503,.565,"bank"),(133,36,.309,.56,"bank"),
    (-66,36,.217,.266,"rim"),(152,34,.156,.384,"rim"))]
assert (SUN-Vector(c.DOC["natural"]["direction"])).length<.00001
night = json.loads((ROOT.parent/"coast-11"/"night.json").read_text(encoding="utf-8"))
assert (MOON-Vector(night["natural"]["direction"])).length<.00001


class Facets:
    """World-space Blender triangles with interpolated shading normals."""
    def __init__(self,obj,span=None):
        mat = obj.matrix_world
        normal = mat.to_3x3().inverted().transposed()
        mesh = obj.data
        mesh.calc_loop_triangles()
        self.v = [mat @ p.co for p in mesh.vertices]
        self.f,self.n,self.finishes = [],[],[]
        for tri in mesh.loop_triangles:
            if span is not None and not span[0]<=tri.polygon_index<span[1]:
                continue
            self.f.append(tuple(tri.vertices))
            self.n.append(tuple((normal @ Vector(n)).normalized() for n in tri.split_normals))
            self.finishes.append(mesh.materials[tri.material_index].name)
        self.tree = BVHTree.FromPolygons(self.v,self.f,all_triangles=True)

    def smooth(self,p,i,d):
        a,b,z = (self.v[j] for j in self.f[i])
        u,v,w = b-a,z-a,p-a
        uu,vv,uv,uw,vw = u.dot(u),v.dot(v),u.dot(v),u.dot(w),v.dot(w)
        den = uu*vv-uv*uv
        j,k = (vv*uw-uv*vw)/den,(uu*vw-uv*uw)/den
        n0,n1,n2 = self.n[i]
        n = (n0*(1.-j-k)+n1*j+n2*k).normalized()
        return -n if n.dot(d)>0 else n


def snell(d,n,eta):
    # The normal faces the incident medium. Ignore roughness and absorption.
    ci = -n.dot(d)
    f = 1.-eta*eta*(1.-ci*ci)
    if f<0:
        return None
    return (d*eta+n*(eta*ci-sqrt(f))).normalized()


class Rig:
    def __init__(self,scene):
        self.s = scene
        self.obj = scene.objects[bow._CARRIER]
        self.lens = Facets(scene.objects[GLASS])
        self.ior = c.DOC["parts"]["glass"]["ior"]
        metal = [o for o in scene.objects if o.type=="MESH" and not o.hide_render and
                 o.name not in (GLASS,"Glass · Dew",bow._CARRIER,"T0 · Rising steam") and
                 not o.name.startswith("Signal · ")]
        self.opaque = c.tree(metal)[0]
        self.dew = c.tree([scene.objects["Glass · Dew"]])[0]
        self.fixed = c.split(self.obj,False)
        self.inside,self.labels = c.tree([o for o in scene.objects if o.name.startswith("Signal · ")])
        self.eye = scene.camera.matrix_world.translation
        self.rot = scene.camera.matrix_world.to_3x3()
        self.focal = 1024.*scene.camera.data.lens/scene.camera.data.sensor_width

    def stop(self,p,d,t=5.,shadow=False):
        trees = (self.fixed,self.opaque) if shadow else (self.fixed,self.opaque,self.dew)
        for tree in trees:
            dist = tree.ray_cast(p,d,t)[3]
            if dist is not None:
                t = dist
        return t

    def through(self,p,d,n):
        v = snell(d,n,1./self.ior)
        if v is None:
            return None
        q,face,j,r = self.lens.tree.ray_cast(p+CUT*v,v,.18)
        if q is None or (q-C).length>.387:
            return None
        w = snell(v,self.lens.smooth(q,j,v),self.ior)
        if w is None:
            return None
        f = self.inside.ray_cast(q+CUT*w,w,.80)[2]
        return self.labels[f] if f is not None else None


def trial_bevel(obj,bearing):
    """Broaden the rolled bevel over the outer channel in the probe only."""
    m = obj.data
    begin = min(m.polygons[bow._span(m)[0]].vertices)
    normal = Vector((sin(bearing),-cos(bearing),0))
    for row,ax,r in ((2,-1.,.51),(3,-.799,1.),(8,.799,1.),(9,1.,.51)):
        for j in range(192):
            v = m.vertices[begin+row*192+j]
            p = v.co-c.C
            assert abs(abs(p.dot(normal))-(.009 if row in (2,9) else .00792))<.000003
            d = (p-normal*p.dot(normal)).normalized()
            v.co = c.C+normal*(.009*ax)+d*(.45+.0068*r)
    m.update()


class Candidate:
    def __init__(self,rig,a,wide=False):
        self.rig,self.angle = rig,a
        self.wide = wide
        if a!=bow._ORIGINAL:
            bow.build(rig.s,bearing=a)
            if wide:
                trial_bevel(rig.obj,a)
            bpy.context.view_layer.update()
        self.band = Facets(rig.obj,bow._span(rig.obj.data))
        if a!=bow._ORIGINAL:
            bow.restore(rig.s)
        self.m = Counter()
        self.rows = []
        self.sunMax = {"dawn":-1.,"moon":-1.,"day":-1.}
        self.glint = Counter()

    def visible(self,p,i,d,x,y):
        self.m["metal"] += 1
        self.m["front" if (p-C).dot(d)<0 else "back"] += 1
        if 160<=y<205:
            self.rows.append(x)
        n = self.band.smooth(p,i,d)
        v = d.reflect(n)
        origin = p+CUT*v
        if (self.rig.stop(origin,v,2.)<2. or
                self.band.tree.ray_cast(origin,v,2.)[2] is not None or
                self.rig.lens.tree.ray_cast(origin,v,2.)[2] is not None):
            self.m["reflectLocal"] += 1
            return
        if v.z>0:
            self.m["sky"] += 1
            windows = set()
            for axis,width,height,key in OPENINGS:
                a = v-axis
                a.z /= height
                if a.length<width:
                    windows.add(key)
            for key in windows:
                self.m[key] += 1
        for key,source in (("dawn",SUN),("moon",MOON),("day",DAY)):
            alignment = v.dot(source)
            self.sunMax[key] = max(self.sunMax[key],alignment)
            if alignment>cos(radians(7)):
                self.glint[key] += 1

    def report(self,step):
        return dict(bearing=self.angle,wide=self.wide,
                    area_px2={k:round(value*step**2,3) for k,value in self.m.items()},
                    equatorBounds=[round(min(self.rows),2),round(max(self.rows),2)] if self.rows else [],
                    equatorMeanWidth=round(len(self.rows)*step**2/45.,2),
                    minReflectionAngle_deg={k:round(degrees(acos(min(1.,a))),3)
                                            for k,a in self.sunMax.items()},
                    within7deg_px2={k:round(v*step**2,2) for k,v in self.glint.items()})


def camera(rig,candidates,samples=1):
    a = samples
    counts = Counter()
    for j in range(41*a,330*a):
        y = (j+.5)/a
        for i in range(74*a,384*a):
            x = (i+.5)/a
            d = (rig.rot @ Vector(((x-512)/rig.focal,(288-y)/rig.focal,-1.))).normalized()
            eye = rig.eye
            limit = rig.stop(eye,d)
            p,face,f,r = rig.lens.tree.ray_cast(eye,d,limit)
            key,reflected = None,None
            if p is not None:
                limit = r
                n = rig.lens.smooth(p,f,d)
                target = rig.through(p,d,n)
                key = "star" if target==ROSE else "scale" if target in METER else None
                if key:
                    counts[key] += 1
                ray = d.reflect(n)
                origin = p+CUT*ray
                reflected = (origin,ray,rig.stop(origin,ray,1.2))
            for variant in candidates:
                q,g,m,t = variant.band.tree.ray_cast(eye,d,limit)
                if q is not None:
                    variant.visible(q,m,d,x,y)
                    if key:
                        variant.m[key+"Blocked"] += 1
                elif reflected and variant.band.tree.ray_cast(*reflected)[2] is not None:
                    variant.m["bandOnGlass"] += 1
                    if key:
                        variant.m[key+"Reflection"] += 1
    print("Inlet",json.dumps({k:v/a**2 for k,v in counts.items()}),flush=True)
    for variant in candidates:
        print(json.dumps(variant.report(1./a)),flush=True)


def light(rig,variants,name,toward,diameter,full=False):
    u = toward.cross(Z).normalized()
    v = toward.cross(u)
    disk = [(0.,0.)]
    if full:
        disk += [(.85,0.),(-.85,0.),(0.,.85),(0.,-.85)]
    available = Counter()
    trials = [Counter() for _ in variants]
    for du,dv in disk:
        radius = tan(radians(diameter*.5))
        d = -(toward+radius*(du*u+dv*v)).normalized()
        step = .004
        for j in range(-90,90):
            y = (j+.5)*step
            for i in range(-90,90):
                x = (i+.5)*step
                if x*x+y*y>.36**2:
                    continue
                start = C-d*1.35+u*x+v*y
                p,g,f,r = rig.lens.tree.ray_cast(start,d,1.4)
                if p is None or rig.stop(start,d,r,shadow=True)<r:
                    continue
                n = rig.lens.smooth(p,f,d)
                # The actual T4 material uses straight transparent shadow
                # rays. Check a physical two-surface Snell path separately.
                idx = rig.inside.ray_cast(p,d,.80)[2]
                actual = rig.labels[idx] if idx is not None else None
                refracted = rig.through(p,d,n)
                keys = []
                for prefix,target in (("shadow",actual),("glass",refracted)):
                    if target==ROSE:
                        keys.append(prefix+"Star")
                    elif target in METER:
                        keys.append(prefix+"Scale")
                if not keys:
                    continue
                available.update(keys)
                for variant,row in zip(variants,trials):
                    if variant.band.tree.ray_cast(start,d,r)[2] is None:
                        row.update(keys)
    print(name,json.dumps(dict(available=available,diskSamples=len(disk),passes={
        v.angle:{k:round(100.*r[k]/total,2) for k,total in available.items()}
        for v,r in zip(variants,trials)})),flush=True)


if __name__=="__main__":
    scene = c.assembly()
    rig = Rig(scene)
    options = [bow._ORIGINAL,bow._BEARING]
    if "--survey" in sys.argv:
        options.extend([-.90,-.98,-1.04,-1.16,-1.21])
    tests = [Candidate(rig,a) for a in dict.fromkeys(options)]
    if "--bevel" in sys.argv:
        tests.append(Candidate(rig,bow._BEARING,True))
    fine = "--fine" in sys.argv
    camera(rig,tests,2 if fine else 1)
    if "--bevel" in sys.argv:
        # The bevel test concerns the visible cross section only.
        sys.exit(0)
    for config in (("dawn",SUN,.65),("moon",MOON,1.56),("day",DAY,.59)):
        light(rig,tests,*config,full=fine)
