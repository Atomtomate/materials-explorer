"""Sample the frozen gate, near light and solar disk at several ferry stations."""
from collections import Counter, defaultdict
from math import cos, radians, sin, sqrt, pi
import json

import check as c
from check import bpy,Vector,Z,F,port
from mathutils.kdtree import KDTree


def disc(azimuth,count):
    a,e = radians(azimuth),radians(8.2)
    d = Vector((sin(a)*cos(e),cos(a)*cos(e),sin(e)))
    u = d.cross(Z).normalized()
    v = d.cross(u)
    k = 1.-cos(radians(.65*.5))
    samples = []
    for j in range(count):
        z = 1.-k*(j+.5)/count
        t = pi*(3.-sqrt(5.))*j
        samples.append(d*z+sqrt(1.-z*z)*(cos(t)*u+sin(t)*v))
    return d,u,v,samples


def objects(s):
    targets = {o.name.removeprefix("T0 · "):o for o in s.objects
               if o.type=="MESH" and not o.hide_render and o.name.startswith("T0 · ")}
    tower = [targets[k] for k in ("Water towers","Beam · Lantern")]
    arch = [targets["Celestial gate"]]
    near = [targets[k] for k in ("Near · Tower on the rocks","Near · Lantern")]
    far = [targets[k] for k in ("Far · Tower on the rocks","Far · Lantern")]
    return dict(pier=tower,arch=arch,near=near,far=far,
                buoys=[targets["Mooring lights"]],staff=[targets["Tide staff"]])


def mask(tree,eye,ray,bounds,n,receiver=None):
    x0,y0,x1,y1 = bounds
    points = []
    for j in range(y0*n,y1*n):
        y = (j+.5)/n
        for i in range(x0*n,x1*n):
            x = (i+.5)/n
            direction = ray(x,y)
            p,_,_,depth = tree.ray_cast(eye,direction,240.)
            if p is None:
                continue
            if receiver is None:
                if p.z<0:
                    continue
            elif receiver.ray_cast(eye,direction,depth)[0] is not None:
                continue
            points.append((x,y,0.))
    return points


def index(points):
    kd = KDTree(len(points))
    for j,p in enumerate(points):
        kd.insert(p,j)
    kd.balance()
    return kd


def separation(points,kd):
    d,p = min((kd.find(q)[2],q) for q in points)
    return dict(distance=round(d,2),launch=p[:2],other=kd.find(p)[0][:2],
                overlap_px2=round(sum(kd.find(q)[2]<.01 for q in points)/4,2))


def name(label):
    return label.removeprefix("T0 · ").removeprefix("Tide Ferry · ")


def transmittance(bank,p,directions):
    tally = Counter()
    bvh,names = bank
    for d in directions:
        hit = bvh.ray_cast(p,d,240.)[2]
        tally[name(names[hit]) if hit is not None else "sky"] += 1
    return dict(tally)


def sunlight(ship,external,dx,dy,bearing,roots):
    # A grid oriented towards the sun samples exposed parts of the launch.
    # Trace the finite disk from these points through the actual structures.
    d,u,v,bundle = disc(bearing,31)
    centre = Vector(F._ORIGIN)+Vector((dx,dy,0.))
    entries = defaultdict(Counter)
    step = .032
    for i in range(-72,72):
        for j in range(-15,69):
            start = centre+d*5.+step*((i+.5)*u-(j+.5)*v)
            p,_,k,_ = ship[0].ray_cast(start,-d,9.)
            if p is None or p.z<0:
                continue
            entries[name(ship[1][k])].update(transmittance(external,p,bundle))
    pct = lambda row:round(100*row.get("sky",0)/sum(row.values()),2)
    return dict(az=bearing,admission={key:pct(row) for key,row in entries.items()},
                blocked=dict(Counter({k:v for k,v in sum(entries.values(),Counter()).items()
                                      if k!="sky"})),
                paths=sum(sum(row.values()) for row in entries.values()),
                runnerAdmission=[pct(transmittance(external,Vector(p),bundle)) for p in roots])


def check():
    s = c.build(gate=True)
    eye,project,ray = c.camera(s)
    groups = objects(s)
    external = c.tree(sum(groups.values(),[]))
    boats = [s.objects[k] for k in sorted(c.RIGID)]
    nearest = {}
    local = {}
    for key in ("pier","arch","near"):
        tree = c.tree(groups[key])[0]
        local[key] = tree
        area = mask(tree,eye,ray,(625,220,805,339),2)
        nearest[key] = index(area)
    for key in ("buoys","staff"):
        local[key] = c.tree(groups[key])[0]
    for az in (21.,22.5):
        d,_,_,bundle = disc(az,601)
        hit = eye+Vector((d.x,d.y,-d.z))*(eye.z/d.z)
        print(json.dumps(dict(az=az,sun=project(eye+d*182),mirror=project(hit),
                    eye=transmittance(external,eye,bundle),
                    sea=transmittance(external,hit,bundle))),flush=True)
    for dx,dy in c.PLACES:
        data = c.place(s,dx,dy)
        ship = c.tree(boats)
        assert not ship[0].overlap(external[0])
        for az in (21.,22.5):
            d,_,_,bundle = disc(az,601)
            hit = eye+Vector((d.x,d.y,-d.z))*(eye.z/d.z)
            assert transmittance(ship,eye,bundle)=={"sky":601}
            assert transmittance(ship,hit,bundle)=={"sky":601}
            assert ship[0].ray_cast(eye,hit-eye,(hit-eye).length)[0] is None
        for target in (port.GATE[0],port.TOWERS["Near"][0]):
            assert ship[0].ray_cast(eye,Vector(target)-eye,210.)[0] is None
        verts = [o.matrix_world@v.co for o in boats for v in o.data.vertices]
        verts = [max(verts,key=lambda p:p.dot(axis)) for axis in (
            Vector((0,1,0)),Vector((1,1,0)),Vector((.22,1,0)),Vector((.35,1,0)),
            Vector((.45,1,.1)),Vector((.21,1,.2)),Vector((.67,1,.19)))]
        points = mask(ship[0],eye,ray,(490,270,727,399),2)
        print(json.dumps(dict(dx=dx,dy=dy,
            sampledDistance_m={key:round(min(bvh.find_nearest(v)[3] for v in verts),2)
                         for key,bvh in local.items()},
            inlet={key:separation(points,kd) for key,kd in nearest.items()},
            sun_rays=[sunlight(ship,external,dx,dy,az,data.get("roots_m",c.BASE))
                      for az in (21.,22.5)])),flush=True)
        c.revert(s,dx)


if __name__=="__main__":
    check()
