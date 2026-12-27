"""Modelling helpers. Camera coordinates are in millimetres, with Y up."""
from math import sin, cos, pi, tau
import bpy
from mathutils import Matrix
from ..trial.workshop import (V, UP, RIGHT, FRONT, tilt, mesh, box, wire, many, ball,
                               solid, figured, rim, post, grid, axial, emittance, section)


def group(prefix):
    return next(c for c in bpy.data.collections if c.name.startswith(prefix+' · '))


def clear(prefix, *names):
    parts = [o for o in group(prefix).objects if not names or o.name.split('.')[0] in names]
    bpy.data.batch_remove(ids=parts)


def transform(collection, where, angle, anchor=(0,0,0), scale=(1,1,1)):
    xform = (Matrix.Translation(V(where)) @ tilt(angle).to_4x4()
             @ Matrix.Diagonal((*scale,1)) @ Matrix.Translation(-V(anchor)))
    bpy.context.view_layer.update()
    for part in collection.objects:
        part.matrix_world = xform @ part.matrix_world


def fillet(name, center, width, height, radius, depth, material):
    points=[]
    for i, (sx,sy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(7):
            a=pi*.5*(i+j/6)
            points.append(V(center)+V((sx*(width/2-radius)+radius*cos(a),
                                       sy*(height/2-radius)+radius*sin(a),0)))
    return wire(name,points,depth,material,True)


def rose(name,p,r,ink,angle=0,axis=UP,hor=RIGHT,thickness=.85):
    strokes=[]
    for j in range(8):
        a=angle+j*pi*.25
        v=cos(a)*hor+sin(a)*axis
        strokes.append([(*p,1.8),(*(p+v*r*.21),1.27),(*(p+v*r*(.61 if j%2 else 1)),.05)])
    return many(name,strokes,thickness,ink,False,1)


def palette(m):
    m.update(
        walnut=figured('Oiled black walnut',(.017,.005,.006),(.119,.041,.013),
                       (16,181,33),.33,.26,0,.19),
        chestnut=figured('Burr walnut',(.051,.013,.012),(.225,.07,.021),(63,9,12),.34,.32,0,.14),
        inkwood=figured('Blue stain on ash',(.008,.011,.029),(.061,.083,.167),
                       (11,147,19),.38,.21,0,.12),
        woad=figured('Woad moiré',(.013,.01,.046),(.091,.069,.19),(35,118,17),.47,.05,0,.36),
        linen=figured('Unbleached linen',(.384,.281,.227),(.726,.609,.512),
                      (4,8,7),.67,.02,0,.12),
        cord=figured('Old gold thread',(.243,.087,.028),(.735,.419,.146),
                     (1.1,1.5,1.8),.36,.1,.54,.04),
        gut=solid('Binding cord',(.087,.025,.013),0,.46,.12),
        blackwood=solid('Ebonised walnut',(.013,.008,.015),0,.36,.19),
        wick=emittance('Beech oil flame',(1,.347,.044),26),
        coalbrass=solid('Blackened brass',(.131,.056,.031),.84,.265,.12))
    for k in ('woad','linen','cloth'):
        inputs=m[k].node_tree.nodes['Principled BSDF'].inputs
        inputs['Sheen Weight'].default_value=.16 if k!='linen' else .23
        inputs['Sheen Roughness'].default_value=.42
    for i,c in enumerate(((.048,.077,.143),(.095,.043,.018),(.021,.039,.092),(.054,.075,.062),
                          (.223,.061,.021),(.127,.045,.02),(.236,.137,.04),(.082,.022,.017))):
        m['bind'+str(i)]=figured('Leatherbound %02d'%i,tuple(.32*v for v in c),
                                  tuple(1.47*v for v in c),(12,17,5),.418,.149,0,.124)
