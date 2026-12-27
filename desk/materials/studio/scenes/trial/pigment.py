"""Light, wax and broken colour for the sky room.

These nodes are added to the existing Blender materials. All streaks and
marks use world coordinates in millimetres. Nothing is projected from the
reference illustration. The depth cue is limited to primary rays.
"""
import bpy
from library.trial.window import Finish


class Binder(Finish):
    def __init__(self, mat):
        self.material = mat
        self.tree = mat.node_tree
        self.bs = self.tree.nodes.get('Principled BSDF')
        self.out = self.tree.nodes['Material Output']
        self.geo = self.node('NewGeometry').outputs
        self.object = self.geo['Position']
        self.style = 'physical'

    def source(self,name):
        s=self.bs.inputs[name]
        if s.is_linked:
            return s.links[0].from_socket
        value=s.default_value
        return tuple(value) if s.type=='RGBA' else value

    def times(self,c,mul):
        return self.node('MixRGB',1,c,(*mul,1),blend_type='MULTIPLY').outputs[0]

    def spark(self,power,c):
        emission=self.node('Emission',(*c,1),power)
        old=self.out.inputs['Surface'].links[0].from_socket
        self.wire(self.out.inputs['Surface'],self.node('AddShader',old,emission.outputs[0]).outputs[0])

    def tone(self,gain):
        self.put('Base Color',self.times(self.source('Base Color'),gain))

    def hatch(self,along,across,span):
        st=self.node('CombineXYZ',self.dot(self.object,along),
                     self.dot(self.object,across),self.dot(self.object,span)).outputs[0]
        return self.noise(1,2.4,st,.255)

    def air(self,factor,ink):
        z=self.node('CameraData').outputs['View Z Depth']
        range_ = self.linear(z,1/2270,-1320/2270,True)
        path=self.node('LightPath').outputs['Is Camera Ray']
        a=self.mul(range_,path)
        q=self.out.inputs['Surface']
        old=q.links[0].from_socket
        lit=self.node('Emission',(*ink,1),1).outputs[0]
        self.wire(q,self.node('MixShader',self.mul(a,factor),old,lit).outputs[0])


def table(g,first,day,haze,red):
    # Sloping louvers across the desk. A ragged second line in each patch
    # splits into scratches in the hard varnish, then a soft penumbra.
    chisel=g.hatch((.045,0,.006),(.041,.125,.25),(.002,.39,.01))
    pull=g.hatch((.013,0,.003),(.06,.069,.086),(.004,.051,.003))
    grain=g.grain((1.91,.54,1.3),2.6,.57)
    flake=g.add(g.add(g.mul(pull,.34),g.mul(chisel,.53)),g.mul(grain,.39))
    tooth=g.cut(flake,.701,14)
    g.tone((.25,.31,.89))
    g.put('Base Color',g.mix(g.cut(pull,.415,2.61),g.source('Base Color'),
              g.mix(g.cut(chisel,.42,3.8),(.014,.019,.063,1),(.14,.074,.061,1))))
    band=g.dot(g.object,(.0107,-.006,.0043+first*.0017))
    scratch=g.linear(flake,.31,-.203)
    k=g.math('FRACT',g.add(band,g.add(g.add(scratch,g.linear(g.grain((93,76,151),2),.592,-.19)),.23)))
    shutter=g.mul(g.linear(k,17,-1.07,True),g.linear(k,-15,6.17,True))
    louver=g.mul(shutter,g.linear(g.math('SINE',g.dot(g.object,(.007,.019,-.04))),2.86,1.76,True))
    sides=g.cut(g.math('SINE',g.dot(g.object,(-.027,.007,0))),.02,6.41)
    value=g.mul(louver,g.linear(pull,1.49,.18))
    lit=g.add(g.mul(value,g.linear(tooth,1.37,.64)),g.mul(tooth,.038))
    sections=g.linear(g.dot(g.object,(.003,.003,.0001)),1.07,1.095,True)
    pools=g.grain((57,81,129),2.6,.447)
    breaks=g.linear(g.add(pull,pools),3.49,-2.681,True)
    chips=g.mul(g.linear(g.dot(g.object,(0,1,0)),.25,1.3,True),g.mul(breaks,sections))
    lit=g.mul(lit,g.mul(chips,g.linear(g.dot(g.object,(-.002,0,0)),1.03,1.58,True)))
    warm=1.54*first+.201*red
    g.spark(g.mul(lit,warm),(1,.386,.092))
    # Blue wax picks up light at the scale of a single pull of the brush.
    broken=g.add(g.mul(sides,.57),g.mul(chisel,.75))
    g.spark(g.mul(g.mul(tooth,broken),.057+.283*day+.075*haze),(.47,.67,1.5))
    # Catch a thin line of warm reflected light on wood worn smooth at
    # the desk edge. Outside the bevel only the blue wax is visible.
    slope=g.dot(g.geo['Normal'],(0,1,0))
    roundover=g.mul(g.linear(slope,4,-.17,True),g.linear(slope,-6,5.91,True))
    high=g.linear(g.dot(g.object,(0,1,0)),.147,1.43,True)
    dry=g.linear(g.add(pull,chisel),3.62,-3.03,True)
    g.spark(g.mul(g.mul(high,roundover),g.mul(dry,.128+first*.676+red*.133)),(1,.407,.066))
    g.put('Coat Roughness',g.linear(chisel,.31,.037))
    g.put('Roughness',g.linear(pull,.49,.108))
    g.relief(g.add(chisel,g.mul(grain,.32)),.41,.63)


def skywork(g,first,day,red,weight=1):
    # Broken slashes of reflected gold on the uprights and the far wall.
    chisel=g.hatch((.042,-.031,.003),(.006,.011,.03),(.004,.001,.02))
    # A painted falloff breaks the repeated shadows of the east gallery.
    convect=g.grain((262,196,327),3.2,.53)
    warp=g.linear(convect,.416,-.21)
    shade=g.add(g.dot(g.object,(-.00384,.00356,.00062)),warp)
    flare=g.math('FRACT',g.add(shade,g.linear(chisel,.124,-.082)))
    a=g.mul(g.linear(flare,-17,5.51,True),g.linear(flare,24,-1.25,True))
    d=g.dot(g.object,(.0012,-.00015,.00074))
    b=g.cut(g.math('SINE',g.linear(d,4.41,2.1)),-.36,2.4)
    c=g.mul(g.linear(chisel,3.73,-1.372,True),g.linear(convect,3.8,-1.081,True))
    g.spark(g.mul(g.mul(a,g.mul(g.mul(b,c),g.cut(g.grain((213,159,186),2.6),.451,6.1))),(1.724*first+.059*red)*weight),(1,.41,.122))
    g.spark(g.mul(g.cut(chisel,.46,6),.004+.028*day),(.336,.477,1.38))


def lamplight(bulb):
    """A small illuminated volume below the shade, in observatory coordinates.
    Its energy follows only the desk lamp. The dust stays put when it is off."""
    from .workshop import box,V
    g=Finish('Light in the dust')
    g.material.name='Light in the dust'
    g.tree.nodes.remove(g.bs)
    local=g.vector('SUBTRACT',g.node('NewGeometry').outputs['Position'],tuple(bulb))
    x,y,z=g.node('SeparateXYZ',local).outputs
    drop=g.mul(y,-1)
    x=g.add(x,g.mul(drop,.364))
    z=g.add(z,g.mul(drop,-.249))
    radius=g.math('SQRT',g.add(g.mul(x,x),g.mul(z,z)))
    reach=g.linear(drop,.431,56)
    fall=g.linear(g.math('DIVIDE',radius,reach),-1.026,1.015,True)
    depth=g.mul(g.linear(drop,-.0056,1.06,True),g.linear(drop,.084,.31,True))
    fleck=g.linear(g.grain((36,41,34),2.6,.57),.912,.613)
    mask=g.mul(fleck,g.mul(g.mul(fall,fall),depth))
    source=g.node('Value')
    source.name='Lamplight'
    source.outputs[0].default_value=0
    lit=g.mul(mask,source.outputs[0])
    light=g.node('Emission',(1,.351,.062,1),g.mul(lit,.00129))
    haze=g.node('VolumeScatter',(1,.662,.391,1),g.mul(lit,.000347),.25)
    g.wire(g.out.inputs['Volume'],g.node('AddShader',light.outputs[0],haze.outputs[0]).outputs[0])
    g.material.cycles.volume_step_rate=2.1
    obj=box('Lamplight in the air',bulb+V((-55,-96,35)),(385,209,366),g.material)
    obj.visible_shadow=False


def wake_lamp(lamp):
    strength=1 if lamp['on'] else 0
    volume=bpy.data.objects['Lamplight in the air'].material_slots[0].material
    volume.node_tree.nodes['Lamplight'].outputs[0].default_value=strength
    lamp['dust']=strength


def page_ink(side):
    # The atlas study makes the engraved plates. Preserve its lines and
    # register the indigo to the original UV on the curved, uneven paper.
    obj=bpy.data.objects['Atlas · '+side]
    g=Binder(obj.material_slots[0].material)
    dye=next(n for n in g.tree.nodes if n.bl_idname=='ShaderNodeRGBToBW').outputs[0]
    darkness=g.linear(dye,-2.36,2.38,True)
    u,v,_=g.node('SeparateXYZ',g.node('TexCoord').outputs['UV']).outputs
    recto=side=='Recto'
    x=g.linear(u,174,-92 if recto else -82)
    y=g.linear(v,-286,167 if recto else 149)
    r2=g.add(g.mul(x,x),g.mul(y,y))
    core=g.linear(r2,-.00039,1.51,True)
    broad=g.mul(core,g.linear(darkness,.92,.08))
    old=g.source('Base Color')
    # Spread the soft indigo underprint across the fore-shortened field of
    # the nebula. Filaments follow the same two-arm logarithmic progression.
    if recto:
        axis=g.add(g.mul(x,1.204),g.mul(y,.445))
        slope=g.add(g.mul(x,.173),g.mul(y,.797))
        radius=g.math('SQRT',g.add(g.mul(axis,axis),g.mul(slope,slope)))
        angle=g.math('ARCTAN2',slope,axis)
        curve=g.math('LOGARITHM',g.linear(radius,.01754,.026),2.71828)
        a=g.add(angle,g.linear(curve,-3.17,-1.6))
        floc=g.grain((3.3,1.1,3.8),3.12,.62)
        feather=g.add(radius,g.linear(floc,16,-8))
        edge=g.mul(g.linear(feather,-.047,2.77,True),g.linear(feather,.231,-.43,True))
        trace=g.add(a,g.linear(floc,.458,-.232))
        width=g.linear(g.math('COSINE',g.mul(trace,2)),.49,.619,True)
        filament=g.linear(g.math('COSINE',g.add(g.mul(trace,12),g.mul(floc,5))),.121,.937)
        field=g.mul(edge,g.mul(width,filament))
        stain=g.linear(g.add(g.mul(edge,.32),g.mul(field,.691)),1,0,True)
        # Bind the wash into the fibres here, before evaluating the light.
        old=g.mix(stain,old,g.mix(darkness,(.047,.063,.364,1),(.008,.015,.083,1)))
    g.put('Base Color',g.mix(broad,old,g.times(old,(.206,.32,.774))))
    g.put('Specular IOR Level',.113)
    g.put('Sheen Weight',.019)
    g.put('Subsurface Weight',g.mul(g.source('Subsurface Weight'),.39))
    if recto:
        g.spark(g.mul(stain,.068),(.092,.217,1.33))
    return g


def paint(m,job,first,day,red):
    haze=job['rig']['sky']['haze']
    air=(.007+.053*haze+.024*day,.012+.063*haze+.053*day,.028+.162*haze+.055*day)
    for k,gain in {'leather':(.864,.497,.43),'wall':(.456,.521,1.28),'navy':(.757,.92,1.5),
                   'blue':(.761,.828,1.16),'vellum':(.807,.691,.601),'jade':(1.05,1.32,.81),
                   'oak':(.658,.477,.77),'cloth':(.479,.715,1.184)}.items():
        Binder(m[k]).tone(gain)
    Binder(bpy.data.materials['Indigo paper']).tone((.389,.436,.644))
    Binder(m['foil']).put('Emission Strength',.744)
    table(Binder(m['wood']),first,day,haze,red)
    for k,weight in [('navy',.82),('wall',1.2),('oak',.97),('jade',.45)]:
        skywork(Binder(m[k]),first,day,red,weight)
    background={s.material for key in ('05 · Observatory','06 · Books and plants','07 · Armchair')
                for o in bpy.data.collections[key].objects for s in o.material_slots if s.material}
    for material in sorted(background,key=lambda mat:mat.name):
        if not material.node_tree or material.name=='Open sky':continue
        output=material.node_tree.nodes.get('Material Output')
        if not output or not output.inputs['Surface'].is_linked:continue
        if material in [m['bulb'],m['lining'],m['flame'],m['dust'],m['star']]:continue
        if material.name in ('Leaf edge','New growth','Autumn',m['jade'].name):
            leaf=Binder(material)
            rim=leaf.linear(leaf.node('Fresnel',1.31).outputs[0],1.3,-.05,True)
            vein=leaf.grain((35,54,24),2,.33)
            leaf.spark(leaf.mul(leaf.mul(vein,rim),.041+first*.682),(.862,.748,.193))
        if material.name.startswith('Spine '):
            skywork(Binder(material),first,day,red,.73)
        Binder(material).air(.069+.052*day,air)
    for k in ['gold','brass','olive','blue','copper','bronze']:
        g=Binder(m[k])
        rub=g.hatch((.096,-.045,.032),(.193,.421,.008),(.1,.0,.308))
        height=g.add(rub,g.mul(g.grain((.74,.34,1.8),2.6,.6),.43))
        pits=g.cut(height,.834,9.49)
        g.put('Roughness',g.linear(g.add(g.mul(g.source('Roughness'),.814),g.mul(pits,.299)),1,0,True))
        g.relief(g.add(g.mul(rub,.21),pits),.19 if k=='blue' else .083,.471)
        if k=='blue':
            chip=g.mul(g.cut(g.grain((12,8,7),3,.7),.583,8),pits)
            g.put('Base Color',g.mix(chip,g.source('Base Color'),(.815,.431,.135,1)))
            g.put('Metallic',g.linear(chip,.56,.264))

    # A scattered spectrum across the left leaf. It is a property of the
    # raking light at this table, attached to its curved paper in world space.
    page_ink('Recto')
    g=page_ink('Verso')
    pos=g.node('SeparateXYZ',g.object).outputs
    x=g.linear(pos['X'],.0174,-2.945)
    width=g.linear(g.mul(x,x),-1.11,1.25,True)
    y=g.add(pos['Z'],g.mul(x,-10))
    y=g.add(y,g.mul(g.mul(x,x),-56))
    for delta,color in [(-14,(1,.093,.003)),(-4,(1,.524,.014)),(5,(.063,1,.41)),
                         (14,(.03,.319,1.16)),(22,(.531,.067,.71))]:
        dist=g.math('ABSOLUTE',g.add(y,-(14+delta)))
        mask=g.mul(width,g.linear(dist,-.059,1,True))
        g.spark(g.mul(mask,first*.531),color)
