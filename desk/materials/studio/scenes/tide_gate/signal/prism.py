"""Optional Tide Gate jewel. Use IN PLACE OF signal.module, once per scene.

The original mesh, cuts and shader in module.py remain the reproducible baseline.
The crown widens between the tips. Its emitting back keeps its original area.
"""
import bmesh
from mathutils import Vector

from . import module as base

# Linear body colour, radiant colour, strength, transmission, roughness.
# A narrow icy edge on a much bluer body. The reverse table is never retinted.
_CROWN = {
    'Frost':  ((.52,.88,1.),  (.21,.83,1.),    5.4,.15,.115),
    'Ice':    ((.018,.32,1.), (.003,.21,1.),   1.65,.18,.135),
    'Deep':   ((.002,.029,.25),(.001,.043,.66),.51,.13,.154),
    'Heart':  ((.006,.16,.83),(.004,.24,1.),   2.45,.18,.115),
    'Girdle': ((.42,.84,1.),  (.11,.61,1.),    3.70,.22,.115),
}


def _repaint(rose, active):
    for material in rose.data.materials:
        name = material.name.removeprefix(base.PREFIX)
        if name == 'Table':
            continue
        colour, emission, strength, trans, rough = _CROWN[name]
        inputs = material.node_tree.nodes.get('Principled BSDF').inputs
        material.diffuse_color = inputs['Base Color'].default_value = (*colour,1)
        inputs['Roughness'].default_value = rough
        inputs['Transmission Weight'].default_value = trans
        outward = inputs['Emission Color'].links[0].from_node
        outward.inputs[1].default_value = (*emission,1)
        inputs['Emission Strength'].default_value = strength if active else 0.


def _cut(rose):
    """Replace only the stone. The wire ends and the planar reverse stay put."""
    mesh = rose.data
    slots = {m.name.removeprefix(base.PREFIX):i for i,m in enumerate(mesh.materials)}
    p = base._Part()
    tip = p.vertex((0,-48,0))
    reverse = p.vertex((0,base.REAR,0))
    seat, bevel, belt, ridge = [],[],[],[]
    for i,(x,z) in enumerate(base.outline()):
        high = i%2 == 0
        seat.append(p.vertex((x,base.REAR,z)))
        # Every valley is now 50 mm from centre on the front and 40 mm
        # on the rear. The eight compass points remain exactly registered.
        if not high:
            x,z = x*1.25,z*1.25
        belt.append(p.vertex((x,-2,z)))
        bevel.append(p.vertex((x*.925,-7 if high else -10,z*.925)))
        s = .445 if high else .72
        ridge.append(Vector((x*s,-31 if high else -17,z*s)))
    near = [p.vertex(a) for a in ridge]
    # Cut a smaller eight-point blue heart into the bright radial ribs.
    inner = [p.vertex((x*.36,-42 if i%2==0 else -35.5,z*.36))
             for i,(x,_,z) in enumerate(ridge)]
    p.band('Girdle',bevel,belt)
    p.band('Deep',belt,seat)
    for i in range(16):
        p.face('Table',reverse,seat[i],seat[i-1])
        a,b = (i-1,i) if i%2 else (i,i-1)
        side,face = ('Deep','Ice') if i%2 else ('Ice','Deep')
        rib = p.vertex(ridge[a].lerp(ridge[b],.175))
        p.face('Heart' if i%2 else 'Deep',tip,inner[a],inner[b])
        p.face('Frost',inner[a],near[a],rib)
        p.face('Heart' if i%2 else 'Ice',inner[a],rib,inner[b])
        p.face(face,inner[b],rib,near[b])
        p.face('Frost',bevel[a],near[a],rib)
        p.face(side,bevel[a],rib,near[b])
        p.face(face,bevel[a],near[b],bevel[b])
    mesh.clear_geometry()
    mesh.from_pydata(p.xyz,[],p.faces)
    mesh.polygons.foreach_set('material_index',[slots[p.slots[i]] for i in p.indices])
    bm = bmesh.new()
    bm.from_mesh(mesh)
    bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces))
    bm.to_mesh(mesh)
    bm.free()
    mesh.update()


def _apply(rose, active):
    _repaint(rose,active)
    _cut(rose)
    return dict(cut='prism',frontValleyMm=50.,rearValleyMm=40.,faces=len(rose.data.polygons))


def build(scene, state="field"):
    """Read the same scene switches as the stable signal. No scene-wide changes."""
    result = base.build(scene,state)
    group = scene.collection.children[result['collection']]
    rose = group.objects[base.PREFIX+'Wind rose']
    result.update(_apply(rose,result['active']))
    return result
