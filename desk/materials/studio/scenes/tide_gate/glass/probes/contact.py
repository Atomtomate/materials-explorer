"""Evaluate the actual first path, shell, wet seams and frozen mounts. No renders."""
import argparse
from hashlib import sha256
from importlib import import_module
import json
from pathlib import Path
import numpy as np
import bpy
import cycles_device
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from .. import module as glass, test
from .measure import background_masks, jewel_masks
from .rays import Camera, direction, dot, polar, ring, unit
from .run import FROZEN, hatch, treatment, digest

CAP_VERTICES = 24*10+1  # shared perimeter, nine upper rings, apex


def arrays(mesh):
    mesh.calc_loop_triangles()
    pts = np.empty((len(mesh.vertices),3),np.float32)
    mesh.vertices.foreach_get('co',pts.ravel())
    ids = np.empty((len(mesh.loop_triangles),3),np.int32)
    mesh.loop_triangles.foreach_get('vertices',ids.ravel())
    return pts.astype(float),ids


def localmesh(obj,shell):
    transform = shell.matrix_world.inverted() @ obj.matrix_world
    xyz,faces = arrays(obj.data)
    return xyz@np.asarray(transform.to_3x3()).T+np.asarray(transform.translation),faces


def tree(xyz,faces):
    return BVHTree.FromPolygons(xyz.tolist(),faces.tolist(),all_triangles=True)


class Tracer:
    """Trace through the actual triangles, interpolating their corner normals."""
    def __init__(self,mesh):
        xyz,indices = arrays(mesh)
        ids = np.empty_like(indices)
        mesh.loop_triangles.foreach_get('loops',ids.ravel())
        normals = np.empty((len(mesh.corner_normals),3),np.float32)
        mesh.corner_normals.foreach_get('vector',normals.ravel())
        self.vertices = xyz[indices]
        self.normals = normals[ids].astype(float)
        self.tree = tree(xyz,indices)
        # Each geometric and shading normal must point towards air.
        p,q,r = self.vertices.transpose(1,0,2)
        cross = np.cross(q-p,r-p)
        radius = np.linalg.norm(xyz,axis=1)
        outer = np.linalg.norm(p,axis=1)>.390
        radial = unit(p)*np.where(outer,1,-1)[:,None]
        orientation = dot(unit(cross),radial)
        shade = dot(self.normals,unit(cross)[:,None,:])
        assert orientation.min()>.84 and shade.min()>.84
        assert np.isfinite(self.normals).all()
        assert abs(np.linalg.norm(self.normals,axis=-1)-1).max()<1e-4
        assert radius.min()>.378 and radius.max()<.402
        assert not test.boundary(mesh)
        self.details = dict(outerTris=int(outer.sum()),innerTris=int((~outer).sum()),
                            minCosToRadial=float(orientation.min()),
                            minCosShadingToTriangle=float(shade.min()),
                            minExteriorVertexMm=float(radius[radius>.39].min()*1000),
                            maxExteriorVertexMm=float(radius.max()*1000),
                            closestCavityMm=self.tree.find_nearest(Vector())[3]*1000)

    def hit(self,org,d,ratio=None):
        n = len(d)
        pts = np.empty_like(d)
        ids = np.empty(n,dtype=int)
        for k,(o,u) in enumerate(zip(org,d)):
            pt,_,idx,_ = self.tree.ray_cast(Vector(o),Vector(u))
            assert idx is not None
            pts[k] = pt
            ids[k] = idx
        p,q,r = self.vertices[ids].transpose(1,0,2)
        ab,ac,ad = q-p,r-p,pts-p
        a,b,c = dot(ab,ab),dot(ab,ac),dot(ac,ac)
        h,k = dot(ab,ad),dot(ac,ad)
        det = a*c-b*b
        v,w = (c*h-b*k)/det,(a*k-b*h)/det
        weights = np.stack((1-v-w,v,w),axis=-1)
        normal = unit((self.normals[ids]*weights[...,None]).sum(axis=1))
        normal *= np.where(dot(d,normal)<0,1,-1)[:,None]
        if ratio is None:
            return pts,normal
        cos_i = -dot(d,normal)
        cos_t2 = 1-ratio*ratio*(1-cos_i*cos_i)
        assert np.all(cos_t2>0)
        return pts,d*ratio+normal*(ratio*cos_i-np.sqrt(cos_t2))[:,None]

    def footprint(self,cam,nominal):
        d = unit(cam.path(nominal)-cam.eye).reshape(-1,3)
        p,d = self.hit(np.broadcast_to(cam.eye,d.shape),d,1/glass.CROWN)
        q,d = self.hit(p+1e-5*d,d,glass.CROWN)
        hit = q-d*(q[:,1]/d[:,1])[:,None]
        return hit.reshape(nominal.shape)


def mark_hits(tracer,cam,ids):
    """Where do the smooth reference rays actually strike the chart?"""
    targets = ring(.1535,ids*np.pi/40)
    pts = tracer.footprint(cam,targets)
    error = np.linalg.norm(pts-targets,axis=-1)
    a = np.arctan2(pts[:,2],pts[:,0])-ids*np.pi/40
    width = np.where(ids%5==0,.012,.006)
    # Tick ends are chords. Use the actual projection along the centre line.
    direction = np.linalg.norm(pts,axis=1)*np.cos(a)
    inside = ((abs(np.sin(a))<np.sin(width)) & (np.cos(a)>0) &
              (direction>=np.where(ids%5==0,.142,.151)*np.cos(width))&
              (direction<=.157*np.cos(width)))
    return inside,error


def margin(tracer):
    """A first-path angular tolerance test, not a series of renders."""
    sweep = {}
    for angle in [0,*range(28,46)]:
        cam = Camera(spin=angle)
        ids = np.arange(80)
        inside,error = mark_hits(tracer,cam,ids)
        sweep[str(angle)] = dict(hits=int(inside.sum()),maxErrorMm=float(error.max()*1000))
    return sweep


def split(tracer):
    """Count duplicated strokes of the outer gold ring on the first path."""
    out = {}
    cam = Camera()
    for name,c in [('right',0),('left',40)]:
        theta = (c+np.linspace(-7.5,7.5,151))[:,None]*np.pi/40
        # Continue well beyond the graduation. Cover both return faces
        # even where a probe ray lands far outside the original chart.
        radii = np.arange(.137,.310,.00025)[None,:]
        p = tracer.footprint(cam,ring(radii,theta))
        q = np.linalg.norm(p,axis=-1)
        # Follow the chart's actual 192-sided polygon, including the chords.
        ang = np.arctan2(p[...,2],p[...,0])
        apothem = np.cos(np.pi/192)
        w = q*np.cos(ang%(np.pi/96)-np.pi/192)/apothem
        ink = (w>=.161)&(w<=.164)
        # Require two consecutive radial samples to suppress single hits.
        ink = ink[:,1:] & ink[:,:-1]
        runs = np.count_nonzero(ink&~np.pad(ink[:,:-1],((0,0),(1,0))),axis=1)
        # Test each tick centre against its actual angular and radial extent.
        ids = np.arange(-7,8)+c
        inside,error = mark_hits(tracer,cam,ids)
        out[name] = dict(scans=len(theta),missing=int((runs==0).sum()),
                         single=int((runs==1).sum()),split=int((runs>=2).sum()),
                         splitProfiles=np.flatnonzero(runs>=2).tolist(),
                         mostBands=int(runs.max()),correct=int(inside.sum()),
                         missedMarks=(ids[~inside]%80).tolist(),
                         medianDisplacementMm=float(np.median(error)*1000),
                         worstDisplacementMm=float(error.max()*1000))
    return out


def visibility(mounts,skin,scene):
    eye = Camera(288,0,[0,0],36,[1024,576],(84,40))
    out = {}
    for mood,row,col in [('day',23,14),('dawn',26,2)]:
        az,el = import_module('hatch3.vault').KEY[mood][:2]
        light = direction(az,el)
        rec = {}
        for label in ('smooth','return'):
            if label == 'smooth':
                p = eye.reflected(light)
                normal = unit(p)
            else:
                # The central ray to the small polished bevel.
                ids = [1+(row+i-1)*144+col+j for i in (0,1) for j in (0,1)]
                verts = scene.objects['Glass · Hollow crown'].data.vertices
                point = np.mean([verts[i].co[:] for i in ids],axis=0)
                hit,n = skin.hit(eye.eye[None,:],unit(point-eye.eye)[None,:])
                p,normal = hit[0],n[0]
            e = unit(eye.eye-p)
            def blocked(d):
                hits = [m.ray_cast(Vector(p),Vector(d),3.) for m in mounts]
                distances = [h[3] for h in hits if h[0] is not None]
                return round(min(distances)*1000,3) if distances else None
            polar_a,azimuth = polar(p)
            specular = -e+2*dot(e,normal)*normal
            error = np.degrees(np.arccos(np.clip(dot(light,specular),-1,1)))
            sweep = {}
            for da in (-3,-1,0,1,3):
                source = direction(az+da,el)
                sweep[str(da)] = dict(metalToSunMm=blocked(source),
                    halfAngleErrorDeg=float(np.degrees(np.arccos(
                        np.clip(dot(unit(source+e),normal),-1,1)))))
            rec[label] = dict(polar=float(polar_a),azimuth=float(azimuth),
                              xy=(eye.project(p)+[84,40]).tolist(),sunErrorDeg=float(error),
                              metalToEyeMm=blocked(e),metalToSunMm=blocked(light),
                              azimuthOffset=sweep)
        out[mood] = rec
    return out


def visible_regions(mounts,beads,triangles):
    """Fixed 1x areas on the ideal sphere. Never threshold the rendered image."""
    cam = Camera(288,0,[0,0],36,[1024,576],(84,40))
    d = cam.pixels()
    b = -dot(d,cam.eye)
    disc = b*b-dot(cam.eye,cam.eye)+glass.OUTER**2
    distance = b-np.sqrt(np.maximum(disc,0))
    p = cam.eye+d*distance[...,None]
    theta,az = polar(p)
    # Top sectors, outside the clear cap. Include the two polished returns.
    arc = (disc>0)&(theta>=50)&(theta<72)
    left = arc&(az>=108)&(az<=180)
    right = arc&(az>=0)&(az<=72)
    # Direct camera samples hitting the wetted caps before the reference
    # sphere. The tangent limb can clear the sphere entirely.
    water = np.zeros_like(arc)
    counts = np.zeros(15,dtype=int)
    eye = Vector(cam.eye)
    def clear(v,depth):
        return all(m.ray_cast(eye,v,depth)[0] is None for m in mounts)
    for y,x in zip(*np.where(left|right)):
        if not clear(Vector(d[y,x]),float(distance[y,x])+.005):
            left[y,x] = right[y,x] = False
    for y,x in zip(*np.where((disc>-.011)&(p[...,2]<-.09))):
        limit = float(distance[y,x]) if disc[y,x]>0 else 4.
        v = Vector(d[y,x])
        hit,_,idx,t = beads.ray_cast(eye,v,limit)
        if hit is not None and clear(v,t):
            water[y,x] = True
            counts[triangles[idx,0]//CAP_VERTICES] += 1
    def spans(mask):
        runs = []
        for y,row in enumerate(mask):
            edges = np.flatnonzero(np.diff(np.r_[False,row,False]))
            runs.extend([y,int(a),int(b)] for a,b in edges.reshape(-1,2))
        return runs
    assert left.any() and right.any() and water.any()
    return dict(width=288,offset=[84,40],directDewPixels=counts.tolist(),
                rows={k:spans(mask) for k,mask in [('left',left),('right',right),('dew',water)]})


def check_outline(tracer,mounts,signal,regions):
    """Audit the fixed field samples against the actual frozen jewel mesh."""
    cam = Camera(288,0,[0,0],36,[1024,576],(84,40))
    background = background_masks(cam)
    labels = ('rose','flank','inside','outside',*background.keys())
    masks = (*jewel_masks(cam)[:4],*background.values())
    choice = np.logical_or.reduce(masks)
    rays = cam.pixels()[choice]
    org = np.broadcast_to(cam.eye,rays.shape)
    p,d = tracer.hit(org,rays,1/glass.CROWN)
    q,forward = tracer.hit(p+1e-5*d,d,glass.CROWN)
    hits = []
    for outside,front,inner,into in zip(rays,p,q,forward):
        if any(m.ray_cast(Vector(cam.eye),Vector(outside),float(np.linalg.norm(front-cam.eye)))[0]
               is not None for m in mounts):
            hits.append('Frame')
            continue
        # All parts of the signal are inside the cavity.
        nearest = (1.,'Beyond')
        for label,mesh in signal.items():
            hit,_,_,depth = mesh.ray_cast(Vector(inner),Vector(into),.81)
            if hit is not None and depth < nearest[0]:
                nearest = (depth,label.removeprefix('Signal · '))
        hits.append(nearest[1])
    out = {}
    # Omit the few side samples covered by a tensioner or the gilt scale
    # when describing background colour. Keep centres identical across trials.
    backdrop = np.logical_or.reduce(list(background.values()))
    excluded = np.flatnonzero(choice)[backdrop[choice] & (np.array(hits)!='Beyond')].tolist()
    assert regions.setdefault('backgroundExclusions',excluded)==excluded
    for label,mask in zip(labels,masks):
        values,counts = np.unique(np.array(hits)[mask[choice]],return_counts=True)
        out[label] = {str(k):int(v) for k,v in zip(values,counts)}
    return out


def fit(scene,kind,regions):
    shell = scene.objects['Glass · Hollow crown']
    drops = scene.objects['Glass · Dew']
    mesh,water = shell.data,drops.data
    assert not mesh.validate() and not water.validate()
    tracer = Tracer(mesh)
    result = tracer.details
    join = test.boundary(mesh,2)
    assert join == test.boundary(water) and len(join)==360
    points,triangles = arrays(water)
    assert min(p.area for p in water.polygons)>0
    assert .39799 <= np.linalg.norm(points,axis=1).min()
    assert np.linalg.norm(points,axis=1).max() < .409 and np.all(points[:,2]<-.12)
    assert drops.matrix_world==shell.matrix_world
    # Water normals may tip past the horizon on a hanging cap. Verify winding
    # by closing each distinct water body against its actual wetted seat.
    cohorts = triangles//CAP_VERTICES
    assert np.all(cohorts==cohorts[:,0,None]) and len(points)==15*CAP_VERTICES
    coords = points[triangles]
    centres = points.reshape(15,CAP_VERTICES,3)[:,:24].mean(axis=1)
    apex = unit(centres)*glass.OUTER
    a,b,c = (coords-apex[cohorts[:,0],None,:]).transpose(1,0,2)
    ml = np.bincount(cohorts[:,0],weights=dot(a,np.cross(b,c)))*1e6/6
    assert np.all(ml>0)
    wn = np.array([v.normal[:] for v in water.vertices])
    assert np.isfinite(wn).all() and abs(np.linalg.norm(wn,axis=1)-1).max()<1e-4
    cosine = dot(wn[triangles],unit(np.cross(b-a,c-a))[:,None,:])
    assert cosine.min()>.75
    # Every triangle clear of the common perimeter stays above the uncut
    # 398 mm sphere. The minimum radius within a cap is at a contact edge.
    free = np.all(triangles%CAP_VERTICES>=24,axis=1)
    min_free = tree(points,triangles[free]).find_nearest(Vector())[3]
    assert min_free>.398
    result.update(waterVolumeMl=ml.tolist(),waterCosToShading=float(cosine.min()),
                  freeWaterMm=1000*min_free)
    result.update(contactEdges=len(join),waterSha256=sha256(points.tobytes()).hexdigest(),
                  outerWaterMm=1000*float(np.linalg.norm(points,axis=1).max()))
    beads = tree(points,triangles)
    bounds = {}
    mounts = []
    signal = {}
    for obj in scene.objects:
        if obj.type != 'MESH':
            continue
        if obj.name.startswith('Signal · '):
            xyz,faces = localmesh(obj,shell)
            inner = result['closestCavityMm']-np.linalg.norm(xyz,axis=1).max()*1000
            signal[obj.name] = tree(xyz,faces)
            assert inner>0 and not tracer.tree.overlap(signal[obj.name])
            bounds[obj.name] = float(inner)
        if obj.name.startswith('T0 · '):
            xyz,faces = localmesh(obj,shell)
            metal = tree(xyz,faces)
            mounts.append(metal)
            distance = metal.find_nearest(Vector())[3]
            # Bounding sphere is conservative outside. For water use a ball
            # around each triangle, where no single radius proves clearance.
            dry = 1000*distance-result['maxExteriorVertexMm']-.0001
            assert dry>0 and not tracer.tree.overlap(metal) and not beads.overlap(metal)
            verts = points[triangles]
            centres = verts.mean(axis=1)
            radius = np.linalg.norm(verts-centres[:,None,:],axis=-1).max(axis=1)
            dd = np.array([metal.find_nearest(Vector(v))[3] for v in centres])
            wet = float((dd-radius).min()*1000)
            assert wet>0
            bounds[obj.name] = dict(dryMm=dry,wetMm=wet)
    result['key'] = visibility(mounts,tracer,scene)
    result['clearanceLowerMm'] = bounds
    assert len(signal)==5 and len(mounts)==5
    if not regions:
        regions.update(visible_regions(mounts,beads,triangles))
    result['outline'] = check_outline(tracer,mounts,signal,regions)
    result['direct'] = split(tracer)
    result['orbit'] = margin(tracer)
    return result


def check(args):
    exp = hatch(args.hatch)
    frame = import_module('hatch3.frame')
    palette = import_module('hatch3.paint').palette
    signal = import_module('hatch3.signal.module')
    report,regions = {},{}
    for kind in args.names:
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = bpy.context.scene
        device = cycles_device.configure(s)
        s['tideMood'],s['tideStar'] = 'day',True
        info = treatment(s,kind)
        assert info['emitters']==0 and not any(o.type=='LIGHT' for o in s.objects)
        assert len(s.objects)==2
        assert not any(n.type=='EMISSION' for m in bpy.data.materials if m.name.startswith('Glass · ')
                       for n in m.node_tree.nodes)
        assert not signal.build(s)['active']
        frame.build(s,palette(),'control')
        bpy.context.view_layer.update()
        report[kind] = fit(s,kind,regions)
        report[kind]['shell'] = info
        print(kind,json.dumps(report[kind],indent=2,ensure_ascii=True),flush=True)
    assert len({v['waterSha256'] for v in report.values()})==1
    files = [Path(exp.__file__), Path(frame.__file__), Path(signal.__file__), Path(glass.__file__)]
    receipt = dict(renderer='Geometry only',device=device,version=bpy.app.version_string,
                   frozen={p.relative_to(exp.ROOT).as_posix():digest(p) for p in files[:3]},
                   shape=digest(files[3]),cases=report,regions=regions)
    args.output.write_text(json.dumps(receipt,indent=2,allow_nan=False)+'\n',encoding='utf-8')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('output',type=Path)
    parser.add_argument('names',nargs='+')
    parser.add_argument('--hatch',type=Path,default=FROZEN)
    check(parser.parse_args())
