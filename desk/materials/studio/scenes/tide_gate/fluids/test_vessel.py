"""Private T6 optical assembly checks. Launch alone via -m cycles_device."""
from importlib import import_module
from array import array
from hashlib import sha256
from math import hypot,isclose,radians,cos,sin,asin,degrees
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import sys
import bmesh
import bpy
from . import module as m
from .test_opt_in import run


def inspect_geometry():
    counts={}
    deps=bpy.context.evaluated_depsgraph_get()
    for label,x,v,R,bore,lo,hi,level,lift,n,loss in m.COLUMNS:
        def data(suffix):
            return bpy.data.objects[m.PREFIX+label+suffix].data
        liquid=data('')
        outer=data(' rolled sight')
        wet=[p.co for p in liquid.vertices[80:160]]
        assert wet==[p.co for p in outer.vertices[-80:]]
        assert all(abs(p.z*1000-(level+lift))<.001 for p in wet)
        assert all(isclose(a.value,n/m.GLASS if k<80 else n,abs_tol=1e-6)
                   for k,a in enumerate(liquid.attributes['relativeIOR'].data))
        assert all(p.use_smooth for p in liquid.polygons)
        assert isclose(max(hypot(p.co.x*1000-x,p.co.y*1000-v)
                     for p in outer.vertices),R+1.32,abs_tol=.001)
        # Inspect actual face-corner normals on the longest strip. The
        # reference roll was smoothed across ~200 mm of straight glass.
        tilts=[]
        normals=outer.corner_normals
        for face in outer.polygons:
            heights=[1000*outer.vertices[j].co.z for j in face.vertices]
            if max(heights)-min(heights)>.8*(hi-lo):
                tilts.extend(degrees(asin(normals[j].vector.z)) for j in face.loop_indices)
        assert len(tilts)==80*4
        if len(outer.vertices)==17*80:
            assert max(abs(a) for a in tilts)<.001
        else:
            assert 2.17<min(tilts)<2.21 and 3.40<max(tilts)<3.45
        crown=data(' crown')
        bm=bmesh.new()
        bm.from_mesh(crown)
        assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
        assert all(p.calc_area()>0 for p in bm.faces)
        volume=bm.calc_volume(signed=True)*1.e6
        assert 0<volume<35
        bm.free()
        offsets=[hypot(p.co.x*1000-x,p.co.y*1000-v)-R for p in crown.vertices]
        heights=[p.co.z*1000 for p in crown.vertices]
        assert min(offsets)>.90 and max(offsets)<3.15
        assert lo+6<min(heights) and max(heights)<hi-.7
        # All these meshes share the tangent frame. Test the actual evaluated
        # triangles including bevels. The catches intentionally grip the filter.
        assert abs(min(heights)-lo-6.45)<.01
        def surface(suffix):
            obj=bpy.data.objects[m.PREFIX+label+suffix]
            assert all(abs(q-w)<.00001 for a,b in zip(m.FRAME,obj.matrix_world) for q,w in zip(a,b))
            return BVHTree.FromObject(obj,deps)
        surfaces={s:surface(s) for s in (' crown',' catches',' rolled sight',' arc',' stay')}
        for a in (' crown',' catches'):
            for b in (' rolled sight',' arc',' stay'):
                assert not surfaces[a].overlap(surfaces[b]), (label,a,b)
        assert surfaces[' crown'].overlap(surfaces[' catches'])
        counts[label]=dict(volume_ml=round(volume,4),radialOffset_mm=[round(min(offsets),4),round(max(offsets),4)],
                          faces=len(crown.polygons),wetVertices=len(wet),
                          tilt_deg=[round(min(tilts),5),round(max(tilts),5)])
        depth=crown.attributes.get('pressedThickness_mm')
        if depth:
            assert depth.domain=='POINT' and len(crown.materials)==2
            for k in range(0,len(crown.vertices),2):
                d=1000*(crown.vertices[k].co-crown.vertices[k+1].co).length
                assert isclose(depth.data[k].value,d,abs_tol=1.e-6)
                assert depth.data[k].value==depth.data[k+1].value
            if len(crown.vertices)==59*49*2:
                from .press_error import stations,profile
                angles,heights=stations()
                assert len(crown.polygons)==5780
                assert sum(p.material_index==0 for p in crown.polygons)==58*48
                for i,a in enumerate(angles):
                    bottom=lo+9.+2.55*cos(radians(180*a/50))
                    for j,t in enumerate(heights):
                        z=bottom if j==0 else hi-1 if j==48 else lo+t*(hi-lo)
                        d=profile(a,(z-lo)/(hi-lo),-9 if label=='Oil' else 0)
                        k=(i*49+j)*2
                        assert abs(depth.data[k].value-d)<.0001
                        for idx,rad in ((k,R+2.85-d),(k+1,R+2.85)):
                            pos=crown.vertices[idx].co*1000
                            target=Vector((x+rad*sin(radians(a)),v+rad*cos(radians(a)),z))
                            assert (pos-target).length<.0004
            elif crown.name==m.PREFIX+'Bored crown':
                assert label=='Oil' and len(crown.vertices)==5138 and len(crown.polygons)==5140
                assert len(crown.vertices)-len(crown.edges)+len(crown.polygons)==-2
                assert sum(p.material_index==0 for p in crown.polygons)==2400
                from . import louvre
                for side in (-1,1):
                    a=radians(side*18.)
                    rim=[]
                    for vertex in crown.vertices:
                        u,vy,z=1000*vertex.co
                        distance=hypot((u-x)*cos(a)-(vy-v)*sin(a),(z-1349)/louvre.ASPECT)
                        assert distance>louvre.BORE-.001
                        if abs(distance-louvre.BORE)<.001:
                            rim.append(distance)
                    assert len(rim)==128,len(rim)
                duty={}
                for kind in ('Oil ferrule insert','Oil slats'):
                    objects=[o for o in bpy.context.scene.objects if o.name.startswith(m.PREFIX+kind)]
                    assert len(objects)==2
                    for obj in objects:
                        bm=bmesh.new()
                        mesh=obj.data
                        bm.from_mesh(mesh)
                        assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
                        assert all(p.calc_area()>0 for p in bm.faces)
                        assert bm.calc_volume(signed=True)>0
                        bm.free()
                        tree=BVHTree.FromObject(obj,deps)
                        for k in (' arc',' rolled sight',' catches',' stay'):
                            assert not tree.overlap(surfaces[k])
                        duty[obj.name]=tree
                        assert bool(tree.overlap(surfaces[' crown']))==(kind=='Oil ferrule insert')
                        if kind=='Oil slats':
                            assert len(mesh.polygons)==21*50
                            assert all(abs(n.value-louvre.GAUGE/hypot(1.,louvre.SLOPE))<1.e-6
                                       for n in mesh.attributes['pressedThickness_mm'].data)
                for key,tree in duty.items():
                    hits=[n for n,other in duty.items() if n!=key and other.overlap(tree)]
                    assert len(hits)==1,(key,hits)
                counts[label]['bored']=True
            else:
                assert sum(p.material_index==0 for p in crown.polygons)==80*96
            assert all(p.material_index==int(any(i%2 for i in p.vertices)) for p in crown.polygons)
            mat=crown.materials[0]
            math_nodes={n.operation:n for n in mat.node_tree.nodes if n.type=='MATH'}
            s=math_nodes['MULTIPLY_ADD'].inputs[1].default_value
            assert s>0 and math_nodes['MULTIPLY_ADD'].inputs[2].default_value==1.
            assert math_nodes['DIVIDE'].inputs[0].default_value==1.
            mix=next(n for n in mat.node_tree.nodes if n.type=='MIX_SHADER')
            assert mix.inputs[0].links[0].from_node==math_nodes['DIVIDE']
            assert math_nodes['DIVIDE'].inputs[1].links[0].from_node==math_nodes['MULTIPLY_ADD']
            src=math_nodes['MULTIPLY_ADD'].inputs[0].links[0].from_node
            if 'MINIMUM' in math_nodes:
                assert src==math_nodes['MINIMUM']
                assert abs(src.inputs[1].default_value-.60)<1.e-6
                assert abs(math_nodes['MULTIPLY'].inputs[1].default_value+1.55)<1.e-6
                assert math_nodes['EXPONENT'].inputs[0].links[0].from_node==math_nodes['MULTIPLY']
                assert math_nodes['MULTIPLY'].inputs[0].links[0].from_node==math_nodes['SUBTRACT']
                assert math_nodes['SUBTRACT'].inputs[1].links[0].from_node==src
                assert math_nodes['SUBTRACT'].inputs[0].links[0].from_node==src.inputs[0].links[0].from_node
                for i in (1,2):
                    ray=mix.inputs[i].links[0].from_node
                    assert ray.inputs['Color'].links[0].from_node==math_nodes['EXPONENT']
                src=src.inputs[0].links[0].from_node
            assert src.attribute_name==depth.name
            counts[label]['S_mm_inv']=s
        seal=data(' gasket')
        if len(seal.materials)>1:
            facing=[p for p in seal.polygons if p.material_index==1]
            assert len(facing)==1 and facing[0].normal.z>.999
            assert abs(facing[0].center.z*1000-lo-.6)<.001
            counts[label]['heel']=facing[0].index
    divisions=[obj for obj in bpy.context.scene.objects if obj.name.startswith(m.PREFIX+'Division')]
    assert len(divisions)==21
    broad=len(divisions[0].data.vertices)==20
    if broad:
        def coords(obj):
            return [tuple(1000*v.co) for v in obj.data.vertices]
        def height(obj):
            return sum(p[2] for p in coords(obj))/20
        scale,p1,p2=(BVHTree.FromObject(bpy.data.objects[m.PREFIX+k],deps)
                     for k in ('Rule','Index','Index.001'))
        previous=None
        for j,obj in enumerate(sorted(divisions,key=height)):
            bm=bmesh.new()
            bm.from_mesh(obj.data)
            assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
            assert bm.calc_volume(signed=True)>0
            bm.free()
            assert abs(height(obj)-1278-10*j)<.001
            x,v,z=zip(*coords(obj))
            assert abs(max(x)-205.25)<.001 and abs(min(v)+292.91)<.001
            assert abs(min(x)-204.5+(12.7,7,9,7,9)[j%5])<.001
            width=max(z)-min(z)
            if width<4.4:
                from . import lozenge
                assert abs(width-(3.8 if j%5 else 4.2))<.001
                assert all(abs(q-u[k])<.001 and abs(h-z[k])<.001
                           for k,(q,h) in enumerate(lozenge.outline(j)))
                counts['tapered']=True
            else:
                assert abs(width-(4.8 if j%5 else 5.2))<.001
            tree=BVHTree.FromObject(obj,deps)
            assert tree.overlap(scale) and not tree.overlap(p1) and not tree.overlap(p2)
            assert previous is None or not tree.overlap(previous)
            previous=tree
        counts['heads']=len(divisions)
    mirrored=False
    if bpy.data.objects.get(m.PREFIX+'Oil wing'):
        mirrored=True
        allparts=list(bpy.context.scene.objects)
        def find(prefix):
            return [obj for obj in allparts if obj.name.startswith(m.PREFIX+prefix)]
        wings,clips,beads=map(find,('Oil wing','Wing clasp','Oil edge'))
        assert [len(x) for x in (wings,clips,beads)]==[2,4,2]
        trees={x.name:BVHTree.FromObject(x,deps) for x in wings+clips}
        for obj in wings+clips:
            bm=bmesh.new()
            bm.from_mesh(obj.data)
            assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
            assert bm.calc_volume(signed=True)>0
            bm.free()
            hits=[]
            for other in allparts:
                if obj!=other and trees[obj.name].overlap(BVHTree.FromObject(other,deps)):
                    hits.append(other)
            if obj in wings:
                assert len(hits)==2 and all(t in clips for t in hits),(obj.name,[q.name for q in hits])
            else:
                assert len(hits)==2 and any(t in wings for t in hits) and any(t in beads for t in hits),(
                    obj.name,[q.name for q in hits])
    if bpy.data.objects.get(m.PREFIX+'Return mirror'):
        assert not mirrored
        mirrored=True
        film=bpy.data.objects.get(m.PREFIX+'Collector film')
        pair=[film or bpy.data.objects[m.PREFIX+'Collector'],bpy.data.objects[m.PREFIX+'Return mirror']]
        kinds=('Light spring','Return pivot') if film else ('Fold bracket',)
        supports=[obj for obj in bpy.context.scene.objects
                  if any(obj.name.startswith(m.PREFIX+k) for k in kinds)]
        assert len(supports)==(3 if film else 2)
        trees={x.name:BVHTree.FromObject(x,deps) for x in pair+supports}
        for obj in pair+supports:
            bm=bmesh.new()
            bm.from_mesh(obj.data)
            if obj==film:
                # This reciprocal sheet is intentionally a single layer.
                assert sum(e.is_boundary for e in bm.edges)==2*(16+32)
                assert all(e.is_boundary or (e.is_contiguous and e.is_manifold) for e in bm.edges)
            else:
                assert all(e.is_contiguous and e.is_manifold for e in bm.edges)
                assert bm.calc_volume(signed=True)>0
            bm.free()
            if obj in pair:
                for other in supports:
                    contact=bool(trees[obj.name].overlap(trees[other.name]))
                    expected=(not film) or ((obj==film)==('spring' in other.name))
                    assert contact==expected,(obj.name,other.name,contact)
        assert not trees[pair[0].name].overlap(trees[pair[1].name])
        for suffix in ('Oil rolled sight','Oil arc','Oil crown','Oil catches','Rule','Index','Index.001','Rule carrier'):
            val=BVHTree.FromObject(bpy.data.objects[m.PREFIX+suffix],deps)
            for obj in pair+supports:
                touches=bool(trees[obj.name].overlap(val))
                assert touches==(obj in supports and suffix=='Rule carrier'), (suffix,obj.name,touches)
    if mirrored:
        obscured={}
        samples=0
        for angle in range(-30,31,5):
            a=radians(angle)
            eye=(Vector((178+3020*sin(a),-275-3020*cos(a),1640)) if angle
                 else Vector((0,-hypot(980,3150),1640)))*.001
            cuts=[]
            for j in range(21):
                w=(12.7,7,9,7,9)[j%5]
                dz=1.325 if j%5==0 else 1.075
                tests=[(202.35,d) for d in (-4,0,4)]
                if broad:
                    h=2.4 if j%5 else 2.6
                    for x,extent in ((205.2,h-.46),(202.35,h),(204.5-w,dz)):
                        tests.extend((x,d) for d in (-extent,0.,extent))
                else:
                    tests.extend((204.5-w*t,d) for t in (0.,.5,1.) for d in (-dz,0.,dz))
                for x,d in tests:
                    target=Vector((x,-292.91,1278+10*j+d))*.001
                    ray=target-eye
                    samples+=1
                    if any(tree.ray_cast(eye,ray.normalized(),ray.length)[0] is not None
                           for tree in trees.values()):
                        cuts.append((j,x,d))
            if cuts:obscured[angle]=cuts
        assert not obscured,obscured
        counts['return']=dict(pieces=len(trees),tested=samples,obscuredSamples=obscured)
    return counts


def stamped_scene(expected):
    """The thin-plate pair may differ at just one shader input."""
    digest=sha256()
    def tag(v):
        digest.update((repr(v)+'\n').encode())
    deps=bpy.context.evaluated_depsgraph_get()
    for obj in sorted(bpy.context.scene.objects,key=lambda o:o.name):
        ev=obj.evaluated_get(deps)
        tag((obj.name,tuple(tuple(r) for r in ev.matrix_world)))
        for data,prop,n,dtype in ((ev.data.vertices,'co',3,'f'),(ev.data.loops,'vertex_index',1,'i'),
                                  (ev.data.polygons,'loop_total',1,'i'),(ev.data.polygons,'material_index',1,'i')):
            a=array(dtype,[0])*(n*len(data))
            data.foreach_get(prop,a)
            digest.update(a.tobytes())
    tested=0
    for mat in sorted(bpy.data.materials,key=lambda t:t.name):
        if not mat.name.startswith(m.PREFIX):
            continue
        tag(mat.name)
        for n in mat.node_tree.nodes:
            tag(n.type)
            for i,socket in enumerate(n.inputs):
                if not hasattr(socket,'default_value'):
                    continue
                v=socket.default_value
                if mat.name==m.PREFIX+'Partly silvered collector' and n.type=='MIX_SHADER' and i==0:
                    assert abs(v-expected)<1e-6
                    tested+=1
                else:
                    tag((i,tuple(v) if hasattr(v,'__iter__') and not isinstance(v,str) else v))
        for link in mat.node_tree.links:
            tag((link.from_node.name,link.from_socket.identifier,link.to_node.name,link.to_socket.identifier))
    assert tested==1
    return digest.hexdigest()


def unturned(skip_press=False):
    """Compare every object and eliminate only the two inserted radial rings."""
    digest=sha256()
    deps=bpy.context.evaluated_depsgraph_get()
    for obj in sorted(bpy.context.scene.objects,key=lambda o:o.name):
        if skip_press and obj.name.endswith(' crown'):
            continue
        ev=obj.evaluated_get(deps)
        digest.update(repr((obj.name,tuple(tuple(r) for r in ev.matrix_world))).encode())
        v=array('f',[0])*(3*len(ev.data.vertices))
        ev.data.vertices.foreach_get('co',v)
        if obj.name.endswith(' rolled sight'):
            if len(v)==17*80*3:
                del v[9*80*3:11*80*3]
            assert len(v)==15*80*3
            # Connectivity is a regular 80-sided spin, with exactly two
            # additional strips at the barrel. Earlier checks inspect normals.
            n=80
            for i,f in enumerate(ev.data.polygons):
                j=i+1 if (i+1)%n else i+1-n
                assert tuple(f.vertices)==(i,j,j+n,i+n)
        else:
            for data,prop in ((ev.data.loops,'vertex_index'),(ev.data.polygons,'loop_total')):
                a=array('i',[0])*len(data)
                data.foreach_get(prop,a)
                digest.update(a.tobytes())
        digest.update(v.tobytes())
    return digest.hexdigest()


def main(candidates):
    pinned=None
    comparable={}
    shape=None
    assembly=None
    for name in candidates:
        builder=import_module('.'+name,__package__)
        signature=None
        for mood,state,active in [('night','field',True),('dawn','field',True),('day','field',True),
                                  ('night','field',False),('dawn','control',True)]:
            device=run(builder,mood,state,active,pinned['backend'] if pinned else None)
            assert pinned is None or device==pinned
            pinned=device
            stats=inspect_geometry()
            if name in ('polished','barrel','frit','glaze','core'):
                actual=unturned()
                assert shape is None or actual==shape
                shape=actual
            if name in ('basin','cove','stamp','vessel'):
                actual=unturned(skip_press=True)
                key='wings' if bpy.data.objects.get(m.PREFIX+'Oil wing') else 'plain'
                if 'heads' in stats:
                    key+=' wide'
                if assembly is None:
                    assembly={}
                assert assembly.setdefault(key,actual)==actual
            if name in ('splitter','polished'):
                actual=stamped_scene(.45 if name=='splitter' else .90)
                k=(mood,state,active)
                assert comparable.setdefault(k,actual)==actual,k
            assert signature is None or signature==stats
            signature=stats
        print(name,signature)
    if {'splitter','polished'}<=set(candidates):
        print("Thin plates match in evaluated geometry, shader links and other inputs.",comparable)
    if shape:
        print("External coordinates and evaluated hardware after removing support rings",shape)
    if assembly:
        print("Matched evaluated assembly outside the pressed inserts",assembly)
    print("Crown winding, seating, switches, contact vertices and envelope verified.",pinned)


if __name__=='__main__':
    main(sys.argv[1:] or ['pressed'])
