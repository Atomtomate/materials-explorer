"""Light a single card, then compare three enamel samples after switch-off.

The response is a hand-set RGB proxy on a known, half-lit mask. The blue lamp
is real. No process in this script estimates charge or spectral energy yield.
"""
from math import cos, sin, radians, pi, tau
import bpy
from .table import (camera, source, Case, box, disc, ring, star, cutout, ticks,
                    bolt, finish, line, bead, marker, link, point)

CASES = ('unlit','beacon','rest','blue','excited','release','later')
Z = 98
TAU = 4.0
POWER = 2.4


def mount(p,ink):
    # A thin card clipped behind a pair of measuring rings.
    for y,r,t,material in ((58,96,9,p.ink),(52,93,4,p.brass),(48,90,4,p.ceramic),
                            (45,86,2,p.ink),(43,81,1,ink)):
        disc(material,(0,y,Z),r,t,.24,n=192)
    for r,d,w,y,material in ((94,3,2,49,p.gold),(89,1,2.1,45,p.brass),
            (85,5,4,43,p.brass),(81,2,4,42,p.oil),(80,1.52,4,41,p.gold),
            (76,1,1.4,42,p.ceramic),(74,.63,.4,42,p.brass)):
        ring(material,(0,y,Z),r,d,w,min(.27,d*.28),n=192)
    ticks(p.brass,(0,42.22,Z),73,120,4.2,.39,5)
    for r,w,d,y,m in ((96,4,6,0,p.brass),(95,.86,6.6,0,p.gold),
                    (92.2,5,5.5,0,p.ink),(88,1.14,6,0,p.brass),
                    (86,2.3,4,0,p.gold),(83,.57,1.3,0,p.brass)):
        ring(m,(0,y,Z),r,w,d,min(w*.27,.42),n=192)
    ticks(p.gold,(0,-2.93,Z),92,96,3.8,.46)
    for i in range(8):
        a = i*tau/8
        x,z = cos(a)*90,Z+sin(a)*90
        disc(p.brass,(x,23,z),2,42,.35)
        disc(p.brass,(x,-3,z),5.24,2.3,.46)
        disc(p.oil,(x,-4.32,z),4,.72,.24)
        bolt(p,x,-5.24,z,a-.42,2.37)
        ax = cos(a)*74
        az = Z+sin(a)*74
        cutout(p.brass,(ax,41.7,az),star(3.42,4,.34,1.04,a),.5,.1)
    # A heavy plinth with captive feet and two levelling screws.
    for z,w,d,h,mat in ((-8,292,131,18,p.oil),(1,281,123,4,p.brass),
                        (4,278,118,4,p.ink),(6,271,111,1,p.gold)):
        box(mat,(0,28,z),(w,d,h),min(h*.28,1.7))
    for sign in (-1,1):
        x = sign*108
        for z,r,h,mat in ((9,21,6,p.brass),(13,17,3,p.ink),(16,15,4,p.gold),
                          (22,11,8,p.brass),(28,15,5,p.oil),(31,15,2,p.gold),
                          (57,10,51,p.ceramic),(84,13,5,p.brass),(86,11,4,p.gold)):
            disc(mat,(x,7,z),r,h,.46,(pi/2,0,0))
        for j in range(14):
            a = tau*j/14
            line(p.brass,[(x+cos(a)*10,7+sin(a)*10,k) for k in (34,80)],.39)
        for y,r,d,m in ((3,16,27,p.brass),(-9,14,9,p.ink),(-14,12,4,p.gold),
                        (-15,9,6,p.ceramic),(-19,6,2,p.oil)):
            disc(m,(x,y,Z),r,d,1 if d>4 else .34)
        bolt(p,x,-20,Z,1.22*sign,4.14)
        box(p.brass,(x-sign*16,3,Z),(18,9,9),1)
        line(p.brass,[(sign*u,16,v) for u,v in
                 ((108,46),(97,46),(91,44),(80,36),(74,29),(71,20),(71,17),(74,13),(79,12),(83,14),(83,18),(81,20))],
                 1.24)
    box(p.ink,(0,48,-20),(1700,1230,5),.9)
    box(p.oil,(0,152,138),(1600,8,540))
    for s in (-1,1):
        for j in range(9):
            x = s*(131+j*14)
            box(p.ink,(x,144,99),(11.8,11,295),2.5)
            if j%3 == 0:
                box(p.brass,(x,136,97),(1.6,2,302),.6)


def bead_test(p, power):
    # A brass fin partway to the paper. Its projected shadow is wider than
    # its image from the oblique gate. Keep both readings on plain paper.
    box(p.brass,(21,27,Z),(9,1.5,76),.38)
    for s in (-1,1):
        box(p.brass,(21,34.4,Z+s*38),(9,16,2),.36)
    for i in range(14):
        a = (i+.5)*tau/14
        x,z = 58*cos(a),Z+58*sin(a)
        cutout(p.brass,(x,42.3,z),star(2.3,4,.27,1.53,a),.19)
    for r in (61,65,66):
        ring(p.brass,(0,42.29,Z),r,.34,.23)
    # Each cusp and wire remains in place for the dark exposure.
    for i in range(8):
        a = tau*i/8
        dx,dz = cos(a),sin(a)
        length = 39 if i%2==0 else 27
        shape = [(dx*r-dz*w,dz*r+dx*w) for r,w in
                 ((length,0),(12,2.85),(7.7,.98),(7.7,-.98),(12,-2.85))]
        cutout(p.gold,(0,-3,Z),shape,1.54,.28)
        if i%2==1:
            line(p.brass,[(dx*r,-3,Z+dz*r) for r in (10,87)],.54)
            bead(p.gold,(dx*39,-3,Z+dz*39),1.78)
    ring(p.brass,(0,-4,Z),11,3.2,6,.45)
    ring(p.gold,(0,-8,Z),10,.9,1.4,.3)
    # One sphere emits on the front and back. There is no auxiliary point light.
    shell = finish('Opaline bead',(.31,.53,.58),.28,.08,
                   glow=((.235,.71,1),power))
    bead(shell,(0,-4,Z),8.6,n=64)


def enamel(p, blue, gain, seconds):
    # Rays from the left travel horizontally. Only the upper half sees the
    # blue light. The gate is physically present in every exposure.
    beam = bpy.data.lights.new('Excitation','SUN')
    beam.energy = 8.5 if blue else 0
    beam.color = (.015,.056,1)
    beam.angle = radians(.12)
    point(link('Excitation',beam,(-180,-103,Z)),(0,-4,Z))
    box(p.oil,(-230,-131,Z-66),(1,83,132))
    base = (.54,.58,.55)
    dead = finish('Unexcited glaze',base,.45)
    ratios = (0,1 if blue else 0,1 if blue else 2**(-seconds/TAU))
    response = tuple(gain*a for a in ratios)
    for i,(x,value) in enumerate(zip((-43,0,43),response)):
        upper = finish('Upper half',base,.45,glow=((.092,1,.485),value))
        for depth,r,m in ((4,20.44,p.brass),(3,19.36,p.ink),(2,18.3,p.ceramic)):
            disc(m,(x,depth,Z),r,1.7,.34)
        for r in [16.4,19.5]:
            ring(p.gold,(x,.78,Z),r,.48,1,.13)
        rim = star(14.1,8,.35,1.1)
        cutout(p.gold,(x,-.39,Z),rim,2,.19)
        shape = star(13.45,8,.35,1.1)
        # Shared equator with a fine brass separator.
        cutout(upper,(x,-2.2,Z),shape[:9],2.42,.09)
        cutout(dead,(x,-2.2,Z),shape[8:]+[shape[0]],2.42,.09)
        box(p.gold,(x,-3.6,Z),(31,.51,.5),.11)
        for j in range(i+1):
            box(p.brass,(x+(j-i/2)*3,42.11,Z-28),(1.26,.46,7),.12)
        for s in (-1,1):
            line(p.brass,[(x,0,Z+s*20),(x,0,Z+s*82 if not x else Z+s*73)],.56)
            bead(p.gold,(x,0,Z+s*24),1.41)
    return {'blue':blue,'response':response,'elapsedSeconds':seconds if gain and not blue else None,
            'halfLifeSeconds':TAU,'gain':gain}


def build(scene, case):
    assert case in CASES
    single = case in ('unlit','beacon')
    camera((117 if single else 48,-495,134),(3,13,Z),lens=48)
    p = Case()
    paper = finish('Uncoated paper',(.56,.54,.51),.83,texture=.018)
    mount(p,paper if single else finish('Indigo underlay',(.011,.026,.05),.53,texture=.009))
    source((-242,-88,244),(0,10,116),105,232,.59,(1,.57,.275))
    source((211,-53,164),(52,10,92),54,171,.32,(.27,.59,1))
    source((12,100,252),(0,7,158),260,36,1.14,(1,.72,.44))
    source((-76,-330,130),(-14,24,110),156,200,.081,(.76,.85,1))
    params = {'rig':'Bead' if single else 'Enamel'}
    if single:
        scene.view_settings.exposure = -1.1
        power = 86 if case=='beacon' else 0
        bead_test(p,power)
        params.update(power=power,bloom=bool(power))
        points = {'bead':(0,-12,Z), 'lit':(-23,42.5,Z+12),
                  'shadow':(31.5,42.5,Z+9),'outside':(46,42.5,Z+9)}
    else:
        blue = case in ('blue','excited')
        gain = POWER if case in ('excited','release','later') else 0
        seconds = 12 if case=='later' else 0
        params.update(enamel(p,blue,gain,seconds))
        points = {k+s:(x,-3.41,Z+z) for k,x in zip(('ref','prompt','stored'),(-43,0,43))
                  for s,z in [('Top',4.2),('Base',-4.2)]}
    bpy.context.view_layer.update()
    params.update(marks={k:marker(scene,v) for k,v in points.items()})
    return params
