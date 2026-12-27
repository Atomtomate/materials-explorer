"""Worn edge of the writing table, second travelling case and breakfast china."""
from math import sin,cos,pi,tau
from mathutils import Matrix
from random import Random
import bpy
from .craft import (V,UP,RIGHT,FRONT,group,section,transform,tilt,box,ball,wire,post,axial,grid,
                    many,rim,fillet,rose,mesh,figured,solid,clear)
from ..trial.reading import TEA,DESK


def board(m):
    # The supported front, die and two hanging papers remain registered.
    # Narrow the back of the slab. The rear transom now exposes the seat and
    # floor beyond the working area without moving the camera.
    for name in ('Walnut writing surface','Bolection','Gold fillet','Frieze'):
        obj=bpy.data.objects[name]
        for v in obj.data.vertices:
            if v.co.z<0:
                v.co.z+=108
        obj.data.update()
    clear('03','Rubbed wax')
    t=tilt(9)
    rng=Random(353)
    at=lambda x,y,z:DESK+t@V((x,y,z))
    for k in (-229,-152,-48,42,134,215,287):
        q=at(0,31.061,k)
        d=t@RIGHT
        wire('Board joint',[q-d*759,q+d*759],.17,m['gut'])
        wire('Joint shine',[q-d*759+FRONT*.39,q+d*759+FRONT*.39],.098,m['chestnut'])
    # The long front edge has fresh losses on both the chamfer and the bead
    # where the reader's forearms and the tapes rub the finish.
    for z in (-222,-217,317,320):
        wire('Fine brass stringing',[at(x,31.074,z) for x in (-761,761)],.397,m['olive'])
    for y,r,tone in [(12,1.3,'walnut'),(-16,1.12,'olive'),(-21,2.4,'inkwood')]:
        wire('Table edge',[at(x,y,342.5) for x in (-751,751)],r,m[tone])
    for n,key in ((1149,'chestnut'),(511,'cord'),(673,'walnut'),(279,'gold')):
        tracks=[]
        for i in range(n):
            x=rng.uniform(-659,684)
            side=rng.random()
            z=rng.uniform(-179,319)
            y=31.087
            if side<.51:
                z=335.48-rng.gauss(3.2,3.8)
                ang=rng.uniform(.09,1.37)
                if z>335.5:
                    z=335.5+7.13*sin(ang)
                    y=24+7.13*cos(ang)
            elif side<.69:
                z=342.537
                y=rng.uniform(-19,21)
            length=2.1+rng.random()**3*24
            slope=rng.gauss(0,.84)
            width=.094+rng.random()**2*(.805 if key!='gold' else .693)
            tracks.append([(*at(x+length*u,y+.032*sin(8*u+i),z+slope*u),width*v)
                           for u,v in ((0,.12),(.23,1.1),(.38,.95),(.64,.66),(.69,1.05),(1,.09))])
        many('Wear along the grain',tracks,.78,m[key],False,0)
    # A scalloped piece of brass inlay between two taut wires.
    scars=[]
    for j in range(84):
        x=-653+j*16
        scars.append([at(x+u,31.097,310+1.57*sin(u*pi/8)) for u in range(17)])
    many('Wave inlay',scars,.227,m['brass'],False,1)


def tea(m):
    p=TEA
    for h,r,t,k in ((3,52,.96,'olive'),(8,51,1.13,'gold'),(18,36,1.1,'bronze'),(25,49,.97,'olive'),
                    (31,20,1.07,'gold'),(35,19,.58,'blue'),(78,39,.63,'olive')):
        rim('Tea gilt edge',p+UP*h,UP,r,t,m[k],80)
    for a in (1.03,2.62,4.14,5.19):
        q=p+V((sin(a),0,cos(a)))*58
        for y in (22,30,50):
            axial('Gimbal rail cuff',q+UP*y,UP,[(-2.2,2.83),(-1.6,3.78),(1.6,3.78),(2.2,2.83)],m['olive'],16)
        rim('Cup keeper',q+UP*55,UP,3.68,.74,m['gold'],24)
    # A white grip shadowed by two thin gold lines.
    def arc(u):
        return p+V((32+22*sin(pi*u),57+14*cos(pi*u)+6*sin(pi*u),1.93))
    wire('Enamel grip',[arc(j/48) for j in range(49)],1.9,m['bone'])
    for u in (.165,.187,.811,.844):
        v=arc(u)
        rim('Grip wire',v-FRONT*1.95,arc(u+.004)-arc(u-.004),3.38,.66,m['gold'],32)
    rim('Reflected rim in the tea',p+UP*74,UP,34.21,.433,m['olive'],72)
    # Dark blue berry clusters on the hand-painted stems above the foot.
    berry=[]
    for i in range(11):
        a=-1.42+.23*i
        c=p+V((sin(a)*28.3,46.18,cos(a)*28.3))
        d=V((cos(a),0,-sin(a)))
        for k in (-1,1):
            berry.append([(*c,.02),(*(c+UP*1.8+d*1.18*k),.7),(*(c+UP*3.84+d*1.62*k),.066)])
    many('Small bluebells',berry,1.21,m['ink'],False,1)


def luggage(m):
    # A narrow, flat map case at the foot of the chair, with two straps.
    q=V((114,-284,-1595))
    turn=tilt(17)
    at=lambda x,y,z:q+turn@V((x,y,z))
    def part(label,x,y,z,w,h,d,r,key):
        ob=box(label,at(x,y,z),(w,h,d),m[key],r)
        ob.rotation_euler=turn.to_euler()
    part('Travelling case',0,-105,0,287,389,192,11,'walnut')
    part('Cover',0,98,0,292,35,194,7,'bind1')
    part('Case edging',0,81,0,296,7,197,2,'brass')
    for s in (-1,1):
        for z in (-87,87):
            part('Brass corner',s*132,107,z,28,21,23,4,'olive')
        part('Case handle strap',s*89,116,0,26,6,194,2,'bind7')
        part('Case front strap',s*89,24,97,26,183,6,1.8,'bind7')
        part('Buckle',s*89,79,103,23,31,5,1.75,'brass')
        part('Clasp',s*89,76,108,14,9,4,1.35,'bronze')
        for k in (-1,1):
            wire('Handle stitch',[at(s*89+k*11,119.4,a) for a in (-80,80)],.71,m['cord'])
    for i in range(4):
        wire('Trunk piping',[at(s*139,-5+i*19,97) for s in (-1,1)],.963,m['chestnut'])


def writing_angle(atlas):
    # The book and the magnifier are sitting on the board. The bolted press
    # and lamp stay in their sockets. Swing the reader's edge toward the
    # foreground, then redirect just the free end of the printed silk.
    bpy.context.view_layer.update()
    swing=Matrix.Translation(V((-17,0,9))) @ tilt(8).to_4x4()
    pieces={'Walnut writing surface','Bolection','Gold fillet','Frieze','Inlay','Drawer','Pull','Rose',
            'Biconvex','Retainer','Magnifying glass','Loupe handle','Turned cuts','Collar','Handle button',
            'Board joint','Joint shine','Fine brass stringing','Table edge','Wear along the grain','Wave inlay'}
    for collection in (group('03'),group('20')):
        for o in collection.objects:
            if o.name.split('.')[0] in pieces:
                o.matrix_world=swing @ o.matrix_world
    atlas.matrix_world=swing @ Matrix.Diagonal((1,.834,1,1)) @ atlas.matrix_world
    for part in group('01').objects:
        if part.name.split('.')[0] not in ('Indigo almanac','Fine gold dust','Guiding print','Suns','Tape edge'):
            continue
        model=part.matrix_world.copy()
        local=model.inverted()
        def out(v):
            p=model@V(v[:3])
            f=max(0,min(1,(p.x+155)/140,(p.z-153)/78))
            # Ease into the hanging tangent over the entire width of the roll.
            return local@p.lerp(swing@p,f*f*(3-2*f))
        if part.type=='MESH':
            for v in part.data.vertices:
                v.co=out(v.co)
            part.data.update()
        else:
            for spline in part.data.splines:
                for p in spline.points:
                    p.co=(*out(p.co),p.co[3])
    bpy.context.view_layer.update()


def build(m):
    with section('20 · Writing surface'):
        board(m)
        tea(m)
        luggage(m)
    atlas=bpy.data.objects['Left board'].parent
    assert atlas is not None
    writing_angle(atlas)
