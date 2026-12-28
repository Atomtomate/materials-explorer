"""A reversible, unlit threshold at the inboard edge of the turned stair.

Distances are metres. Add once after the flight, its survey marks and staff
have been fitted. No edits to the water surface, its shaders or its receivers.
"""
from math import cos, sin, pi
from random import Random

from .joinery import Hull, collection
from .paint import finish, material


_NAME = 'Strand · Landing stone'
# West corner X, run in q, length of the submerged approach, high edge Z,
# landward rake in X per q. Test alternatives in bench/strand.
_SIZE = (4.328, 2.992, 2.226, .076, .343)
_WIDTH = .655
_ROOT = -11.9
_JOINT = .006


def _limestone(name, tint):
    """Salt and damp follow elevation at this tide, with a porous wet edge."""
    m,g = material('Strand · '+name)
    p = g.add('BsdfPrincipled')
    point = g.add('NewGeometry','Stone in metres',0).outputs['Position']
    xyz = g.add('SeparateXYZ','Elevation')
    g.link(point,xyz.inputs[0])
    z = g.place(xyz).outputs[2]
    pore = g.noise(point,42.,3.8,.57,.239,'Shell fragments')
    bed = g.noise(g.vec('MULTIPLY',point,(1.2,1.3,4.7)),6.81,3.8,.612,.205,'Porous beds')
    height = g.op('MULTIPLY_ADD',bed,.053,z)
    dry = g.smooth(height,.052,.11,'Evaporating edge')
    mineral = g.op('MULTIPLY_ADD',pore,.337,g.op('MULTIPLY',bed,.663))
    colour = g.ramp(mineral,[(a,tuple(b*v for v in tint))
                             for a,b in ((.253,.588),(.368,.873),(.588,1.),(.735,1.124))],
                    'Oolitic limestone')
    g.link(g.mix(dry,g.vec('SCALE',colour,.446),colour,'Capillary water'),p.inputs['Base Color'])
    g.link(g.op('MULTIPLY_ADD',dry,.327,.238),p.inputs['Roughness'])
    g.link(g.op('MULTIPLY_ADD',g.smooth(z,-.024,.029),.293,1.149),p.inputs['IOR'])
    g.link(g.op('MULTIPLY_ADD',dry,-.322,.33),p.inputs['Coat Weight'])
    p.inputs['Coat Roughness'].default_value = .138
    bump = g.add('Bump','Shallow pits')
    bump.inputs['Strength'].default_value = .355
    bump.inputs['Distance'].default_value = .0019
    g.link(mineral,bump.inputs['Height'])
    g.link(g.place(bump).outputs[0],p.inputs['Normal'])
    g.finish(g.place(p))
    return m


def _palette():
    return dict(
        bed=finish('Strand · Grout',(.119,.155,.132),.693,ior=1.19),
        shell=_limestone('Shell',(.766,.668,.479)),
        pale=_limestone('Honey',(.848,.754,.549)),
        slip=finish('Strand · Smalt',(.006,.026,.162),.237,
                    low=(.0028,.007,.048),pattern=17.,coat=.47,relief=.00068),
        cobalt=finish('Strand · Cobalt',(.009,.051,.23),.201,
                      low=(.003,.014,.078),pattern=26.,coat=.53,relief=.00067),
        ochre=finish('Strand · Worn brass',(.911,.448,.104),.263,.84,
                     low=(.378,.174,.046),pattern=31.,relief=.00043))


def _frame(back,skew,design):
    x0,run,lead,high,splay = design
    def point(t,r,z):
        x = x0+t+splay*r
        return (x,back+_JOINT+skew*(x-.9)+r,z)
    return point


def _structure(h,point,design):
    """One uninterrupted watertight bearing and individually dressed caps."""
    _,run,L,H,_ = design
    lip = .564*H
    trim = L+.202
    # Each cross section winds positively around the long axis. Continue
    # the inboard bearing through the surveyed bed as on the original flight.
    bed = ((0.,_ROOT),(run,_ROOT),(run,H-.029),(trim,lip-.017),
           (L,lip-.056),(.72*L,-.088),(.089*L,-.145),(0.,-.15))
    h.stack('bed',[[point(t,r,z) for r,z in bed] for t in (0.,_WIDTH)],soft=False)

    def cut(key,a,b,profile,joint=.003):
        # The shaped shoulder eases the edge into the recessed bed joint.
        rows = []
        for t,drop in ((a+joint,.0051),(a+joint+.006,0.),
                       (b-joint-.006,0.),(b-joint,.0051)):
            rows.append([point(t,r,z-drop) for r,z in profile])
        h.stack(key,rows,soft=False)

    # The low apron begins under water, practically flush with tread one.
    # Its grade lets even a grazing ray pass over this side of the upper step.
    # A single broad cove carries the wet blue arris into the upper stones.
    toe = ((.004*L,-.193),(L+.16,-.116),(L+.16,lip-.008),
           (L+.018,lip-.009),(.968*L,.001),(.871*L,-.023),
           (.16*L,-.123),(.03*L,-.139),(.004*L,-.142))
    tail = ((trim-.013,-.092),(run-.006,-.076),(run-.006,H-.007),
            (run-.014,H-.001),(run-.028,H),(trim+.061,lip+.003),
            (trim,lip+.001),(trim-.013,lip-.008))
    for shape,cuts in ((toe,(0.,.313,_WIDTH)),
                       (tail,(0.,.381,_WIDTH))):
        for i,(a,b) in enumerate(zip(cuts,cuts[1:])):
            cut('shell' if i==0 else 'pale',a,b,shape)
    # A short band of separate glazed bullnose tiles. Their hidden backs
    # reach through the bedding course. The curved faces pick up the sky.
    rng = Random(5019)
    for i in range(7):
        t0,t1 = i*_WIDTH/7,(i+1)*_WIDTH/7
        T = lip+rng.uniform(-.0014,.0016)
        profile = ((L-.008,-.051),(trim-.002,-.051),(trim-.002,T-.005),
                   (trim-.011,T+.001),(L+.031,T+.001),
                   (L+.009,T-.002),(L-.007,T-.011),(L-.012,T-.024),
                   (L-.012,-.041))
        cut('cobalt' if i%4 in (0,3) else 'slip',t0,t1,profile,.00165)
        # Flush four-point brass inserts echo the original submerged rule.
        t = .5*(t0+t1)
        if i%2==0:
            glyph = []
            for j in range(8):
                rx,ry = (.037,.081) if j%2==0 else (.015,.035)
                glyph.append((t+rx*cos(j*pi/4),L+.102+ry*sin(j*pi/4)))
        else:
            glyph = [(t+dx,L+.102+dr) for dx,dr in (
                         (-.037,-.012),(.037,-.012),(.037,.012),(-.037,.012))]
        h.stack('ochre',[[point(u,v,z) for u,v in glyph]
                        for z in (T-.009,T+.0036)],soft=False)
        if i%2==0:
            # The vertical portion remains visible at grazing incidence.
            h.stack('ochre',[[point(t+dt,r,T-dz) for dt,dz in (
                        (-.019,.025),(0.,.041),(.019,.025),(0.,.011))]
                        for r in (L-.008,L-.014)],soft=False)
    return dict(slabs=4,tiles=7,stars=4)


def build(s, water):
    """Fit the turned flight only. Omitting the call gives the control."""
    if (not water or water.get('mode')!='turned' or
            not all(name in s.objects for name in ('Water · Limestone','Water · Open tide')) or
            'T0 · '+_NAME in s.collection.children):
        return dict(state='absent',objects=[],lights=0)
    back,skew = water['back'][0],water['skew']
    if abs(back-9.28)>.0001 or abs(skew+1.02)>.0001:
        return dict(state='other layout',objects=[],lights=0)
    group = collection(s,_NAME)
    h = Hull(group,_palette(),'Strand · Wet threshold')
    details = _structure(h,_frame(back,skew,_SIZE),_SIZE)
    obj = h.finish()
    return dict(state='field',collection=group.name,objects=[obj.name],lights=0,
                faces=len(obj.data.polygons),triangles=len(obj.data.loop_triangles),
                rootM=_ROOT,frontQ=back+_JOINT,backQ=back+_JOINT+_SIZE[1],
                westM=_SIZE[0],crestM=_SIZE[3],**details)

