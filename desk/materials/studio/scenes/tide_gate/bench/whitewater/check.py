"""Blender geometry, interception and reflection checks. Prints numbers only."""
import argparse
from array import array
from hashlib import sha256
import importlib.util
import json
from math import cos,sin,radians,sqrt
from pathlib import Path
import sys
import time

import bpy
import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree


HERE = Path(__file__).resolve().parents[2]
EYE = Vector((0,-3.4,1.64))
FORWARD = (Vector((0,15,1.8608))-EYE).normalized()
RIGHT = Vector((1,0,0))
UP = RIGHT.cross(FORWARD)
FOCAL = 1024*32/36
WINDOWS = dict(lip=(412,214,482,224),fold=(430,251,481,284),
               leftGap=(411,316,441,349),foot=(431,325,494,349),foam=(430,353,495,364))


def direction(az,elevation):
    a,e = radians(az),radians(elevation)
    return Vector((sin(a)*cos(e),cos(a)*cos(e),sin(e)))


def bank(objects):
    output = []
    for obj in objects:
        m = obj.data
        tree = BVHTree.FromPolygons([obj.matrix_world@v.co for v in m.vertices],
                                    [p.vertices[:] for p in m.polygons])
        cover = m.attributes.get('bubble_cover')
        coverage = None
        if cover:
            values = [a.value for a in cover.data]
            coverage = [sum(values[k] for k in f.vertices)/len(f.vertices) for f in m.polygons]
        output.append((obj.name,tree,coverage))
    return output


def hit(bank,o,d,limit=60.):
    answer = None
    for name,tree,mask in bank:
        p,n,i,dist = tree.ray_cast(o,d,limit)
        if p is not None and dist<limit:
            answer = (name,p,n,1. if mask is None else mask[i],dist)
            limit = dist
    return answer


def probes(old,added,solid,keys):
    """First-hit beams from the locked gate. No images or material samples."""
    observations = {}
    for region,(x0,y0,x1,y1) in WINDOWS.items():
        total,visible,oldsky,newsky,oldlip,roll = 0,0,0,0,0,0
        paired,prior,now,maxlayers = 0,0,0,0
        reflectance,intercept,combined = 0.,0.,0.
        support = {k:0 for k in keys}
        for j in range(y0,y1):
            for i in range(x0,x1):
                d = (FORWARD+RIGHT*((i+.5-512)/FOCAL)+UP*((287.5-j)/FOCAL)).normalized()
                total += 1
                before = hit(old,EYE,d)
                dist = before[-1] if before else 40.
                saw_sky = None
                if region=='lip' and before and 'Free sheet' in before[0]:
                    oldlip += 1
                    ray = d.reflect(before[2])
                    saw_sky = ray.z>.025 and hit(solid,before[1]+ray*.002,ray,40.) is None
                    oldsky += int(saw_sky)
                current = hit(added,EYE,d,dist)
                if not current:
                    continue
                visible += 1
                label,p,n,w,_ = current
                intercept += w
                for mood,axis in keys.items():
                    if hit(solid,p+axis*.002,axis,40.) is None:
                        support[mood] += 1
                if 'Overfall' in label:
                    roll += 1
                    ray = d.reflect(n)
                    sees_sky = ray.z>.025 and hit(solid,p+ray*.002,ray,40.) is None
                    newsky += int(sees_sky)
                    if saw_sky is not None:
                        paired += 1
                        prior += int(saw_sky)
                        now += int(sees_sky)
                    ci = abs(d.dot(n))
                    eta = 1.333
                    ct = sqrt(max(0.,1-(1-ci*ci)/eta**2))
                    rs = (ci-eta*ct)/(ci+eta*ct)
                    rp = (eta*ci-ct)/(eta*ci+ct)
                    reflectance += (rs*rs+rp*rp)*.5
                # Fixed, finite pool of possible encounters before the
                # untouched reference geometry. Ignore scattering back in.
                through = 1.
                for layer in range(21):
                    if not current:
                        break
                    maxlayers = max(maxlayers,layer+1)
                    name,p,_,partial,_ = current
                    if 'Overfall' in name:
                        through *= 1.-partial
                        break
                    through *= 1.-partial
                    remain = dist-(p-EYE).length-.00024
                    if remain<=0 or through<.001:
                        break
                    current = hit(added,p+d*.00024,d,remain)
                combined += 1.-through
        result = dict(beamCount=total, maxLayers=maxlayers, support=round(visible/total,4),
                      firstWeight=round(intercept/total,4), columnWeight=round(combined/total,4))
        if visible:
            result['unblockedKey'] = {k:round(v/visible,4) for k,v in support.items()}
        if roll:
            result['crestFresnel'] = round(reflectance/roll,4)
            result['crestOpenSky'] = round(newsky/roll,4)
        if oldlip:
            result['previousOpenSky'] = round(oldsky/oldlip,4)
        if paired:
            result['paired']=dict(n=paired,priorOpenSky=prior,newOpenSky=now)
        observations[region] = result
    assert observations['fold']['support']==0, 'Centre of the spring should remain unchanged'
    return observations


def fingerprint(obj):
    m = obj.data
    d = sha256()
    for data,prop,typecode,size in ((m.vertices,'co','f',3),(m.loops,'vertex_index','i',1),
                                    (m.polygons,'material_index','i',1)):
        buf = array(typecode,[0])*(size*len(data))
        data.foreach_get(prop,buf)
        d.update(buf)
    shaders = tuple((mat.as_pointer(),len(mat.node_tree.nodes),len(mat.node_tree.links))
                    for mat in m.materials)
    return d.hexdigest(),obj.hide_viewport,obj.hide_render,shaders


def check_mesh(obj):
    m = obj.data
    assert not m.validate(),obj.name
    bm = bmesh.new()
    try:
        bm.from_mesh(m)
        assert all(e.is_contiguous for e in bm.edges),obj.name
        assert all(v.is_manifold for v in bm.verts),obj.name
        assert min(f.calc_area() for f in bm.faces)>1e-10
        assert bm.calc_volume(signed=True)>0
    finally:
        bm.free()
    for mat in m.materials:
        for node in mat.node_tree.nodes:
            assert node.type not in ('EMISSION','TEX_IMAGE','LIGHT_PATH','TEX_ENVIRONMENT','CAMERA')
            if node.type=='BSDF_PRINCIPLED':
                assert node.inputs['Emission Strength'].default_value==0
    bounds = [[round(fn(v.co[i] for v in m.vertices),5) for i in range(3)] for fn in (min,max)]
    assert bounds[0][2]>-.06, 'Keep clear of the plume'
    return bounds


def local_rocks(scene):
    from scenes.tide_gate import city,spillway,paint
    b = city._Batch(scene.collection,{},'Headlands')
    city._coast(b)
    b.finish()
    # Only the geometry matters for the sightline test. Avoid building
    # every other terrace in the harbour to get plant colour assignments.
    mats = paint.palette()
    keys = ('rind','myrtle','laurel','juniper','sea thrift','heath','blossom')
    mats.update({k:mats['stone'] for k in keys})
    spillway.terraces(scene,mats)


def crossing_count(obj):
    mesh = obj.data
    _,tree,_ = bank([obj])[0]
    sets = [set(p.vertices) for p in mesh.polygons]
    return sum(1 for a,b in tree.overlap(tree) if a<b and sets[a].isdisjoint(sets[b]))


def contact_counts(added, wet):
    """Four topologically separate tufts, each 10 bands of 10 plus caps."""
    froth = next(tree for name,tree,mask in added if name.endswith('Froth'))
    result = {}
    for (name,tree,_) in wet:
        if not name.endswith(('Free sheet','Rebound','Waterline foam')):
            continue
        touched = [set() for _ in range(4)]
        for i,j in froth.overlap(tree):
            if i<408:
                touched[i//102].add(i)
        result[name] = [len(faces) for faces in touched]
    return result


def main(snapshot,part,seconds):
    if snapshot:
        sys.path.insert(0,str(snapshot))
    import cycles_device
    from scenes.tide_gate import cascade,spring,vault
    from scenes.tide_gate.water import turned
    if snapshot:
        assert Path(spring.__file__).resolve().is_relative_to(snapshot.resolve())
    spec = importlib.util.spec_from_file_location('scenes.tide_gate.whitewater',HERE/'whitewater.py')
    whitewater = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(whitewater)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    adapter = cycles_device.configure(s)
    s['tideMood'],s['tideWaterTime'] = 'dawn',seconds
    water = turned.build(s)
    cascade.build(s,'field',spillway=True,water=water)
    original = spring.replace(s,water)
    local_rocks(s)
    bpy.context.view_layer.update()
    saved = {o.name:fingerprint(o) for o in s.objects}
    def signature():
        return (s.world,s.camera,s.render.engine,s.cycles.samples,s.view_settings.exposure,
                s.render.resolution_x,s.render.resolution_y,tuple(s.items()))
    before = signature()
    disabled = whitewater.build(s,water,crest=False,impact=False)
    assert not disabled['objects'] and len(s.objects)==len(saved)
    start = time.monotonic()
    report = whitewater.build(s,water,crest=part!='impact',impact=part!='crest')
    report['elapsed_s'] = round(time.monotonic()-start,4)
    bpy.context.view_layer.update()
    assert before==signature()
    assert all(fingerprint(s.objects[name])==ver for name,ver in saved.items())
    added = [s.objects[name] for name in report['objects']]
    assert len(added)==len(s.objects)-len(saved)
    assert all(o.type=='MESH' for o in added)
    report['bounds_m'] = {obj.name:check_mesh(obj) for obj in added}
    report['digests'] = {obj.name:fingerprint(obj)[0] for obj in added}
    if report['crest']:
        assert crossing_count(added[0])==0
    rocks = bank([s.objects[name] for name in saved
                  if not s.objects[name].hide_render and not name.startswith('Water · ')
                  and name not in original['airObjects']+original['keptObjects']])
    wet = bank([s.objects[name] for name in original['airObjects']+original['keptObjects']])
    keys = {mood:direction(*values[:2]) for mood,values in vault.KEY.items()}
    trial = bank(added)
    if report['impact']:
        report['contacts'] = contact_counts(trial,wet)
        for key in ('Free sheet','Waterline foam'):
            assert all(report['contacts'][spring._TITLE+key]), key
    report['probes'] = probes(rocks+wet,trial,rocks,keys)
    report['seconds'] = seconds
    report['host'] = spring.__file__
    report['adapter'] = adapter
    print(json.dumps(report,indent=2,allow_nan=False))


if __name__=='__main__':
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument('--snapshot',type=Path)
    args.add_argument('--part',choices=('both','crest','impact'),default='both')
    args.add_argument('--seconds',type=float,default=0.)
    req = args.parse_args()
    main(req.snapshot,req.part,req.seconds)

