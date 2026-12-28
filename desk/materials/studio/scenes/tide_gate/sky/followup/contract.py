"""Blender contract and independent geometric checks for the opt-in bank."""
import json
from itertools import product
from math import cos, radians, sin
import bpy
import cycles_device
import numpy as np
from .. import cumulus, spire, module as base
from . import cone


def signed_radius_tests(bank):
    # Integrate the clamped radial profile numerically to check the closed form.
    q = .047
    s = np.linspace(-1,1,100001)
    for r in (0.,.1,.69,.78,.8,.93,.95,.999,1.):
        ref = base.PEAK*np.clip(5*(1-np.hypot(s,r)),0,1)/q
        numeric = (2*ref.sum()-ref[0]-ref[-1])/(len(s)-1)
        assert abs(numeric-cone.upper(r,q,base.PEAK))<1e-7
    # Regular and extended discs, both directions, every location in the
    # protected convex hull. Re-derive the dot product test from each normal.
    for az,r in product((22.5,25.),(.325,.35)):
        hull,axis = cone.protected(az),cone.frame(az)[0]
        rows = cone.plane(bank,hull,az,radians(r))
        assert len(rows)==len(bank)
        for row in rows:
            n = np.asarray(row["normal"])
            assert abs(np.linalg.norm(n)-1)<1e-12
            key = n@axis
            assert key*cos(radians(r))-np.sqrt(1-key**2)*sin(radians(r)) >= -1e-13
            b = bank[row["id"]]
            signed = ((hull-b[:3])@n).min()
            support = np.linalg.norm(n*b[3:])
            assert signed>support and abs(row["lowerR"]-signed/support)<1e-10
        print("PASS",az,r,"minimum normal separation / m",min(v["marginMetres"] for v in rows))
    data = np.array(bank)
    lo,hi = data[:,:3]-data[:,3:],data[:,:3]+data[:,3:]
    assert (lo>=(-285,320,10)).all() and (hi<=(285,520,104)).all()
    assert (hi>lo).all() and len(set(bank))==len(data)
    # Maximum simultaneously traversed box interiors. Cloud density can
    # occupy only a subset of these axis-aligned cells.
    axes = [np.unique(a) for a in np.vstack((lo,hi)).T]
    xyz = np.stack(np.meshgrid(*[(a[:-1]+a[1:])/2 for a in axes]),axis=-1).reshape(-1,3)
    count = sum(((xyz>p)&(xyz<q)).all(axis=1).astype(int) for p,q in zip(lo,hi))
    print("Bounds",lo.min(axis=0),hi.max(axis=0),"max box overlap",int(count.max()))


def tree_signature(tree):
    def plain(v):
        return list(v) if hasattr(v,"__len__") and not isinstance(v,str) else v
    rows = []
    for n in tree.nodes:
        values = {k: getattr(n,k) for k in ("operation","use_clamp","phase","noise_dimensions",
                                          "noise_type","normalize","voronoi_dimensions",
                                          "feature","distance") if hasattr(n,k)}
        rows.append((n.bl_idname,n.name,values,[plain(a.default_value)
                     for a in n.inputs if a.enabled and not a.is_linked and hasattr(a,"default_value")]))
    links = sorted((l.from_node.name,l.from_socket.identifier,l.to_node.name,l.to_socket.identifier)
                   for l in tree.links)
    return rows,links


def contract():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    cycles_device.configure(s)
    s.world = bpy.data.worlds.new("Host world")
    if s.world.node_tree is None:
        s.world.use_nodes = True
    s.camera = bpy.data.objects.new("Camera",bpy.data.cameras.new("Host view"))
    s.collection.objects.link(s.camera)
    sun = bpy.data.objects.new("Sun",bpy.data.lights.new("Host sun","SUN"))
    s.collection.objects.link(sun)
    def host():
        return (s.world,tree_signature(s.world.node_tree),s.camera,s.camera.data.lens,
                tuple(s.camera.location),tuple(s.camera.rotation_euler),s.render.engine,
                s.render.resolution_x,s.render.resolution_y,s.view_settings.exposure,
                s.cycles.volume_bounces,s.cycles.samples,s.cycles.device,sun,sun.data.energy,
                tuple(sun.rotation_euler),tuple(sun.data.color),len(bpy.data.lights),s.get("tideMood"))
    prior = base._medium()
    original = tree_signature(prior.node_tree)
    bpy.data.materials.remove(prior)
    for treatment in ("layout","crown","towers","spire"):
        module = cumulus if treatment in ("layout","crown") else spire
        first = None
        for mood in ("dawn","day","night"):
            s["tideMood"] = mood
            held = host()
            clear = module.build(s,"control",treatment=treatment)
            assert clear["volumes"] == clear["emitters"] == 0
            assert held==host() and len(s.objects)==2 and not s.collection.children
            meta = module.build(s,treatment=treatment)
            assert meta == json.loads(json.dumps(meta))
            assert meta["emitters"]==0 and meta["mood"]==mood and meta["treatment"]==treatment
            assert held==host()
            group, = s.collection.children
            assert len(s.objects)-2==len(group.objects)==meta["volumes"]==len(module.BANK)
            mesh = group.objects[0].data
            material, = mesh.materials
            assert all(f.center.dot(f.normal)>0 for f in mesh.polygons)
            for obj,b in zip(group.objects,module.BANK):
                assert obj.name.startswith("sky") and obj.data==mesh
                assert tuple(obj.location)+tuple(obj.scale)==b and all(v==0 for v in obj.rotation_euler)
                assert obj.visible_camera and obj.visible_shadow and obj.visible_glossy
            tree = material.node_tree
            output, = [n for n in tree.nodes if n.type=="OUTPUT_MATERIAL"]
            assert not output.inputs["Surface"].is_linked
            scatter = output.inputs["Volume"].links[0].from_node
            assert scatter.type=="VOLUME_SCATTER" and scatter.phase=="HENYEY_GREENSTEIN"
            assert abs(scatter.inputs["Anisotropy"].default_value-base.PHASE)<1e-6
            assert tuple(scatter.inputs["Color"].default_value)==(1.,1.,1.,1.)
            sig = tree_signature(tree)
            assert first is None or sig==first
            first = sig
            if treatment=="layout":
                assert original==sig
            elif treatment=="spire":
                assert sum(n.type=="TEX_VORONOI" for n in tree.nodes)==1
                assert len(sig[0])==len(original[0])+3
                assert all(n.type not in ("LIGHT_PATH","EMISSION") for n in tree.nodes)
            else:
                assert sig[1]==original[1]
                changed = [(x,y) for x,y in zip(original[0],sig[0]) if x!=y]
                assert len(changed)==2 and all(x[:3]==y[:3] for x,y in changed)
                assert all(x[0]=="ShaderNodeMath" for x,y in changed)
                if treatment=="crown":
                    smooth = sig
                else:
                    assert sig==smooth
            for obj in list(group.objects):
                bpy.data.objects.remove(obj,do_unlink=True)
            bpy.data.collections.remove(group)
            bpy.data.meshes.remove(mesh)
            bpy.data.materials.remove(material)
    print("PASS · identical geometry and shader in each mood, one boundary mesh, no new emitters")


if __name__=="__main__":
    signed_radius_tests(cumulus.BANK)
    signed_radius_tests(spire.BANK)
    contract()
