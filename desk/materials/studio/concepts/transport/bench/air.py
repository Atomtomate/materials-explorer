"""An aperture, three fixed sightings and two scales of dust."""
from math import cos, sin, tau, pi, radians
from random import Random
import bpy
from .table import (camera, source, Case, box, disc, ring, star, cutout, ticks,
                    bolt, material, lightbox, line, bead, link, point, geo, marker)

CASES = ('dry','mist','forward','motes')
STATIONS = ((-130,-118),(0,173),(319,526))
Z = 184


def mast(p,x,y):
    # Three copies of the same tide marker seen through different air paths.
    for z,r,h,m in ((6,46,12,p.oil),(14,43,6,p.brass),(19,39,4,p.gold),
                    (26,31,11,p.ceramic),(32,30,3,p.brass),(38,17,9,p.ink),
                    (46,18,8,p.gold),(82,10,75,p.ceramic),(114,17,12,p.brass),
                    (122,15,6,p.gold)):
        disc(m,(x,y,z),r,h,.84,(pi/2,0,0))
    for j in range(8):
        a = tau*j/8
        line(p.brass,[(x+cos(a)*10,y+sin(a)*10,z) for z in (50,112)],.55)
    for s in (-1,1):
        for r,m in ((2.2,p.brass),(.7,p.gold)):
            line(m,[(x+s*u,y+r-1,z) for u,z in
                 ((12,41),(17,48),(21,60),(21,76),(22,90),(27,104),(36,119),
                  (54,140),(61,155),(62,166),(59,176),(54,184))],r)
        bead(p.gold,(x+s*60,y,163),4.4)
        bead(p.brass,(x+s*54,y-4,Z),5.4)
    for r,w,d,dy,m in ((58,5,7,0,p.brass),(55,4,10,0,p.ceramic),
                       (54,1.3,1,-5.7,p.gold),(51,3,7,-1,p.brass),
                       (48,1.5,2,-3.5,p.oil),(47,1.6,4,-3.5,p.gold)):
        ring(m,(x,y+dy,Z),r,w,d,.38)
    ticks(p.gold,(x,y-6.1,Z),57,48,3.8,.66,4)
    disc(p.brass,(x,y,245),7,8,.6,(pi/2,0,0))
    bead(p.gold,(x,y,251),4.9,(1,1,1.34))
    cutout(p.gold,(x,y,265),star(12.2,4,.32,1.2),3,.46)
    # Reference patches occupy the same plane within a millimetre.
    disc(lightbox((.004,)*3),(x,y,Z),45,2,n=128)
    cutout(lightbox((1,)*3),(x,y-1.6,Z),star(39,8,.33,1.04),.41)
    disc(lightbox((1,)*3),(x,y-2.1,Z),11,.37)
    for j in range(8):
        a = (j+.5)*pi/4
        disc(p.gold,(x+cos(a)*36,y-2,Z+sin(a)*36),1.2,.46,n=16)


def chamber(p):
    box(p.ink,(0,196,-15),(1800,1560,30),1.3)
    for i in range(-9,10):
        box(p.brass,(i*78+38,187,.5),(1.6,1580,1.3),.2)
    for y in range(-346,614,123):
        box(p.oil,(50,y,.3),(1680,3,1))
        box(p.brass,(50,y+2,.45),(1680,1,1))
    # Sun only enters through real slots along the top of the back wall.
    box(p.ink,(0,635,95),(2200,20,488))
    for i in range(-5,7):
        x = i*113
        box(p.ceramic,(x,616,180),(102,17,378),5)
        box(p.ink,(x,604,165),(93,9,293),3)
        for k in (-1,1):
            box(p.brass,(x+45*k,600,158),(2,5,308),.7)
            box(p.brass,(x+52*k,632,590),(5,30,484),1)
        box(p.brass,(x,590,329),(114,30,14),1)
        box(p.ink,(x,627,590),(42,22,510),2)
        box(p.brass,(x-23,621,588),(4,16,513),.42)
    for z in (359,374,516,672,687,762):
        box(p.ink,(0,634,z),(1920,24,8),1)
    box(p.oil,(0,635,954),(2280,40,362))
    box(p.ink,(-523,234,222),(18,1000,620),3)


def air(case):
    mat,g,out = material('Air in the aperture')
    medium = g.nodes.new('ShaderNodeVolumeCoefficients')
    for key in ('Scatter','Absorption','Emission'):
        medium.inputs[key+' Coefficients'].default_value = (0,0,0)
    coeff = .78 if case!='dry' else 0
    phase = .66 if case in ('forward','motes') else 0
    medium.inputs['Scatter Coefficients'].default_value = (coeff,)*3
    medium.inputs['Anisotropy'].default_value = phase
    g.links.new(medium.outputs[0],out.inputs['Volume'])
    box(mat,(0,156,380),(1640,926,862))
    return {'scattering':coeff,'anisotropy':phase,'frontY':-307}


def dust():
    # A dilute population of individually resolvable translucent flakes.
    # Preserve the continuous background and the sun. Never add emission.
    mat,g,out = material('Floating flax')
    mix = g.nodes.new('ShaderNodeMixShader')
    mix.inputs[0].default_value = .73
    for i,shader in enumerate(('Diffuse','Translucent')):
        b = g.nodes.new('ShaderNodeBsdf'+shader)
        b.inputs[0].default_value = (.86,.77,.57,1)
        g.links.new(b.outputs[0],mix.inputs[i+1])
    g.links.new(mix.outputs[0],out.inputs['Surface'])
    rng = Random(87)
    v,f = [],[]
    for _ in range(1175):
        x,y,z = rng.uniform(-292,318),rng.uniform(-299,358),rng.uniform(41,392)
        if any(abs(x-u)<65 and abs(y-w)<47 for u,w in STATIONS):
            continue
        r = rng.uniform(.14,.83)
        a = rng.uniform(0,tau)
        b = rng.uniform(-.72,.72)
        k = len(v)
        for dx,dz in ((-1,-1),(1,-1),(1,1),(-1,1)):
            v.append((x+r*(dx*cos(a)-dz*sin(a)*.58), y+r*b*dz,
                      z+r*(dx*sin(a)+dz*cos(a)*.58)))
        f.append((k,k+1,k+2,k+3))
    geo('Flax suspended in the slot',mat,(0,0,0),v,f)
    return len(f)


def build(scene, case):
    assert case in CASES
    camera((0,-715,185),(0,190,133),lens=41.5)
    p = Case()
    chamber(p)
    for x,y in STATIONS:
        mast(p,x,y)
    sun = bpy.data.lights.new('High window','SUN')
    sun.energy,sun.color,sun.angle = 7.8,(1,.72,.398),radians(.76)
    point(link('Sun',sun,(318,1000,508)),(0,0,0))
    source((-366,-350,424),(0,108,116),151,420,9.3,(.53,.76,1))
    source((251,-265,313),(-73,69,150),360,65,2.1,(1,.64,.31))
    params = {'rig':'Air',**air(case),'flakes':dust() if case=='motes' else 0}
    bpy.context.view_layer.update()
    params.update(marks={k+s:marker(scene,(x+dx,y-2,Z+dz))
                         for k,(x,y) in zip(('near','mid','far'),STATIONS)
                         for s,dx,dz in [('Light',0,0),('Dark',26,12)]})
    return params
