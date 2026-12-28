"""Parametric engine turning seen through a smooth, blue glass surface."""
from math import tau
from library.trial.window import Finish
from scenes.studies.reading_lamp.surfaces import _distance


class Layer(Finish):
    """Retain the original coat, add only a local ground underneath it."""
    def __init__(self, base, title):
        self.material=base.copy()
        self.material.name='Lamp · '+title
        self.tree=self.material.node_tree
        self.bs=self.tree.nodes['Principled BSDF']
        self.out=self.tree.nodes['Material Output']
        self.object=self.node('TexCoord').outputs['Object']
        self.geo=self.node('NewGeometry').outputs
        self.style='physical'
        self.h=self.dot(self.object,(0,0,1))
        self.r=self.node('VectorMath',self.vector('MULTIPLY',self.object,(1,1,0)),operation='LENGTH').outputs['Value']
        self.a=self.math('ARCTAN2',self.dot(self.object,(0,1,0)),self.dot(self.object,(1,0,0)))

    def source(self,key):
        return self.bs.inputs[key].links[0].from_socket

    def fixed(self,key,value):
        for old in list(self.bs.inputs[key].links):
            self.tree.links.remove(old)
        self.put(key,value)

    def cos(self,x):
        return self.math('COSINE',x)

    def cut_plate(self,wave,length,slope):
        bump=self.node('Bump',slope,length)
        self.wire(bump.inputs['Height'],wave)
        self.put('Normal',bump.outputs[0])
        return bump


def engine(obj,style):
    target,=[slot for slot in obj.material_slots if 'Kiln blue · shade' in slot.material.name]
    g=Layer(target.material,'Flinqué · '+style)
    h=g.add(g.h,1.60)
    # A continuous engine turn whose pitch follows the developed sheet.
    # The two scrolls meet at the same azimuth as a gold point and at
    # every intervening bead. The angular frequencies close at 2 pi.
    x=g.mul(g.a,48)
    flux=g.noise(4.09,2.4,distortion=.24)
    if style in ('moire','wave','veil','cirrus'):
        # Parallel wavering grooves, slightly closer through the centre.
        pitch=.39 if style=='moire' else .277 if style=='veil' else .315
        travel=6.8 if style=='moire' else 5.7
        wave=g.linear(g.cos(g.add(g.mul(h,tau/pitch),
                      g.mul(g.cos(g.add(x,g.mul(h,.72))),travel))),.5,.5)
    else:
        # A pinched lozenge cut by two cam phases. Bright edges break
        # across the hidden metal independently of the outer glass.
        q=g.mul(h,tau/(.90 if style=='lozenge' else .64))
        left=g.cos(g.add(q,g.mul(x,2)))
        right=g.cos(g.add(q,g.mul(x,-2)))
        wave=g.linear(g.math('MAXIMUM',left,right),.5,.5)
    groove=g.mul(wave,wave)
    edge=g.math('MAXIMUM',_distance(g,h,-3.21,.51),_distance(g,h,3.21,.51))
    limit=g.linear(edge,-2.61,1.18,True)
    depth=g.mul(limit,g.linear(flux,.38,.77))
    sheen=g.mul(groove,depth)
    if style in ('wave','veil','cirrus','facet'):
        # A thin cobalt ground. Most of the optical pattern now comes
        # from a second normal below the existing crown reflection.
        contrast={'wave':.055,'veil':.13,'cirrus':.0,'facet':.115}[style]
        cut={'wave':.036,'veil':.019,'cirrus':.027,'facet':.026}[style]
        power=g.linear(flux,.96,.46,True)
        faded=g.mul(sheen,power)
        glaze=g.source('Base Color')
        tint=g.mix(g.mul(faded,contrast),glaze,(.014,.078,.147,1))
        g.put('Base Color',tint)
        g.put('Metallic',g.linear(depth,.34,.14,True))
        g.put('Roughness',g.add(g.linear(faded,-.038,.27),g.linear(flux,.134,-.067)))
        g.cut_plate(faded,cut,.76)
        target.material=g.material
        return
    cobalt=g.mix(g.linear(g.add(g.mul(flux,.55),sheen),.99,-.18,True),
                 (.0044,.018,.062,1),(.021,.162,.369,1))
    ground=g.mix(g.mul(depth,.75),g.source('Base Color'),cobalt)
    g.put('Base Color',ground)
    g.put('Metallic',g.linear(depth,.63,.03,True))
    g.put('Roughness',g.add(g.linear(sheen,-.078,.282),g.linear(flux,.093,-.035)))
    g.cut_plate(sheen,.044 if style!='moire' else .018,.79)
    target.material=g.material


def sunken(slot,inside,outside,bed=False):
    """Turned circular cuts below a blued finish. A pair of wider
    grooves mark the perimeter of the inner turning, clear of the ticks."""
    g=Layer(slot.material,'Ground under blue')
    r=g.r
    way=g.math('MINIMUM',g.add(r,-inside),g.linear(r,-1,outside))
    run=g.linear(way,8.2,0,True)
    tide=g.noise(1.02,2.1,distortion=.24)
    mark=g.noise(.17,2)
    lines=g.linear(g.cos(g.mul(r,tau/(.139 if bed else .182))),.5,.5)
    ridge=g.math('MAXIMUM',_distance(g,r,inside,.061),_distance(g,r,outside,.052))
    groove=g.mul(g.mul(run,lines),g.linear(tide,.72,.56,True))
    cut=g.add(g.mul(groove,.26),g.mul(ridge,.87))
    pigment=g.source('Base Color')
    tint=(.011,.023,.042,1) if bed else (.008,.032,.069,1)
    field=g.mix(g.linear(g.add(mark,g.mul(tide,.68)),1,-.28,True),pigment,tint)
    g.put('Base Color',g.mix(g.mul(cut,.70),field,(.0032,.0052,.0104,1)))
    g.put('Metallic',g.linear(run,.28,.66 if bed else .25,True))
    g.put('Roughness',g.linear(g.add(g.mul(groove,.074),g.mul(tide,.18)),1,
        .18 if bed else .235,True))
    g.put('Coat Weight',.23 if bed else .245)
    g.put('Coat Roughness',g.linear(mark,.143,.17))
    g.put('Tangent',g.node('Tangent',direction_type='RADIAL',axis='Z').outputs[0])
    g.put('Anisotropic',.42)
    g.put('Anisotropic Rotation',.25)
    g.cut_plate(g.add(g.mul(cut,-1),g.mul(mark,.049)),.038,.78)
    slot.material=g.material


def dial(parts):
    target,=[s for s in parts['pivot.wheel'].material_slots if 'satin blue' in s.material.name]
    sunken(target,11.57,13.43)
    sunken(parts['pivot.well'].material_slots[0],6.98,8.47,True)
