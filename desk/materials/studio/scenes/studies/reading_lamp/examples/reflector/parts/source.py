"""Compare a downward light engine with the spherical emitter inside the same opal."""
from . import turn,bulb,finish


def button(parts,radius=8.14):
    """The emitting face sits exactly at BULB. The backing meets the
    existing porcelain holder. There is no view-dependent falloff term.
    """
    core=parts['bulb']
    stock=[core.active_material,core.data.materials[1],finish.plated(False,'aluminium')]
    rows=[(0,radius,0),(.035,radius,1),(.035,radius+.18,2),(.07,radius+.29,2),
          (.19,radius+.38,2),(.28,radius+.403,2),(.47,radius+.403,2),
          (.58,radius+.36,2),(.68,radius+.21,1),(.74,radius+.08,1),
          (2.12,radius+.08,1),(2.32,radius+.01,1),(2.47,radius-.16,1),
          (3.15,radius-1.42,1),(3.36,6.14,1),(4.13,5.86,1),
          (bulb.SEAT,5.86,1)]
    turn.profile(core,rows,stock,256)
    core.name='Lamp · flat source inside opal'
