"""Two broken lines of dielectric coating per octant. No added curves or lights."""
from . import module as glass


def stripe(scene,info,high=2.40):
    """Mask a few existing glass faces. Higher reflection in the sight of the sky."""
    if info.get('startPolarDeg')!=55:
        raise ValueError('These marks are indexed to the 55 degree shoulder')
    mesh = scene.objects['Glass · Hollow crown'].data
    d = 550/(4*high)
    paint = glass._glass('Specular inlay',film=d)
    node = next(n for n in paint.node_tree.nodes if n.type=='BSDF_GLASS')
    node.inputs['Thin Film IOR'].default_value = high
    mesh.materials.append(paint)
    # Arc lengths and jogs follow the same 2.5° lattice as the lozenges.
    # This gives one longer cut, then its short echo, repeated every 45°.
    def ids(i,j):
        return frozenset(1+(i+a-1)*144+(j+b)%144 for a in (0,1) for b in (0,1))
    design = [(22,0),(22,1),(22,2),(22,3),(23,4),(24,5),(24,9),(24,10),(25,11)]
    cells = {ids(i,j+18*k) for k in range(8) for i,j in design}
    count = 0
    for p in mesh.polygons:
        if p.material_index==0 and frozenset(p.vertices) in cells:
            p.material_index = len(mesh.materials)-1
            count += 1
    assert count==len(cells)
    info.update(inlayFaces=count,inlayIOR=high,inlayNm=d)
    mesh.update()
    return info
