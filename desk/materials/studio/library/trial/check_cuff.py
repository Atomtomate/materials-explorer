r"""In-memory bench contact check. From Studio run .\run.ps1 -m library.trial.check_cuff"""
from math import pi

import bpy
import numpy as np

from library.components.host_qa import bvh, saved_scenes, verify_contact
from library.components.machining import link
from library.components.test_gauge import coordinates, snapshot, transformed
from library.scenes import worker
from library.trial import window

TOL = .005  # millimetres


def main():
    cuff, = (s for s in saved_scenes() if s["values"]["scene.host"] == "cuff")
    host, gauge = worker.assemble(cuff["values"], cuff["instances"])
    assert gauge.parent == host
    seated = verify_contact(host, gauge, snapshot(gauge)[0], "leather")
    assert seated == 453
    slate, = (o for o in host.children if o.active_material and o.active_material.get("nocturne_slot") == "ground")
    slate.hide_render = slate.hide_viewport = True
    local = {o: o.matrix_local.copy() for o in [host, *host.children_recursive] if o != slate}

    # Turn the whole assembly face up. The flat strap backs at Z=-29 meet Y=-35.
    bench_name, = window.build(cuff["values"])["supports"]
    placement = link("Cuff placement", origin=(0, -6, 0))
    placement.rotation_euler.x = -pi/2
    host.parent = placement
    bpy.context.view_layer.update()
    graph = bpy.context.evaluated_depsgraph_get()
    bench = bvh(bpy.data.objects[bench_name].evaluated_get(graph))
    top = bench.ray_cast((0, 0, 0), (0, -1, 0))[0].y
    assert abs(top - window.TOP) <= TOL

    straps = {}
    objects = vertices = 0
    for original, matrix in local.items():
        np.testing.assert_allclose(original.matrix_local, matrix, atol=1e-5, rtol=0, err_msg=original.name)
        if original.type == "EMPTY":
            continue
        obj = original.evaluated_get(graph)
        mesh = obj.to_mesh()
        try:
            xyz = transformed(coordinates(mesh), obj.matrix_world)
            assert xyz[:, 1].min() >= top - TOL, (obj.name, xyz[:, 1].min(), top)
            objects += 1
            vertices += len(xyz)
        finally:
            obj.to_mesh_clear()
        if original.name.startswith(("Buckle strap", "Punch strap")):
            straps[original.name] = bvh(obj)

    touched = set()
    max_error = 0
    for x in (-86, 100):
        for z in (-10.4, 10.4):
            point = (x, top, z)
            gap, name = min((tree.find_nearest(point)[3], name) for name, tree in straps.items())
            touched.add(name)
            error = max(gap, bench.find_nearest(point)[3])
            assert error <= TOL, (point, name, error)
            max_error = max(max_error, error)
    assert len(straps) == len(touched) == 4
    print(f"Cuff on oak at Y={top:g} mm: {seated} seated gauge vertices, {objects} evaluated objects, "
          f"{vertices} vertices, none more than {TOL} mm below the top. "
          f"Four strap contacts, max error {max_error:.6f} mm.")


if __name__ == "__main__":
    main()
