"""An isolated end fitting for the linked sky. Preserve the existing drill.

The assembly option is a fabrication angle. It does not move while reading
the transit. Zero gives the exact linked study before this experiment.
"""
from math import radians
from mathutils import Matrix
from .. import almanac, pointers, receiver, vault, study as fixed

DEFAULTS={**fixed.DEFAULTS,'terminalDeg':-15}
N=almanac.ORDER.index(12)
ROD=('fibre'+str(N),'guide12','tip'+str(N),'node'+str(N),'cloud'+str(N))
TIE='link11.12'
MOVED=frozenset('stars.'+name for name in (*ROD,TIE))


def resolve(settings=None):
    if settings is None:
        settings={}
    if not isinstance(settings,dict):
        raise ValueError('Expected settings in a flat dictionary')
    options=dict(settings)
    turn=options.pop('terminalDeg',DEFAULTS['terminalDeg'])
    if type(turn) not in (float,int) or turn not in (0,-15):
        raise ValueError('The terminal has two seating angles, 0 and −15 degrees')
    choice=fixed.resolve(options)
    if choice['interior']!='almanac':
        raise ValueError('The isolated terminal belongs to the linked interior')
    return {**choice,'terminalDeg':int(turn)}


def setting(angle):
    """Tilt the whole 15 mm fibre about its embedded end in room Y."""
    holes=almanac.layout(vault.index_mask())
    seq=almanac.EDGES.index((11,12))
    locations={}
    rotation=Matrix.Rotation(radians(angle),4,'Y')
    for index in (11,12):
        _,_,length,r=almanac.POSITIONS[index]
        base,axis,end=receiver.centre(holes[index],length)
        if index==12:
            move=Matrix.Translation(base)@rotation@Matrix.Translation(-base)
            end=move@end
            axis=rotation.to_3x3()@axis
        locations[index]=(end,axis,r)
    return move,locations,seq


class Link:
    """Replace the solid of the existing tie, keeping its real setting and finish."""
    def __init__(self,obj):
        self.obj=obj

    def solid(self,name,vertices,faces,slot,smooth):
        obj=self.obj
        if obj['pieceId']!='stars.'+name or obj['slotId']!=slot or obj.data.users!=1:
            raise ValueError('Expected a unique link between the two terminal seats')
        mesh=obj.data
        matrix=obj.matrix_basis.inverted()
        mesh.clear_geometry()
        mesh.from_pydata([matrix@v for v in vertices],[],faces,shade_flat=not smooth)
        mesh.update()
        if smooth:
            mesh.set_sharp_from_angle(angle=radians(32))
        if mesh.validate():
            raise ValueError('The returning link was not a clean solid')


def refit(root,angle):
    if root.get('interior')!='almanac' or 'terminalDeg' in root:
        raise ValueError('A new linked assembly is required')
    if angle not in (0,-15):
        raise ValueError('Unknown terminal setting')
    if angle:
        old={o['pieceId']:o for o in root.children_recursive if 'pieceId' in o}
        move,positions,seq=setting(angle)
        for key in ROD:
            o=old['stars.'+key]
            assert o.parent==root
            o.matrix_basis=move@o.matrix_basis
        pointers.bridge(Link(old['stars.'+TIE]),seq,11,12,positions,0.,1.)
    root['terminalDeg']=angle
    return root


def build(m,settings=None):
    choice=resolve(settings)
    angle=choice.pop('terminalDeg')
    return refit(fixed.build(m,choice),angle)
