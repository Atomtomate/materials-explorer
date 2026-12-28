"""Paired optical-depth and integrated-extinction measurements, without rendering."""
import hashlib
import json
from math import pi, radians
import bpy
import cycles_device
import numpy as np
from .. import fold, spire, tight
from ..followup import cone, optics


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = "CYCLES"
    return cycles_device.configure(s)


def density(variant):
    """Reuse the frozen CPU translator, then use the same eroder as the shader."""
    assert variant in ("ledge", "fold")
    out = optics.Density("spire")
    out.bounds = tight.ledge(spire.BANK)
    g = out.graph
    pos, = [n.outputs["Position"] for n in g.nodes if n.bl_idname == "GeometryNodeInputPosition"]
    dest, = [n.inputs["Value"] for n in g.nodes
             if n.bl_idname == "GeometryNodeStoreNamedAttribute" and n.inputs["Name"].default_value == "sigma"]
    if variant == "fold":
        signal = fold._erode(g, pos, dest.links[0].from_socket)
        g.links.new(signal, dest)
    out.fingerprint = fingerprint(dest)
    return out


def fingerprint(dest):
    """Hash active scalar dependencies independent of the two input readers."""
    cache = {}

    def visit(s):
        if not s.is_linked:
            v = s.default_value
            return v if isinstance(v, (int, float)) else tuple(v)
        sock = s.links[0].from_socket
        n = sock.node
        if n.bl_idname in ("ShaderNodeNewGeometry", "GeometryNodeInputPosition"):
            assert sock.name == "Position"
            return "world"
        if n.bl_idname in ("ShaderNodeTexCoord", "GeometryNodeInputNamedAttribute"):
            assert sock.name == "Object" or n.inputs["Name"].default_value == "unit_location"
            return "local"
        if sock in cache:
            return cache[sock]
        assert n.type in ("MATH", "VECT_MATH", "SEPXYZ", "TEX_NOISE", "TEX_VORONOI"), n.type
        attrs = {key:getattr(n, key) for key in ("operation", "use_clamp", "noise_type",
                 "noise_dimensions", "normalize", "feature", "distance", "voronoi_dimensions")
                 if hasattr(n, key)}
        body = [n.bl_idname, sock.name, attrs, [(i, visit(q)) for i, q in enumerate(n.inputs) if q.enabled]]
        cache[sock] = hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest()
        return cache[sock]

    return visit(dest)


def signature(group):
    mesh = group.objects[0].data
    points, faces = tight.mesh_data()
    assert [tuple(v.co) for v in mesh.vertices] == points
    assert [list(p.vertices) for p in mesh.polygons] == faces
    assert len(group.objects) == 42 and all(o.data == mesh for o in group.objects)
    assert tuple(tuple(o.location)+tuple(o.scale) for o in group.objects) == tight.ledge(spire.BANK)
    g = mesh.materials[0].node_tree
    output, = [n for n in g.nodes if n.type == "OUTPUT_MATERIAL"]
    assert not output.inputs["Surface"].is_linked
    scatter = output.inputs["Volume"].links[0].from_node
    assert scatter.type == "VOLUME_SCATTER" and scatter.phase == "HENYEY_GREENSTEIN"
    assert abs(scatter.inputs["Anisotropy"].default_value-.56) < 1e-6
    assert tuple(scatter.inputs["Color"].default_value) == (1., 1., 1., 1.)
    assert not scatter.inputs["Color"].is_linked and not scatter.inputs["Anisotropy"].is_linked
    return fingerprint(scatter.inputs["Density"])


def verify_builds(fields):
    result = {}
    scene = bpy.context.scene
    for mood in ("day", "dawn", "night"):
        scene["tideMood"] = mood
        before = set(scene.collection.children)
        assert fold.build(scene, "control")["volumes"] == 0
        assert set(scene.collection.children) == before
        for key in fields:
            orig = set(scene.collection.children)
            info = (tight.build(scene, treatment="ledge") if key == "ledge" else fold.build(scene))
            assert info["mood"] == mood and info["emitters"] == 0 and info["treatment"] == key
            group, = set(scene.collection.children)-orig
            digest = signature(group)
            assert digest == fields[key].fingerprint
            assert not scene.camera and not any(o.type == "LIGHT" for o in scene.objects)
            if mood == "day" and key == "ledge":
                changed = fold.refit(group, info)
                assert signature(group) == fields["fold"].fingerprint
                try:
                    fold.refit(group, changed)
                except ValueError:
                    pass
                else:
                    raise AssertionError("Double installation")
            result.setdefault(key, []).append(digest)
    return result


def support():
    out = {}
    for az in (22.5, 25.):
        planes = cone.plane(tight.ledge(spire.BANK), cone.protected(az), az, radians(.35))
        assert planes[0]["lowerR"] > 1
        out[str(az)] = dict(radius=.35, lowerR=planes[0]["lowerR"],
                            separationMetres=min(r["marginMetres"] for r in planes))
    return out


def extinction(fields, seed=44113, batches=12, n=8192):
    """Paired uniform points in each ellipsoid. Add overlap, preserve SI units."""
    bounds = np.asarray(tight.ledge(spire.BANK))
    vol = np.prod(bounds[:, 3:], axis=1)*4*pi/3
    rng = np.random.Generator(np.random.PCG64(seed))
    runs = []
    for batch in range(batches):
        u, v, w = rng.random((3, len(vol), n))
        z = 2*u-1
        r = np.sqrt(np.maximum(0., 1-z*z))
        local = np.stack([r*np.cos(2*pi*v), r*np.sin(2*pi*v), z], axis=2)*np.cbrt(w)[:, :, None]
        world = bounds[:, None, :3]+bounds[:, None, 3:]*local
        world, local = (x.reshape(-1, 3) for x in (world, local))

        def evaluate(field):
            return np.concatenate([field.evaluate(world[i:i+160000], local[i:i+160000])
                                   for i in range(0, len(local), 160000)]).reshape(-1, n)
        a, b = [evaluate(fields[bank]) for bank in ("ledge", "fold")]
        assert np.all(b <= a+1e-6) and np.array_equal(a[:20], b[:20])
        values = np.stack([vol*x.mean(axis=1, dtype=float) for x in (a, b)])
        runs.append(values)
        print("batch", batch+1, values.sum(axis=1), flush=True)
    raw = np.asarray(runs)
    groups = {"bank":(0, 42), "westernAndLow":(0, 20), "east":(20, 42),
              "leftShoulder":(20, 27), "crest":(27, 34), "outerTuft":(34, 42)}
    out = {}
    for name, (start, end) in groups.items():
        a, b = raw[:, :, start:end].sum(axis=2).T
        ratio = b/a
        out[name] = dict(lobes=[start, end], ledge=float(a.mean()), fold=float(b.mean()),
                         ratio=float(b.mean()/a.mean()), pairedSE=float(np.std(b-a, ddof=1)/np.sqrt(batches)),
                         ratioSE=float(np.std(ratio, ddof=1)/np.sqrt(batches)),
                         runs=np.stack([a, b], axis=1).tolist())
    return dict(seed=seed, generator="PCG64", batches=batches, perLobe=n, squareMetres=out,
                perLobeMean=raw.mean(axis=0).tolist())
