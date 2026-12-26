"""The nocturne instrument. The turned fittings and stones are true meshes.
Only the chart keeps a clear patch for the changing HTML inscription."""
import bpy
import studio as s
from math import cos,sin,pi,atan2,asin,sqrt,radians
from random import Random

tau=2*pi
def polar(a,r): return r*cos(a),r*sin(a)
def offset(p,a,x,y):
    return p[0]+x*cos(a)-y*sin(a),p[1]+x*sin(a)+y*cos(a)

class Turnery:
    """Collect small cuts of each alloy into one object."""
    def __init__(self,m):
        self.m=m
        self.batches={}
        self.lift=0
    def append(self,metal,v,f,smooth=False):
        a,b=self.batches.setdefault((metal,smooth),([],[]))
        i=len(a)
        a.extend([(600+x,432+y,z+self.lift) for x,y,z in v])
        b.extend([tuple(i+p for p in face) for face in f])
    def finish(self,part=None):
        for (metal,smooth),(v,f) in self.batches.items():
            obj=s.mesh('Celestial • '+metal,v,f,self.m[metal],smooth)
            if part:
                slot='casting' if metal=='brass' else metal
                obj['nocturne_part']=part+'.'+slot+('.smooth' if smooth else '.faceted')
            if metal=='crystal': obj.visible_shadow=False
    def grid(self,metal,rows,smooth=False,loop=True):
        n=len(rows[0]); end=n if loop else n-1
        self.append(metal,[p for row in rows for p in row],
          [(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i)
           for j in range(len(rows)-1) for i in range(end)],smooth)
    def turn(self,metal,profile,p=(0,0),n=320,smooth=True,reed=None):
        # Clockwise profile from the outer wall, over the lip and into the well.
        rows=[]
        for r,z in profile:
            row=[]
            for i in range(n):
                a=tau*i/n
                dr,dz=reed(a,r,z) if reed else (0,0)
                row.append((p[0]+(r+dr)*cos(a),p[1]+(r+dr)*sin(a),z+dz))
            rows.append(row)
        self.grid(metal,rows,smooth)
    def bead(self,metal,p,r,z,h,n=12):
        self.turn(metal,[(r*cos(a*pi/10),z+h*sin(a*pi/10)) for a in range(-2,6)],p,n)
    def wire(self,metal,p,r,z,rad,n=240):
        self.turn(metal,[(r+rad*cos(tau*i/10),z+rad*sin(tau*i/10)) for i in range(11)],p,n)
    def stroke(self,metal,curve,z,r,k=7):
        rows=[]
        for i,p in enumerate(curve):
            a=curve[max(0,i-1)]; b=curve[min(len(curve)-1,i+1)]
            d=atan2(b[1]-a[1],b[0]-a[0])
            rows.append([(*offset(p,d,0,r*cos(tau*j/k)),z+r*sin(tau*j/k)) for j in range(k)])
        self.grid(metal,rows,True)
    def star(self,metal,p,r,z,h,points=4,ratio=.26,start=0):
        v=[(*p,z+h)]
        for i in range(points*2):
            rad=ratio*r if i%2 else (.61*r if points==8 and i%4==2 else r)
            v.append((*offset(p,start+i*pi/points,rad,0),z))
        self.append(metal,v,[(0,i+1,(i+1)%(points*2)+1) for i in range(points*2)])
    def spear(self,metal,base,d,profile,z):
        # A tapered ridge, with two dissimilar graver cuts along the middle.
        rows=[]
        for u,w,h in profile:
            rows.append([(*offset(base,d,u,v*w),z+t*h) for v,t in
                         [(1,0),(.88,.4),(.05,1),(-.92,.34),(-1,0),(-.94,-.4),(.95,-.4)]])
        self.grid(metal,rows,False)
    def fastener(self,p,d):
        self.turn('bronze',[(12.6,26),(12.3,29),(11.8,30.5),(10,32),(9,32),(8.2,31),(7.7,30),(7,28),(0,28)],p,64)
        self.wire('gold',p,10.6,31.8,.59,56)
        self.turn('black',[(8.4,29),(8,31),(7.5,31),(6.9,29.3),(0,29.3)],p,48)
        self.turn('copper',[(6.85,29),(6.9,31),(0,31)],p,48)
        for side in [0,pi]:
            # Each half is a separate partial disc with a vertical slit wall.
            def arc(r,z,cut):
                a=asin(cut/r)
                return [(*offset(p,d+side+a+i*(pi-2*a)/24,r,0),z) for i in range(25)]
            rows=[arc(6.99,30.6,.88),arc(7.05,32.5,.88),arc(6.92,33.2,.88),
                  arc(6.36,33.8,1.05),arc(4,34.26,1.12),arc(1.13,34.42,1.12)]
            self.grid('brass',rows,True,False)
            self.append('gold',[row[i] for i in (0,-1) for row in rows],[(0,1,2,3,4,5,11,10,9,8,7,6)])
    
def alloy(name,color,glow=0,rough=.39,metal=.65):
    a=bpy.data.materials.new(name)
    a.use_nodes=True
    p=a.node_tree.nodes.get('Principled BSDF')
    p.inputs['Base Color'].default_value=(*color,1)
    p.inputs['Roughness'].default_value=rough
    p.inputs['Metallic'].default_value=metal
    p.inputs['Emission Color'].default_value=(*color,1)
    p.inputs['Emission Strength'].default_value=glow
    return a

def midnight():
    a=alloy('Enamel • midnight',(.009,.028,.075),.32,.56,.18)
    t=a.node_tree; add=t.nodes.new
    bs=t.nodes.get('Principled BSDF')
    tex=add('ShaderNodeTexNoise')
    tex.inputs['Scale'].default_value=3.15
    tex.inputs['Detail'].default_value=8.
    tex.inputs['Roughness'].default_value=.73
    tex.inputs['Distortion'].default_value=.74
    ramp=add('ShaderNodeValToRGB')
    cr=ramp.color_ramp
    cr.elements[0].position=.28
    cr.elements[0].color=(.001,.0035,.012,1)
    cr.elements[1].position=.76
    cr.elements[1].color=(.053,.157,.171,1)
    cr.elements.new(.55).color=(.006,.023,.058,1)
    t.links.new(tex.outputs['Fac'],ramp.inputs['Fac'])
    for k in ('Base Color','Emission Color'): t.links.new(ramp.outputs[0],bs.inputs[k])
    bs.inputs['Specular IOR Level'].default_value=.08
    return a

def crystal():
    # Optical shell. Light passes through undeviated to retain the typesetting.
    a=bpy.data.materials.new('Reflected window • blown crystal')
    a.use_nodes=True
    t=a.node_tree; t.nodes.clear(); add=t.nodes.new
    tr=add('ShaderNodeBsdfTransparent')
    tr.inputs['Color'].default_value=(.955,.99,1.,1)
    gl=add('ShaderNodeBsdfAnisotropic')
    gl.inputs['Color'].default_value=(.74,.90,1.,1)
    gl.inputs['Roughness'].default_value=.066
    mix=add('ShaderNodeMixShader')
    f=add('ShaderNodeFresnel'); f.inputs['IOR'].default_value=1.48
    # Keep a reflection at the edge but attenuate the front fill over the hand.
    split=add('ShaderNodeSeparateXYZ')
    t.links.new(add('ShaderNodeTexCoord').outputs['Generated'],split.inputs[0])
    attenuation=add('ShaderNodeMapRange')
    attenuation.interpolation_type='SMOOTHERSTEP'
    for k,v in enumerate((.33,.95,.94,.045),1): attenuation.inputs[k].default_value=v
    t.links.new(split.outputs['Z'],attenuation.inputs[0])
    factor=add('ShaderNodeMath'); factor.operation='MULTIPLY'
    t.links.new(f.outputs[0],factor.inputs[0])
    t.links.new(attenuation.outputs[0],factor.inputs[1])
    t.links.new(factor.outputs[0],mix.inputs[0])
    t.links.new(tr.outputs[0],mix.inputs[1]); t.links.new(gl.outputs[0],mix.inputs[2])
    t.links.new(mix.outputs[0],add('ShaderNodeOutputMaterial').inputs[0])
    return a

def bezel(t):
    o=(0,0)
    # Bronze foot, rolled lip and diagonally milled grip.
    t.turn('bronze',[(242,-1),(244,1),(244,3),(242,4.2),(238,5),(237,6),(237,12),
                     (240,13),(241,14),(240,17),(236,17),(232,14),(179,12),(178,0)])
    t.wire('brass',o,242,4,1.38)
    t.wire('patina',o,238.8,12,1.42)
    t.wire('brass',o,241.5,15,2.48)
    t.wire('bronze',o,239.7,17.1,1.07)
    t.lift=10
    def reed(a,r,z):
        q=(sin(192*a+(r-233)*.48)+1)/2
        q=min(1.,q*1.4)
        return (.36*q,(q-.3)*2.85*max(0.,1-((r-234.3)/5.7)**2))
    t.turn('brass',[(239.2,6),(239.7,9),(239.2,10.7),(238,11.8),(236.5,13.2),(234,14.4),(232,14.6),(230,14.7),(229,13),(228,9)],n=192*8,reed=reed)
    t.turn('bronze',[(231,3),(231,14),(230.2,17),(229,18),(228,18),(225,21),(219,22),(203,21),(199,22),(197,25),(190,24),(180,21),(177,6)])
    t.wire('copper',o,229.6,17.1,1.28)
    t.turn('brass',[(228.4,16),(228.4,19),(227.9,20.8),(226,22.4),(225,23),(224.6,23),(224.2,22),(223.8,21.4),
                    (223.2,22.8),(222,24.5),(219.5,26.2),(217.2,27),(213,27.8),(208,28.2),
                    (206,27.8),(205.5,26),(204.7,26),(204.4,27),(203,28),(202,27.8),(201,26),(201,21)])
    t.wire('gold',o,226.25,22.5,.55)
    t.wire('black',o,223.94,22,.58)
    t.wire('patina',o,205.23,26.95,.49)
    for i in range(8):
        t.fastener(polar((i+.5)*tau/8,214.65),[.97,.24,2.4,.15,1.92,-1.15,.85,2.9][i])
    # Guilloché, set between the screw heads. The crossings have a changing crest.
    for j in range(8):
        for side in [-1,1]:
            arc=[]
            for i in range(131):
                a=(j-.39+.78*i/130)*tau/8
                r=213.9+side*4.9*sin(i*pi/13)*sin(pi*i/130)**.38
                arc.append(polar(a,r))
            t.stroke('bronze',arc,27.88,.82)
        for i in range(-5,6):
            a=(j+.078*i)*tau/8
            if i==0:
                t.star('gold',polar(a,214),7.2,28,2.5,8,.35,a)
            else:
                t.bead('gold',polar(a,214),1.25,28,1.4)
    t.wire('gold',o,202.7,27.8,1.2)
    # Blue recess, hour markers, two milled rims securing the crystal.
    t.turn('enamel',[(201.5,21),(201.5,25),(201,25.9),(188,26.4),(185,25)])
    for i in range(180):
        d=tau*i/180
        if not i%15:
            t.spear('stargold',o,d,[(187,.1,.6),(194,3.8,2.6),(200,.45,.6)],26.4)
            t.bead('ruby',polar(d,194),1.55,28.6,1.55)
        else:
            l,w=(10,1.02) if i%5==0 else (5.4,.57)
            t.spear('stargold',o,d,[(200-l,w*.7,.6),(199,w,.95),(200,w*.85,.6)],26.4)
    t.turn('brass',[(189,20),(189,27),(188.2,29.8),(186,31.2),(184,33.1),(182,34.7),(180,34.8),(178,33),(178,21),(178.4,1),(177,-4)])
    t.wire('gold',o,187.65,30,1.)
    t.wire('bronze',o,185,32.3,1)
    t.wire('gold',o,180,34.3,1.55)
    t.wire('black',o,178.32,31.7,1.29)
    t.wire('copper',o,178.37,26.55,.97)
    t.lift=0
    t.wire('brass',o,177.38,15.87,.88)
    t.turn('crystal',[(180*cos(i*pi/128),79-37*cos(i*pi/128)**2.79) for i in range(65)],n=240)

def sky(t):
    o=(0,0)
    t.turn('night',[(179.8,4),(179.8,8),(.0001,8)])
    t.wire('stargold',o,165,8.35,.53)
    t.wire('antique',o,162,8.35,.51)
    for i in range(120):
        a=i*tau/120
        t.bead('stargold',polar(a,170),1.26 if not i%5 else .6,8.25,.78,8)
    # Each figure has its own pitch, weight and centre of gravity.
    figures=[
      [(-145,15),(-126,62),(-81,75),(-58,113),(-24,135),(-4,108),(-39,83),(-58,113)],
      [(-126,62),(-102,27),(-69,40),(-81,75)],
      [(-145,15),(-132,-22),(-152,-31)],
      [(-4,108),(33,141),(53,119),(88,114),(108,101),(86,83),(53,119)],
      [(86,83),(77,62),(50,59)],
      [(99,-20),(119,2),(147,-14),(139,-53),(122,-65),(119,2)],
      [(147,-14),(147,24),(137,42)],
      [(99,-20),(62,-26),(34,-45)],
      [(-45,-133),(-17,-133),(6,-146),(34,-135),(55,-128)]]
    prime={(-81,75),(-4,108),(119,2),(33,141),(147,24),(-145,15),(88,114),(-17,-133),(-126,62)}
    rng=Random(76)
    for line in figures:
        t.stroke('constellation',line,8.49,.53)
    for p in sorted({p for line in figures for p in line}):
        if p in prime:
            t.star('stargold',p,rng.uniform(7,11),8.65,1.65,8,.27)
            t.bead('diamond',p,1.8,10.2,1.2)
        else:
            t.bead('stargold',p,rng.uniform(1,2.6),9.2,1.05)
    for i in range(670):
        p=polar(tau*rng.random(),160*sqrt(rng.random()))
        if abs(p[0])<115 and -122<p[1]<-49: continue
        r=.18+rng.random()**5*.94
        if i%19==0:
            t.star('diamond',p,2.4+r*2,8.22,.64)
        else:
            t.append('diamond' if i%3==0 else 'constellation',
                     [(*offset(p,pi*j/3,r,0),8.23) for j in range(6)],[(0,1,2,3,4,5)])
    # Twin-ruled aperture for the changeable legend.
    for y,width in [(-55,41),(-117,54)]:
        for side in (-1,1):
            t.spear('constellation',(0,y),0,[(side*6,.75,.66),(side*width,.3,.3)],8.7)
            t.star('stargold',(side*(width+6),y),2.1,8.65,.74)
        t.star('stargold',(0,y),4.65,8.55,.95)
    
def pointer(t):
    o=(0,0)
    d=radians(24)
    # Raised pivot post and the broad, pierced crescent counterweight.
    t.turn('bronze',[(13,8),(13,14),(11,18),(7,18),(6,27),(.01,27)],n=72)
    t.wire('gold',o,12,16,1.35,64)
    t.spear('brass',o,d,[(-63,3.3,2),(-39,3,1.6),(-20,5,2.9),(33,5.6,2.8),(55,1.6,1.8),(108,1.6,1.8),(152,.2,.1)],22.8)
    t.spear('gold',o,d,[(47,.4,.7),(119,2,1.6),(126,5,2.7),(154,.05,.22)],24)
    moon=polar(d,-67)
    rows=[]
    for i in range(65):
        a=(i/64-.5)*pi
        x=-24*cos(a); w=12*cos(a)**1.5
        rows.append([(*offset(moon,d,x+w*f,23*sin(a)),22.2+h) for f,h in [(0,0),(.09,1.4),(.48,2.9),(.84,2),(.99,.4),(.90,-1.9),(.12,-1.9)]])
    t.grid('gold',rows,True)
    t.wire('copper',moon,23.1,21.4,1.8,64)
    t.wire('gold',moon,21.2,22,.58,64)
    for i in range(11):
        t.bead('gold',offset(moon,d+(i-5)*.24,23,0),1.26,23.35,1.04)
    t.star('stargold',moon,12.5,21.,3.7,8,.28,d)
    t.bead('ruby',moon,3.1,24.3,2.2,20)
    # Flame-shaped openwork fingers spun from two teardrops.
    for sign in (-1,1):
        for width,z,shape,finish in [
             (2.95,23,[(22,0),(39,7),(48,24),(78,17),(108,0)],'gold'),
             (1.34,23.9,[(41,8),(42,17),(59,12),(69,1)],'brass'),
             (2.08,23.3,[(76,0),(89,14),(111,10),(126,0)],'gold')]:
            pts=[]
            for i in range(29):
                tmp=shape[:]
                while len(tmp)>1:
                    tmp=[((1-i/28)*x0+i/28*x1,(1-i/28)*y0+i/28*y1) for (x0,y0),(x1,y1) in zip(tmp,tmp[1:])]
                pts.append(offset(o,d,tmp[0][0],sign*tmp[0][1]))
            t.stroke(finish,pts,z,width,10)
    t.wire('gold',polar(d,74),7,25,1.5,32)
    t.bead('enamel',polar(d,74),5.96,25,3.4,24)
    t.star('stargold',polar(d,74),5,27.35,1.95,4,.29,d)
    # The sun. Alternate long chased flares with curled rays.
    for i in range(24):
        a=d+i*tau/24
        if i%2==0:
            t.spear('gold',o,a,[(10,.82,1.8),(18,3.84,3.4),(25,1.85,2.7),(37,.09,.16)],27.6)
        else:
            pts=[offset(o,a,14+15*j/21,sin(tau*j/21)*1.12) for j in range(22)]
            t.stroke('brass',pts,27.1,1.47,8)
    t.turn('bronze',[(16,22),(16.4,27),(16,30),(14,32),(9,33),(5,30),(.01,27)],n=80)
    t.wire('gold',o,15.6,31,1.82,80)
    t.turn('enamel',[(14,28),(14,32),(13,33),(8,34),(7,31)],n=72)
    for i in range(18):
        t.bead('gold',polar(i*tau/18,11.9),1.22,33.6,1.25)
    t.wire('gold',o,8.85,34.6,1.5,48)
    t.bead('ruby',o,7.77,34.4,6.65,64)

def build(m,*,bezel_materials=None):
    t=Turnery(dict(m,
         crystal=crystal(),night=midnight(),
         antique=alloy('Incised meridian',(.43,.21,.076),.16),
         stargold=alloy('Pale leaf',(.88,.55,.18),.62,.3,.76),
         diamond=alloy('Stardust',(.97,.84,.59),2.2),
         constellation=alloy('Pale wire',(.72,.49,.21),.4)))
    if bezel_materials is None:
        bezel(t)
    else:
        # A separate casting keeps the moving pointer independent of the bezel.
        rim=Turnery(dict(t.m,**bezel_materials))
        bezel(rim)
        rim.finish('bezel')
    sky(t); pointer(t); t.finish('face')
