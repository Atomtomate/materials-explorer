r"""In-memory bench contact check. From Studio run .\run.ps1 -m library.trial.check_cuff"""
from hashlib import sha256

import bpy
import numpy as np

from library.components.host_qa import bvh, saved_scenes, verify_contact
from library.components.machining import link
from library.components.test_gauge import coordinates, snapshot, transformed
from library.scenes import worker
from library.trial import window

TOL = .005  # millimetres


def evaluated(parts):
    """Hash evaluated local geometry separately from world placement."""
    graph = bpy.context.evaluated_depsgraph_get()
    digest, points = sha256(), []
    for part in sorted(parts, key=lambda o: o.name):
        if part.type == "EMPTY":
            continue
        obj = part.evaluated_get(graph)
        assert not obj.hide_render
        mesh = obj.to_mesh()
        try:
            xyz = coordinates(mesh)
            assert np.isfinite(xyz).all()
            points.append(transformed(xyz, obj.matrix_world))
            digest.update(part.name.encode())
            digest.update(xyz.tobytes())
            for collection, field in ((mesh.loops, "vertex_index"), (mesh.polygons, "loop_start"),
                                      (mesh.polygons, "material_index")):
                indices = np.empty(len(collection), dtype=np.int32)
                collection.foreach_get(field, indices)
                digest.update(indices.tobytes())
            digest.update("|".join(s.material.name for s in obj.material_slots if s.material).encode())
        finally:
            obj.to_mesh_clear()
    vertices = np.concatenate(points)
    return {"meshDigest": digest.hexdigest(), "pieces": len(points), "vertices": len(vertices)}, vertices


def place(cuff, transform):
    """Mount the intact editor assembly, returning its measurements and world points."""
    host, gauge = worker.assemble(cuff["values"], cuff["instances"])
    assert gauge.parent == host
    seated = verify_contact(host, gauge, snapshot(gauge)[0], "leather")
    assert seated == 453
    slate, = (o for o in host.children if o.active_material and o.active_material.get("nocturne_slot") == "ground")
    slate.hide_render = slate.hide_viewport = True
    local = {o: o.matrix_local.copy() for o in [host, *host.children_recursive] if o != slate}

    # Turn the whole assembly face up. The flat strap backs at Z=-29 meet Y=-35.
    before, original_xyz = evaluated(local)
    bench_name, = window.build(cuff["values"])["supports"]
    placement = link("Cuff placement")
    placement.matrix_basis = worker.matrix(transform)
    host.parent = placement
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    bench = bvh(bpy.data.objects[bench_name].evaluated_get(graph))
    top = bench.ray_cast((0, 0, 0), (0, -1, 0))[0].y
    assert abs(top - window.TOP) <= TOL

    after, xyz = evaluated(local)
    assert before == after, "Cuff geometry or materials changed under placement"
    np.testing.assert_allclose(xyz, transformed(original_xyz, placement.matrix_world), atol=TOL, rtol=0)
    assert xyz[:, 1].min() >= top - TOL, (xyz[:, 1].min(), top)
    lo, hi = xyz.min(axis=0), xyz.max(axis=0)
    for x in (lo[0], hi[0]):
        for z in (lo[2], hi[2]):
            assert bench.find_nearest((x, top, z))[3] <= TOL, "Cuff overhangs the benchtop"
    straps = {}
    for original, matrix in local.items():
        np.testing.assert_allclose(original.matrix_local, matrix, atol=1e-5, rtol=0, err_msg=original.name)
        if original.name.startswith(("Buckle strap", "Punch strap")):
            straps[original.name] = bvh(original.evaluated_get(graph))

    touched = set()
    contacts = []
    for x in (-86, 100):
        for z in (-10.4, 10.4):
            point = (x, top, z)
            gap, name = min((tree.find_nearest(point)[3], name) for name, tree in straps.items())
            touched.add(name)
            seat = bench.find_nearest(point)[3]
            error = max(gap, seat)
            assert error <= TOL, (point, name, error)
            contacts.append({"pointMm": list(point), "part": name, "strapDistanceMm": gap, "seatDistanceMm": seat})
    assert len(straps) == len(touched) == 4
    assembly = {**after, "gaugeContacts": seated, "clearanceMm": float(lo[1] - top),
                "boundsMm": [lo.tolist(), hi.tolist()], "excludedGround": slate.name,
                "mountMm": list(gauge.matrix_world.translation), "localTransformsChecked": len(local)}
    return host, gauge, xyz, {"assembly": assembly, "contacts": contacts,
                              "support": {"name": bench_name, "topMm": top, "toleranceMm": TOL}}


def main():
    cuff, = (s for s in saved_scenes() if s["values"]["scene.host"] == "cuff")
    _, _, _, record = place(cuff, {"translationMm": [0, -6, 0], "rotationDeg": [-90, 0, 0], "scale": 1})
    a = record["assembly"]
    seated, objects, vertices = a["gaugeContacts"], a["pieces"], a["vertices"]
    top = record["support"]["topMm"]
    max_error = max(max(c["strapDistanceMm"], c["seatDistanceMm"]) for c in record["contacts"])
    print(f"Cuff on oak at Y={top:g} mm: {seated} seated gauge vertices, {objects} evaluated objects, "
          f"{vertices} vertices, none more than {TOL} mm below the top. "
          f"Four strap contacts, max error {max_error:.6f} mm.")


if __name__ == "__main__":
    main()
