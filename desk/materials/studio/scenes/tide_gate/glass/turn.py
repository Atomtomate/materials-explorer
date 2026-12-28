"""A small alternating return in each octant, entirely outside the sight lines."""
from . import module as glass, option


def build(scene,state="field"):
    """Optional narrow dawn glint on clear glass. Keep all bonded patches intact."""
    info = option.build(scene,state)
    if state=='control':
        return info
    return polish(scene,info)


def polish(scene,record,roughness=.12):
    """Retain the smooth daylight reflection. Cut the second return at 66.25°."""
    if record.get('startPolarDeg')!=55 or glass.STEPS!=144:
        raise ValueError('This return fits the 55 degree shoulder only')
    mesh = scene.objects['Glass · Hollow crown'].data
    mesh.materials.append(glass._glass('Octant return',rough=roughness))
    wet = {(i+a,(j+b)%144) for i,j in glass.DEW for a in (0,1) for b in (0,1)}
    cells,affected = set(),set()
    for sector in range(8):
        cell = []
        for i,j,mm in [(26,2,1.85),(26,3,.50),(27,2,1.95),(27,3,.60)]:
            j += sector*18
            if (i,j) in wet:
                raise ValueError('A water seat would move')
            v = 1+(i-1)*144+j
            n = glass._axis(i*glass.PITCH,j*glass.PITCH)
            mesh.vertices[v].co = n*(glass.OUTER-mm*.001)
            cell.append(v)
        cells.add(frozenset(cell))
        affected.update(cell)
    count = 0
    for p in mesh.polygons:
        if affected.intersection(p.vertices):
            p.use_smooth = False
            if frozenset(p.vertices) in cells:
                p.material_index = len(mesh.materials)-1
                count += 1
    assert count==8
    mesh.update()
    record.update(bevels=count,bevelRoughness=roughness)
    return record
