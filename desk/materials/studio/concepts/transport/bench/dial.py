"""An orthographic photometer with three identical self-lit resolution charts.

The left aperture stays open. The central white circle has scene-linear value
one. Its black surround also has a known level. No lamp or rough surface
changes a direct camera reading on the bare patches.
"""
from math import cos, sin, radians, pi, tau
import bpy
from .table import (camera, source, Case, box, disc, ring, star, cutout, ticks,
                    bolt, material, lightbox, line, bead, geo, circle)

CENTRES = (-126, 0, 126)
WIDTH = 414
WAVELENGTHS = (650,550,450)
# Rubin, Table 2, rows 0.65, 0.55 and 0.45 µm. Dimensionless k.
K = {'window':(8.371e-7, 2.200e-7, 1.925e-7),
     'lowiron':(1.790e-7, 4.632e-8, 4.252e-8)}
COEFFICIENTS = {
    # All coefficients are per metre. The globe values are designed RGB.
    **{key:tuple(4*pi*k/(nm*1e-9) for k,nm in zip(row,WAVELENGTHS))
       for key,row in K.items()},
    'water':(.340,.0565,.00922),  # Pope & Fry, Table 3
    'opal':(42.24,15.12,2.496),  # Star Glass, model of the blue optic
    'sink':(.85,)*3,
    'veil':(.85,)*3,
}
LENGTHS = {'water':(1000,10000), 'opal':(5,20),
           'window':(6,60),'lowiron':(6,60),'sink':(600,1200),'veil':(600,1200)}
INDICES = {'crown':1.51680,'flint':1.78472,'frost':1.51680}
CASES = ('open',*LENGTHS,*INDICES)


def target(x):
    dark, cold, warm, white, black, dim = map(lightbox,(
        (.007,.015,.022),(.19,.62,.91),(1.22,.68,.19),(1.,1.,1.),(.005,)*3,(.20,)*3))
    disc(dark,(x,0,0),49,.45)
    ring(dim,(x,-.4,0),44,.35,.1)
    ticks(warm,(x,-.61,0),43.4,60,3.8,.46,5)
    ring(warm,(x,-.51,0),39,.27,.12)
    ring(cold,(x,-.51,0),38,.23,.12)
    # A celestial navigation mark, a crescent and real line pairs.
    cutout(warm,(x,-.61,26),star(8.8,8,.28,1.22),.12)
    disc(white,(x,-.81,26),1.46,.17,n=32)
    disc(white,(x-18,-.64,20),6.2,.12)
    disc(dark,(x-15.5,-.88,21.6),6.2,.1)
    for dx,dz,r in ((12,18,1.58),(15,24,.8),(22,18,1.25),(18,28,1),(24,11,.75)):
        cutout(white,(x+dx,-.6,dz),star(r*1.6,4,.34,1.15),.14)
    for sign in (-1,1):
        for i in range(7):
            a = i*pi/6
            box(white,(x+sign*(15.5+i*2.7),-.74,0),
                (.58+.18*i,.19,11+3*sin(a)))
        for j in (1,-1):
            box(dim,(x+sign*24,-.61,j*8.6),(20,.11,.44))
        box(cold,(x+sign*28,-.75,-13),(8,.16,.66))
        box(warm,(x+sign*28,-.75,13),(8,.16,.66))
    ring(cold,(x,-.55,0),14,.39,.17)
    disc(black,(x,-.66,0),13,.17)
    disc(white,(x,-.92,0),9,.18)
    for i,mat in enumerate((white,dim,black,lightbox((.9,.05,.028)),
                             lightbox((.09,.73,.11)),lightbox((.05,.14,.95)))):
        box(mat,(x+(i-2.5)*7.3,-.67,-20),(6.67,.17,9))
    for j in range(4):
        box((white,cold,warm,dim)[j],(x,-.6,-27-j*1.95),(29-j*4,.14,.69))


def mask(p):
    # Three square cells with circular apertures. The tilted plate stays
    # completely behind the mask, even at the corners of the gate.
    n = 128
    for x in CENTRES:
        v = [(u,0,w) for u,w in circle(45.4,n)]
        v.extend((63*u/max(abs(u),abs(w)),0,63*w/max(abs(u),abs(w))) for u,w in circle(1,n))
        f = [(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)]
        geo('Aperture',p.ink,(x,-98,0),v,f)
    for s in (-1,1):
        box(p.ink,(s*219,-97,0),(60,2,126))
        box(p.ink,(0,-97,s*96),(506,2,66))


def panel(p):
    mask(p)
    box(p.ink,(0,7,0),(560,8,325),.8)
    # The case is shallow, with no backing in any aperture.
    for sign in (-1,1):
        for z,r,h in ((69,p.ink,9),(72,p.brass,1.4),(74,p.gold,.57),(66,p.gold,.59),
                      (77,p.oil,2),(82,p.ceramic,7),(88,p.brass,2)):
            box(r,(0,-103,sign*z),(520,5,h),min(.32,h*.3))
        for x in (-189,-63,63,189):
            box(p.brass,(x,-105,sign*39.5),(1.15,3,44),.35)
            box(p.gold,(x,-107,sign*35.5),(.34,1,25),.11)
            for z in (16,63):
                cutout(p.gold,(x,-107,sign*z),star(4.5,4,.36,1.48),1,.13)
            for sx in (-1,1):
                line(p.brass,[(x+sx*u,-105.9,sign*v) for u,v in
                     ((0,28),(3,34),(7,38),(11,43),(16,47),(23,52),(30,55),(36,59),(40,66))],.36)
            bolt(p,x,-107,sign*53,.53)
    for i,x in enumerate(CENTRES):
        for r,w,d,y,mat,bevel in (
                (62.3,17.4,5,-102,p.oil,.45),(61.2,1.52,4.8,-104,p.brass,.39),
                (59.6,3.8,4.2,-104,p.ceramic,.32),(57.5,1.09,4.8,-104,p.gold,.33),
                (56.2,4.1,4.4,-104,p.ink,.21),(52,1.36,5,-104.5,p.brass,.38),
                (50.6,3.7,7,-103.7,p.brass,.72),(47.3,2.6,5,-104,p.oil,.25),
                (46.66,.84,4.9,-104.9,p.gold,.26)):
            ring(mat,(x,y,0),r,w,d,bevel)
        ticks(p.paper,(x,-106.5,0),56,72,3.6,.59,6)
        for j in range(4):
            a = tau*j/4+pi/4
            bolt(p,x+58*cos(a),-107.05,58*sin(a),a+.7,1.82)
        box(p.ink,(x,-107,-72),(25,3,11.8),1.33)
        for j in range(i+1):
            box(p.gold,(x+(j-i/2)*3.76,-109,-72),(1.07,.6,6),.21)
        for s in (-1,1):
            bead(p.gold,(x+9*s,-109,-72),.85,n=12)
        cutout(p.gold,(x,-106.7,63),star(4.4,4,.37,1.25),1,.13)


def sample(case):
    mat,g,out = material(case)
    if case in INDICES:
        face = g.nodes.new('ShaderNodeBsdfGlass')
        face.inputs['IOR'].default_value = INDICES[case]
        face.inputs['Color'].default_value = (1,1,1,1)
        face.inputs['Roughness'].default_value = .33 if case=='frost' else 0
        g.links.new(face.outputs[0],out.inputs['Surface'])
        for x,angle in zip(CENTRES[1:],(0,39)):
            box(mat,(x,-66,0),(156 if angle else 104,24,112),rotation=(0,0,radians(angle)))
        return {'index':INDICES[case],'rough':face.inputs['Roughness'].default_value,
                'angles':[0,39],'thicknessMm':24}
    if case=='open':
        return {}
    scat = case=='veil'
    node = g.nodes.new('ShaderNodeVolumeCoefficients')
    for key in ('Scatter','Absorption','Emission'):
        node.inputs[key+' Coefficients'].default_value = (0,0,0)
    node.inputs[('Scatter' if scat else 'Absorption')+' Coefficients'].default_value = COEFFICIENTS[case]
    node.inputs['Anisotropy'].default_value = 0
    g.links.new(node.outputs[0],out.inputs['Volume'])
    for x,length in zip(CENTRES[1:],LENGTHS[case]):
        disc(mat,(x,-8-length/2,0),45.4,length)
    return {'pathMm':LENGTHS[case],'coefficient':COEFFICIENTS[case],
            'component':'scatter' if scat else 'absorb',
            **({'k':K[case]} if case in K else {}),
            **({'nm':WAVELENGTHS} if case in (*K,'water') else {})}


def build(scene, case):
    assert case in CASES
    camera((0,-11200,0),(0,0,0),WIDTH)
    p = Case()
    panel(p)
    source((-243,-239,236),(0,-102,11),284,89,3.8,(1,.72,.44))
    source((280,-204,-94),(22,-101,-14),90,191,1.38,(.38,.66,1))
    source((12,-163,148),(4,-100,23),460,19,1.92,(1,.84,.68))
    for obj in scene.objects:
        if obj.type!='CAMERA' and obj.location.y<0:
            obj.location.y -= .032
    for x in CENTRES:
        target(x)
    scene.cycles.volume_bounces = 5
    return {'rig':'Chart','centres':CENTRES,'widthMm':WIDTH,**sample(case)}
