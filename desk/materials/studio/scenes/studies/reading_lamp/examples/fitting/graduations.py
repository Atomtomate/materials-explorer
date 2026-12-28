"""Hand-set scale and a swept coat on the dial. The fiducial stays fixed."""
from math import sin,cos,radians
from .hardware import mesh
from .engraving import Layer
from scenes.studies.reading_lamp.surfaces import _distance


def facets(parts):
    """Polished chamfers on six applied indices. Keep each full foot and
    its meridian. A narrow, flat table separates two reflecting flanks.
    """
    for name,angles,inside,outside,spread in [
        ('scale',(172,176,184,188),14.74,16.79,.72),
        ('ends',(168,192),13.55,16.77,1.09)]:
        obj=parts['pivot.'+name]
        verts,faces=[],[]
        for angle in angles:
            bottom=len(verts)
            # Width as a fraction of the original arc, two end cuts,
            # and the full height of 0.16 mm, just under the pointer.
            for scale,cut,height in [
                    (.96,.006,0),(1,0,.022),(1,0,.061),(.979,.012,.077),
                    (.572,.157,.148),(.508,.173,.158),(.45,.188,.16)]:
                j=len(verts)
                for side,r in ((-1,inside+cut),(-1,outside-cut),
                               (1,outside-cut),(1,inside+cut)):
                    a=radians(angle+side*scale*spread)
                    verts.append((-r*sin(a),r*cos(a),6.90+height))
                if j==bottom:
                    faces.append(tuple(reversed(range(j,j+4))))
                else:
                    for k in range(4):
                        p=j+k
                        q=j+(k+1)%4
                        faces.append((p-4,q-4,q,p))
            faces.append(tuple(range(j,j+4)))
        for mod in obj.modifiers:
            mod.show_render=mod.show_viewport=False
        data=mesh(obj,verts,faces,[obj.active_material],sharp=19)
        for f in data.polygons:
            f.use_smooth=False
    # The long decorative arcs should remain quieter than the graduations.
    for key in ('pivot.engraving','pivot.rule'):
        slot=parts[key].material_slots[0]
        g=Layer(slot.material,'Clutch · brushed chapter line')
        f=g.noise(1.13,2.4)
        g.put('Base Color',g.mix(g.linear(f,.39,.39),g.source('Base Color'),(.354,.148,.038,1)))
        g.put('Roughness',g.linear(g.source('Roughness'),1,.129,True))
        g.fixed('Coat Weight',.13)
        slot.material=g.material


def crown(parts):
    """Fine blue lacquer over a turned annular zone. The relief is confined
    to the shading normal on the 3.8 mm track inside the chapter line.
    """
    slot,=[s for s in parts['pivot.wheel'].material_slots if 'Ground under blue' in s.material.name]
    g=Layer(slot.material,'Rocker · enamel draw')
    r=g.r
    zone=g.linear(g.add(r,-13.37),1.85,0,True)
    flood=g.noise(4.21,2.63,distortion=.26)
    grain=g.noise(.92,2.01)
    fire=g.noise(.19,1.62)
    ramp=_distance(g,r,15.26,1.84)
    wax=g.add(g.mul(flood,.62),g.mul(grain,.35))
    # Rise into the two rolled margins and a smooth highlight across
    # the centre of the rib. The reflection belongs to a clear layer.
    cross=g.mul(g.mul(ramp,ramp),g.linear(ramp,-2,3))
    edge=g.math('MAXIMUM',_distance(g,r,13.43,.181),_distance(g,r,17.05,.252))
    fret=g.mul(edge,g.linear(g.add(fire,g.mul(grain,.71)),1.54,-.48,True))
    glaze=g.add(g.mul(cross,.91),g.add(g.mul(edge,.21),g.mul(fret,.26)))
    field=g.add(glaze,g.mul(zone,g.add(g.mul(wax,.28),g.mul(fire,.018))))
    sapphire=g.mix(wax,(.002,.007,.022,1),(.009,.051,.129,1))
    blue=g.mix(g.mul(zone,.66),g.source('Base Color'),sapphire)
    g.put('Base Color',g.mix(g.mul(fret,.54),blue,(.008,.012,.021,1)))
    g.put('Coat Weight',g.add(.32,g.mul(zone,.47)))
    g.put('Coat Roughness',g.add(g.linear(wax,-.146,.262),g.mul(fret,.12)))
    g.put('Coat IOR',1.50)
    skin=g.node('Bump',.79,.077)
    g.wire(skin.inputs['Height'],field)
    g.put('Coat Normal',skin.outputs[0])
    slot.material=g.material

def sunray(parts):
    """Satin strokes radiate across the scale outside the circular turning.
    Use circumferential scatter here and leave the inner ring's rotation.
    The second lobe is a smoother, weaker lacquer over the blue ground.
    """
    slot,=[s for s in parts['pivot.wheel'].material_slots if 'Rocker' in s.material.name]
    g=Layer(slot.material,'Radial brushing under the scale')
    r=g.r
    zone=g.linear(g.add(r,-13.38),3.12,0,True)
    p=g.mul(g.cos(g.a),15.24)
    q=g.mul(g.cos(g.add(g.a,-1.57079633)),15.24)
    rays=g.node('CombineXYZ',p,q,g.mul(r,.041)).outputs[0]
    fine=g.noise(.081,1.71,rays,.041)
    wide=g.noise(.328,1.55,rays,.052)
    ground=g.add(g.mul(fine,.73),g.mul(wide,.51))
    ink=g.mix(g.linear(ground,1.51,-.47,True),(.004,.010,.030,1),(.012,.065,.152,1))
    g.put('Base Color',g.mix(g.mul(zone,.66),g.source('Base Color'),ink))
    g.put('Metallic',g.add(g.source('Metallic'),g.mul(zone,.394)))
    g.put('Roughness',g.linear(g.add(g.source('Roughness'),
          g.mul(zone,g.linear(ground,.281,-.208))),1,0,True))
    g.put('Anisotropic',g.linear(zone,.33,.42))
    g.put('Anisotropic Rotation',g.linear(zone,-.25,.25))
    g.put('Coat Weight',g.linear(zone,.108,.32))
    g.put('Coat Roughness',g.linear(g.add(g.source('Coat Roughness'),g.mul(zone,-.061)),1,0,True))
    grain=g.node('Bump',.54,.014)
    g.wire(grain.inputs['Normal'],g.source('Normal'))
    g.wire(grain.inputs['Height'],g.mul(ground,zone))
    g.put('Normal',grain.outputs[0])
    slot.material=g.material
