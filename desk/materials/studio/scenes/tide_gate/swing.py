"""An articulated carrier for the existing pilot lamp. No added light.

All dimensions are in the instrument's local frame. Both heads move
together. The stationary pipe on the valve and its union stay on the drum.
"""
from math import cos,sin,pi,hypot
from mathutils import Vector,Matrix
from .frame import cast
from .joinery import X,Y,Z,roundline,collection
from .inventory.reader import P

STOPS={'shelf':(0.,0.,0.),'short':(-.019,-.115,-.017),
       'middle':(-.028,-.149,-.036),'long':(-.056,-.203,-.063)}


def seat(h,delta):
    station=P-.186*Z
    toe=station+delta
    edge=toe-.022*Z
    radial=station.xy.normalized()
    r=Vector((radial.x,radial.y,0.))
    u=Z.cross(r)
    axis=Vector((delta.x,delta.y,0.)).normalized()
    transverse=Z.cross(axis)
    # Pad seated on the wooden ledge. The lower spring follows the tangent
    # to the barrel and transfers the overhang moment below the weather band.
    h.pin('iron',station,station+.008*Z,.037,32,bevel=.0012)
    h.pin('brass',station+.007*Z,station+.023*Z,.027,24,bevel=.0018)
    h.pin('gold',station+.021*Z,station+.026*Z,.023,24,bevel=.0016)
    h.pin('iron',station+.024*Z,station+.031*Z,.009,6)
    for i in range(6):
        w=u*cos(i*pi/3)+r*sin(i*pi/3)
        h.pin('gold',station+.031*w+.007*Z,station+.031*w+.012*Z,.0037,8)
    foot=.461*r+1.081*Z
    h.box('iron',foot,(.069,.009,.094),u,-r,Z)
    h.box('brass',foot+.005*r,(.06,.006,.078),u,-r,Z)
    h.pin('copper',foot,-.026*r+foot,.011,18)
    for sign in (-1,1):
        for end in (-1,1):
            p=foot+sign*.021*u+end*.029*Z+.008*r
            h.pin('gold',p,p+.004*r,.004,6)
    # Circular stepped tray. Its top coincides with the existing lamp foot.
    h.pin('iron',edge,edge+.014*Z,.046,36,.057,bevel=.0014)
    h.pin('brass',toe-.012*Z,toe,.057,48,.053,bevel=.0014)
    h.band('gold',toe-.006*Z,.055,.0017,Z,48,8)
    for sign in (-1,1):
        hinge=station+.013*Z+sign*.018*transverse
        q=edge+.006*Z+sign*.021*transverse
        base=foot+.009*r+sign*.018*u
        # The upper links clear the band before dipping to the bracket.
        lead=(.484-r.dot(station))/r.dot(axis)
        corner=hinge+lead*axis
        end=q-.031*axis
        h.wire('brass',roundline((hinge,corner,end,q),.008),.0068,12)
        h.pin('iron',base,q,.0058,12,.0069)
        h.pin('copper',base,base+(q-base)*.23,.009,12,.0077)
        for centre in (base,q,hinge):
            h.pin('gold',centre-.01*transverse,centre+.01*transverse,.0098,16,bevel=.001)
            h.pin('iron',centre-.012*transverse,centre+.012*transverse,.0048,6)
    # Continue the inlet nipple to the existing copper line. Angle the knee
    # around the fixed return rather than piercing the shell below the reader.
    stop=Vector((-.263,-.245,1.299))+delta
    end=Vector((-.263,-.261,1.299))
    route=[stop-.003*Y,stop+.028*Y,end-.043*Y,end]
    h.wire('copper',roundline(route,.011),.0093,16)
    for p in (stop,end-.017*Y):
        h.pin('brass',p-.007*Y,p+.008*Y,.0136,18,bevel=.0012)
        h.band('gold',p+.005*Y,.0135,.0013,Y,18,6)
    return dict(stop=list(stop),bearing=list(foot),toe=list(toe),seatRadius=hypot(toe.x,toe.y))


def tie_back(scene,stop):
    """Comb the upper grass clear of a swinging shoe. Keep the roots planted.

    Use a monotone compression with unit slope at the tie point. Apply it
    in the flower box frame as the bronze arm extends over the right edge.
    """
    from math import exp
    obj=scene.objects.get('T0 · Spray garden')
    if not obj:
        return 0
    start=-.483
    end=-.395 if stop=='long' else -.371
    span=end-start
    affected=0
    for v in obj.data.vertices:
        x,y,z=v.co
        if x<=start or z<=.91:continue
        w=min(1.,(z-.91)/.123)
        goal=start+span*(1.-exp(-(x-start)/span))
        v.co.x=x+(goal-x)*w*w*(3.-2*w)
        affected+=1
    obj.data.update()
    return affected


def fit(scene,m,stop='middle'):
    obj=scene.objects['T0 · Oil reader']
    core=scene.objects['T0 · Fired mantle']
    assert obj.matrix_world==core.matrix_world
    delta=Vector(STOPS[stop])
    info=dict(position=stop,shift=list(delta))
    if delta.length:
        group=collection(scene,'Swinging arm')
        h=cast(group,m,'Reader bracket')
        info.update(seat(h,delta))
        h.finish()
        info['tiedVertices']=tie_back(scene,stop)
        # Post-multiply in local coordinates. The host pose is unchanged.
        obj.matrix_world=obj.matrix_world@Matrix.Translation(delta)
        core.matrix_world=obj.matrix_world.copy()
    info['centre']=list(obj.matrix_world@P)
    return info
