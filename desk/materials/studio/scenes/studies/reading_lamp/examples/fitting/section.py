"""Read the actual radial section through one star on the evaluated shade.

Write numeric samples for the offline viewer. This script uses no lights,
modifies no builder and does not render. The blank room is an isolated
geometry fixture. Run once before publishing the plate manifest.
"""
import json
from math import pi,cos,sin
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scenes.studies.reading_lamp import check_detail,render
from . import check,study


def get_section(parts):
    deps=bpy.context.evaluated_depsgraph_get()
    body=parts['shade'].evaluated_get(deps)
    gilt=parts['shade.chasing'].evaluated_get(deps)
    assert body.matrix_world==gilt.matrix_world
    shell,pts,tri=check_detail.geometry(body.data)
    stamps,_,_=check_detail.geometry(gilt.data)
    cut=len(pts)-74*576
    foil_faces=tri[tri[:,0]>=cut]-cut
    assert foil_faces.min()==0 and foil_faces.max()==74*576-1
    foil=BVHTree.FromPolygons(pts[cut:].tolist(),foil_faces.tolist(),all_triangles=True)
    # This is the star just to the right of centre in the 16 mm bench view.
    theta=17*pi/12
    axis_x=Vector((cos(theta),sin(theta),0))
    axis_y=Vector((-sin(theta),cos(theta),0))
    def meridian(radius,h):
        return axis_x*radius+axis_y*.001+Vector((0,0,h))

    def series(height):
        # A radial cut through the meridian of one star. A 1 µm
        # offset avoids edge and vertex ties in the ray-triangle test.
        axis=height-1.6
        def face(tree,sign):
            start=47 if sign>0 else 56
            hit,*_=tree.ray_cast(meridian(start,axis),axis_x*sign,8)
            if hit is None:
                return None
            return round(float(np.hypot(hit.x,hit.y)),5)
        inner,outer=face(shell,1),face(shell,-1)
        under,silver=face(foil,1),face(foil,-1)
        heel,top=face(stamps,1),face(stamps,-1)
        assert inner<under<silver<outer
        assert .04092<silver-under<.04108
        assert (top is None)==(heel is None)
        if top is not None:
            assert silver<heel<outer<top
        return [round(float(height),4),inner,under,silver,outer,heel,top]
    rows=[series(h) for h in np.linspace(-3.2,3.2,321)]
    peaks=[r[-1]-r[4] for r in rows if r[-1] is not None]
    gap=[r[4]-r[3] for r in rows]
    footprint=[r[0] for r in rows if r[-1] is not None]
    assert 5.47<max(footprint)-min(footprint)<5.55
    assert .138<min(gap)<.19 and .30<max(gap)<.34
    expected={'die':.226,'middle':.268,'proud':.310}[check.selected_die()]
    assert abs(max(peaks)-expected)<.004
    print(len(rows),'evaluated cuts. Face to backing',round(min(gap),5),round(max(gap),5),
          'mm. Highest point of gilt',round(max(peaks),5),'mm')
    tip=list(body.matrix_world@meridian(rows[160][6],-1.6))
    np.testing.assert_allclose(tip,(442.84,235.08,-18.42),atol=.10)
    print('Centre of the section in room mm',tip)
    return dict(recipe=study.CHOICE,step=.02,units='mm',offset=.001,angleDeg=255,
                roomMm=[round(d,5) for d in tip],columns=[
        'fromBandCentre','inside','backOfSilver','frontOfSilver','outerGlass','giltFoot','giltPeak'],rows=rows)


def main():
    if not __debug__:
        raise RuntimeError('Assertions required')
    root=study.build(check.setup())
    bpy.context.view_layer.update()
    record=get_section({p['partId']:p for p in root.children_recursive if p.get('partId')})
    out=render.SCRATCH/'spring'/'section.json'
    out.parent.mkdir(exist_ok=True,parents=True)
    out.write_text(json.dumps(record,separators=(',',':'))+'\n',encoding='utf-8')
    print('Saved',out.name)


if __name__=='__main__':
    main()
