"""Offset porcelain holder, core, fire-polished cover and its threaded rim."""
from math import pi,cos,sin,hypot
from mathutils import Vector as V
from scenes.studies.reading_lamp.study import BULB,LAMP,NORMAL
from scenes.trial.workshop import FRONT
from . import finish
from .turn import branch,profile,section

SEAT=8.45  # in bulb-local millimetres


def source(parts,stock,radius=7.65):
    """The host power now belongs to a lamp inside the diffuser."""
    bulb=parts['bulb']
    rows=[]
    for j in range(65):
        t=pi*j/96
        rows.append((-radius*cos(t),radius*sin(t),0))
    r=rows[-1][1]
    rows.extend([(5.04,r-.87,1),(5.27,r-1.11,1),(5.46,5.25,1),(5.89,5.23,1),
                 (6.43,5.48,1),(7.16,5.86,1),(SEAT,5.86,1)])
    profile(bulb,rows,[bulb.active_material,stock],193)
    bulb.name='Lamp · source inside opal'


def neck(parts,ceramic):
    """Connect the existing eccentric optical centre to the axial socket.
    Carry the lamp, its flange and the threaded shield on a common plane.
    """
    base=parts['globe.neck']
    local=FRONT.rotation_difference(NORMAL).inverted()@(BULB-LAMP)
    height=local.z
    offset=V((local.x,local.y,0))
    collar=parts['socket'].active_material
    oxide=parts['socket'].material_slots[1].material
    rows=[(height+SEAT,13.43,0),(height+SEAT+.08,13.5,0),
          (height+SEAT+.25,13.54,0),(height+SEAT+.46,13.51,0),
          (height+SEAT+.57,13.44,0),(height+SEAT+.68,13.28,1),
          (height+SEAT+.76,13.01,1),(height+SEAT+.88,12.85,0)]
    shifts=[offset]*len(rows)
    for r,h,_,_ in section([(12.75,height+SEAT+1.01),(11.95,12.32),(7.91,16.76),(7.89,20.23)],45):
        t=(h-height-SEAT-1.01)/(20.23-height-SEAT-1.01)
        rows.append((h,r,0))
        shifts.append(offset*(1-t*t*(3-2*t)))
    for h,r,k in [(20.67,7.88,0),(20.88,7.79,0),(21.03,7.61,2),
                  (21.19,7.43,2),(21.35,7.41,1),(21.425,7.92,1),
                  (21.52,8.06,1),(21.68,8.09,1),(21.83,8.07,1),
                  (21.94,7.91,1),(22.35,7.91,1),(22.44,7.81,2),
                  (22.52,7.67,2),(23.4,7.67,0)]:
        rows.append((h,r,k))
        shifts.append(V((0,0,0)))
    profile(base,rows,[ceramic,collar,oxide],240,shift=lambda i:shifts[i])


def glass(parts,t=.63,roughness=.062):
    """A closed cover, open at its mounting flange. Both poles are single
    vertices. Follow the actual path between two distinct interfaces.
    """
    globe=branch(parts['bulb'],'globe.envelope','glass','Flashed opal · domed cover')
    arc=[]
    for i in range(81):
        a=pi*.5*i/80
        r,h=12.4*sin(a),-3.68-10.12*cos(a)
        dr,dh=12.4*cos(a),10.12*sin(a)
        norm=hypot(dr,dh)
        arc.append((h,r,h+.52*dr/norm,r-.52*dh/norm))
    rows=[(h,r,0) for h,r,_,_ in arc]
    # The seated bead bears on the flat inner land of the threaded ring.
    rows.extend([(-3.39,12.4,0),(-3.34,12.45,0),(-3.34,12.775,0),
                 (-3.28,12.835,0),(-3.19,12.86,0),(-2.87,12.86,0),
                 (-2.77,12.84,0),(-2.64,12.73,0),(-2.59,12.53,0)])
    length=list(section([(12.47,-2.5),(12.47,2.1),(10.84,4.14),(10.84,7.63)],48))
    rows.extend((h,r,0) for r,h,_,_ in length)
    rows.extend([(SEAT,10.84,1),(SEAT,10.32,1)])
    rows.extend((h+.52*dr,r-.52*dh,1) for r,h,dr,dh in reversed(length))
    rows.extend([(-2.72,11.943,1),(-3.23,11.881,1)])
    rows.extend((h,max(0,r),1) for _,_,h,r in arc[::-1])
    profile(globe,rows,[finish.clear(roughness),finish.flashed(t)],293,sharp=53)


def retainer(parts):
    """A screwed collar supports the underside of the opal mounting bead."""
    rim=branch(parts['bulb'],'globe.keeper','nickel','Opal keeper · turned rim')
    stock=[finish.plated(True),finish.plated(False,'bronze'),finish.plated(False,'brass'),
           parts['socket'].material_slots[1].material]
    rows=[(-5.41,12.73,0),(-5.41,13.12,0),(-5.40,13.23,0),(-5.36,13.37,0),
          (-5.285,13.51,0),(-5.17,13.61,0),(-5.02,13.67,0),(-4.84,13.69,0),
          (-4.65,13.69,0),(-4.54,13.66,0),(-4.39,13.55,0),(-4.25,13.44,1),
          (-4.14,13.405,1),(-4.06,13.405,1),(-3.97,13.44,2),(-3.78,13.55,2),
          (-3.66,13.58,2),(6.16,13.58,2),(6.4,13.51,2),(6.61,13.42,3),
          (6.72,13.38,3),(6.84,13.38,3),(6.98,13.43,0),(7.18,13.64,0),
          (7.36,13.71,0),(7.83,13.71,0),(8.05,13.66,0),(8.28,13.53,0),
          (SEAT,13.39,1),(SEAT,12.965,1),(-3.34,12.965,1),(-3.34,12.525,1),
          (-3.7,12.525,1),(-5.21,12.525,0),(-5.31,12.554,0),(-5.39,12.627,0)]
    profile(rim,rows,stock,288,hollow=True)


def fit(parts,kind='opal'):
    ceramic=finish.fired(True)
    source(parts,ceramic)
    neck(parts,ceramic)
    glass(parts)
    retainer(parts)
