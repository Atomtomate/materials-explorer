"""An angled brass reading glass. Coordinates in observatory millimetres."""
from math import sin,cos,pi,radians
from .workshop import (UP,RIGHT,FRONT,V,many,rim,ball,box,grid,mesh,post,wire,tilt,axial)
from library.trial.window import Finish


def optics(m):
    # The glass rests on the rolled front of the rim and the butt of the handle.
    theta=21
    angle=radians(theta)
    turn=tilt(28)
    pitch=turn @ tilt(theta,'X')
    normal=pitch @ UP
    origin=V((22,36*sin(angle)+6*cos(angle),27))
    axis=turn@RIGHT
    frame=axial('Magnifying glass',origin,normal,[(-8,33),(-6,36),(5,36),(7,35),
          (7,31),(6,30),(-8,30)],m['brass'],128,True)
    # The ring is tessellated about an oblique axis. Seat its actual lowest
    # vertex even when that point is just off the analytic extremum.
    dy=-min(v.co.y for v in frame.data.vertices)
    frame.location.y+=dy
    origin.y+=dy
    rim('Retainer',origin+7*normal,normal,34.4,1.63,m['gold'])
    rim('Retainer',origin-5*normal,normal,33.6,1.08,m['olive'])
    g=Finish('Lapis reading lens')
    reflected=g.node('BsdfAnisotropic',(.314,.56,.996,1),.093).outputs[0]
    refracted=g.node('BsdfRefraction',(.563,.712,1,1),.049,1.49).outputs[0]
    blend=g.node('MixShader',.46,refracted,reflected).outputs[0]
    g.wire(g.out.inputs['Surface'],blend)
    glass=ball('Biconvex',origin,(31,6.45,31),g.material,48)
    glass.rotation_euler=pitch.to_euler()
    stem=origin-axis*32
    end=origin-axis*78
    end.y=6
    direction=(end-stem).normalized()
    post('Loupe handle',stem,end,5.1,m['olive'])
    for k in (.04,.12,.19,.88):
        p=stem.lerp(end,k)
        post('Collar',p-direction*1.35,p+direction*1.35,6.04,m['gold'],.38)
    ball('Handle button',end,6,m['brass'])
    # Short shop witness marks on the rim.
    ticks=[]
    for i in range(52):
        a=2*pi*i/52
        p=origin+pitch@V((36.09*cos(a),0,36.09*sin(a)))
        ticks.append([p-normal*3.5,p+normal*3.5])
    many('Turned cuts',ticks,.146,m['bronze'],False,1)
