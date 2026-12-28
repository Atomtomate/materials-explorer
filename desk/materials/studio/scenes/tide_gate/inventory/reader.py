"""Fitted guard around the existing opal. The Pilot circuit owns its source."""
from math import cos, sin, tau, radians

import bpy
from mathutils import Vector

from ..joinery import X, Y, Z
from .metal import screw

GLOBE = "T0 · Warm reading light"
P = Vector((-.263,-.333,1.383))
GUARD = .061
PROFILE = (.0065,.00225,.00170,-5,.75)


def socket(h,drop):
    x,y,z = P
    h.mark("reader-base")
    # Keep the original bottom and back feed. The union stops below the cup.
    h.lathe("brass",P,[(-.186,.042),(-.185,.047),(-.181,.05),(-.177,.05),
                       (-.174,.047),(-.173,.042),(-.171,.041),(-.167,.044),
                       (-.164,.045),(-.161,.043),(-.16,.037),(-.157,.034),
                       (-.151,.031),(-.113,.03),(-.107,.036),(-.105,.043),
                       (-.1,.043),(-.097,.04),(-.095,.032),(-.091,.028),
                       (-.079,.024),(-.073,.025),(-.07,.03)],48)
    h.band("oxide",P-.172*Z,.042,.0019,Z,48,6)
    h.band("gold",P-.162*Z,.044,.0017,Z,48,6)
    h.lathe("blue",P,[(-.158,.032),(-.156,.035),(-.153,.036),(-.115,.036),
                      (-.112,.035),(-.109,.032)],44)
    h.band("gold",P-.113*Z,.035,.002,Z,44,7)
    for i in range(12):
        d=X*cos(i*tau/12)+Y*sin(i*tau/12)
        h.pin("turn",P+.0355*d-.156*Z,P+.0355*d-.112*Z,.0018,7)
    inlet=Vector((x,y,1.299))
    h.pin("copper",inlet,Vector((x,-.245,1.299)),.0093,16)
    h.pin("turn",inlet+.021*Y,inlet+.031*Y,.0156,6,bevel=.0012)
    h.pin("brass",inlet+.03*Y,inlet+.042*Y,.0139,20,bevel=.0013)
    h.band("gold",inlet+.041*Y,.0138,.00165,Y,24,7)
    h.pin("turn",inlet-.019*Y,inlet-.03*Y,.0131,24,bevel=.0012)
    h.pin("oxide",inlet-.029*Y,inlet-.032*Y,.0118,20)
    screw(h,inlet-.0318*Y,-Y,.0091,.0039,.36,9,.44)
    h.lathe("turn",P,[(-.073,.028),(-.071,.035),(-.067,.037),(-.064,.037),
                      (-.062,.034),(-.059,.034),(-.056,.039)],44)
    h.band("oxide",P-.061*Z,.034,.0016,Z,44,6)
    # Hollow return underneath the globe. The meridian faces roll around the
    # underside of the sphere instead of burying its lower region in a disc.
    rim = [(-.059,.031),(-.056,.04),(-.051,.045),(-.045,.05),
           (-.04,.058),(-.039,.063),(-.035,.065),(-.032,.064),
           (-.03,.061),(-.03,.049),(-.032,.046),(-.036,.0425),
           (-.041,.0372),(-.046,.031),(-.05,.024),(-.053,.0175),
           (-.0547,.012),(-.055,.003)]
    def lower(z):
        return z-drop*min(1.,max(0.,(z+.055)/.015))
    h.lathe("brass",P,[(lower(z),r) for z,r in rim],64)
    h.band("gold",P+lower(-.033)*Z,.064,.002,Z,56,7)
    h.band("oxide",P+lower(-.04)*Z,.058,.0021,Z,48,7)
    # A thin bed follows the actual third parallel of the 48 by 24 mantle.
    # The 0.1 mm allowance prevents the two surfaces sharing a face.
    seat=[(-.0545,.024),(-.053,.026),(-.0478,.026)]
    seat.extend((-.0541*cos(radians(a)),.0541*sin(radians(a))) for a in (28,25,22.5,20,17))
    seat.append((-.0546,.015))
    h.lathe("seal",P,seat,96,cap=False,seam=True)


def reader(h, values=PROFILE):
    drop, shaft, wire, clock, crown = values
    h.mats["opal"] = bpy.data.materials[GLOBE]
    socket(h,drop)
    h.mark("reader")
    h.sphere("opal",P,.054,48,24)
    h.mark("guard")
    # Each bowed rod starts inside a socket and ends under the ventilated
    # shoulder. Leave the centre facing the observer free of a vertical rib.
    start = -.591-drop/.051
    end = 1.079+.52*(1-crown)
    for i in range(6):
        phase=i*tau/6+radians(clock)
        d=X*cos(phase)+Y*sin(phase)
        path=[P+GUARD*(d*cos(a)+Z*sin(a)) for j in range(23)
              for a in (start+(end-start)*j/22,)]
        h.wire("brass",path,shaft,10)
        a=path[0]
        u=(path[1]-a).normalized()
        h.pin("turn",a-.003*u,a+.009*u,.00585,14,.0047,.00065)
        b=path[-1]
        q=(b-path[-2]).normalized()
        h.pin("turn",b-.007*q,b+.002*q,.0046,12,.0062,.0007)
    h.band("gold",P-.019*Z,.058,wire,Z,56,8)
    def cap(section):
        return [(z+(1-crown)*.012,r*crown) for z,r in section]
    h.lathe("oxide",P,cap([(.051,.0315),(.052,.0345),(.054,.0345),(.056,.032),
                           (.056,.013),(.055,.012),(.054,.014),(.051,.024)]),48,cap=False,seam=True)
    h.lathe("turn",P,cap([(.055,.031),(.056,.034),(.059,.034),(.061,.031),
                          (.062,.026),(.064,.021)]),42)
    h.pin("blue",P+.063*Z,P+.076*Z,.015*crown,32,bevel=.00065)
    for i in range(10):
        d=X*cos(i*tau/10)+Y*sin(i*tau/10)
        h.pin("brass",P+.019*crown*d+.063*Z,P+.018*crown*d+.076*Z,.0024*crown,8)
    h.lathe("brass",P,[(z,r*crown) for z,r in [(.075,.021),(.076,.024),(.078,.024),
                                              (.08,.021),(.082,.013),(.085,.01)]],36)
    h.pin("gold",P+.084*Z,P+.089*Z,.008,20,bevel=.001)
    h.band("gold",P+.1*Z,.0138,.00265,Y,32,8)
