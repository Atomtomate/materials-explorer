"""Turn the two screw ferrules. Compare silvered brass with a white enamel insert."""
from math import tau,radians
import numpy as np
from mathutils import Vector
from library.trial.window import Finish, basis
from scenes.studies.star_glass.glaze import _arc, _axial
from scenes.studies.star_glass.machined import _lay


def ferrule(obj):
    # Same 5.376 mm diameter and 0.44 mm outside height as the original.
    # A recessed groove on a bright shoulder separates the bloom of the
    # edge from the dark, blued screw. Its sink starts at height 0.43.
    origin=Vector(obj['turnOriginMm'])
    axis=Vector(obj['turnAxis'])
    _,u,v=basis(axis)
    t=np.arange(192)*(tau/192)
    plane=np.outer(np.cos(t),u)+np.outer(np.sin(t),v)
    ring=[(-.33,2.688),(.092,2.688),(.133,2.680),(.168,2.664),(.206,2.639),
          (.241,2.603),(.254,2.578),(.260,2.555),(.259,2.541),(.241,2.528),
          (.222,2.519),(.218,2.501),(.236,2.488),(.296,2.462),(.337,2.434),
          (.372,2.397),(.399,2.357),(.418,2.302),(.427,2.260),(.430,2.231),
          (.430,2.180),(.439,2.110),(.440,1.92)]
    points=np.vstack([np.asarray(origin)+h*np.asarray(axis)+r*plane for h,r in ring])
    n=len(t)
    rows=np.arange(len(points)).reshape(-1,n)
    a=rows[:-1]
    b=rows[1:]
    faces=np.stack((a,np.roll(a,-1,axis=1),np.roll(b,-1,axis=1),b),axis=2).reshape(-1,4).tolist()
    faces.extend((rows[0,::-1].tolist(),rows[-1].tolist()))
    obj.modifiers.clear()
    mesh=obj.data
    mesh.clear_geometry()
    mesh.from_pydata(points.tolist(),[],faces)
    mesh.update()
    mesh.polygons.foreach_set('use_smooth',np.ones(len(mesh.polygons),dtype=bool))
    mesh.set_sharp_from_angle(angle=radians(27))
    mesh.update()


def gilt():
    g=Finish('SG · gold ferrules')
    lay,height=_lay(g,.44,True)
    rim=g.linear(g.geo['Pointiness'],7.4,-3.14,True)
    tooth=g.noise(.17,1.9)
    powder=g.noise(.52,1.7)
    rub=g.add(g.mul(lay,.038),g.linear(tooth,.182,-.091))
    shade=g.linear(g.add(powder,g.mul(rim,-.39)),5.9,-2.61,True)
    color=g.mix(rim,(.344,.161,.047,1),(.968,.672,.262,1))
    color=g.mix(g.mul(shade,.35),color,(.227,.077,.022,1))
    g.relief(g.add(height,g.mul(tooth,.46)),.0037,.61)
    g.finish(color,g.math('MAXIMUM',g.add(rub,g.linear(rim,-.145,.331)),.13),1.)
    return g.material


def carriage():
    g=Finish('SG · bearing lands')
    z,x,y=_axial(g)
    lay,feed=_lay(g,.54,True)
    paths=_arc(g,z,x,y,2.23,.106,2.)
    pull=_arc(g,z,x,y,4.35,.176,2.6)
    grit=g.noise(.29,1.85)
    patina=g.noise(1.11,2.1,distortion=.22)
    # The protected metal is local to the ferrules and the rim of the insert.
    angle=g.math('ARCTAN2',y,x)
    mid=radians((-2+11)/2)
    span=radians((11+2)/2)
    x0=g.linear(g.math('ABSOLUTE',g.add(angle,-mid)),166.,-166*span)
    y0=g.add(z,13.4)
    d=g.math('SQRT',g.add(g.mul(x0,x0),g.mul(y0,y0)))
    seat=g.linear(d,-1.62,5.48,True)
    polish=g.linear(g.geo['Pointiness'],9.,-4.48,True)
    oxide=g.linear(g.add(g.add(patina,g.mul(pull,.34)),g.mul(seat,.24)),3.94,-3.04,True)
    dark=g.mul(oxide,g.linear(polish,-.71,1.,True))
    score=g.math('COSINE',g.add(g.mul(z,tau/.118),g.linear(paths,2.43,-1.215)))
    cut=g.mul(g.linear(score,3.8,-2.75,True),g.linear(patina,4.35,-1.54,True))
    tone=g.mix(polish,(.746,.346,.106,1),(.955,.645,.281,1))
    tone=g.mix(dark,tone,(.202,.078,.017,1))
    rough=g.add(g.linear(polish,-.101,.309),g.linear(grit,.162,-.081))
    rough=g.add(rough,g.add(g.mul(oxide,.146),g.linear(paths,.13,-.065)))
    rough=g.add(rough,g.add(g.mul(lay,.045),g.mul(cut,.075)))
    relief=g.add(g.mul(feed,.25),g.add(g.mul(grit,.32),g.mul(paths,.83)))
    relief=g.add(relief,g.add(g.mul(pull,.83),g.mul(cut,-.45)))
    g.relief(relief,.0058,.64)
    g.finish(tone,g.math('MAXIMUM',rough,.134),g.linear(dark,-.315,1.))
    return g.material


def register(silver):
    g=Finish('SG · satin silver' if silver else 'SG · light ivory')
    z,x,y=_axial(g)
    lay,feed=_lay(g,.57,True)
    pull=_arc(g,z,x,y,2.36,.093,2.06)
    drag=_arc(g,z,x,y,6.17,.155,2.35)
    frost=g.noise(.174,2.2)
    wave=g.noise(1.04,2.43,distortion=.21)
    # A silver bevel at the outside and a rubbed lip just inside the two ends.
    angle=g.math('ARCTAN2',y,x)
    sides=g.math('MINIMUM',g.add(angle,radians(.93)),g.linear(angle,-1.,radians(10.05)))
    top=g.math('MINIMUM',g.add(z,17.45),g.linear(z,-1.,-8.44))
    edge=g.math('MINIMUM',g.mul(sides,166.22),top)
    arris=g.linear(edge,-13.1,2.23,True)
    rub=g.linear(g.add(edge,g.mul(wave,.38)),-1.48,1.,True)
    halo=g.mul(rub,g.linear(drag,4.18,-1.79,True))
    g.put('Coat Roughness',g.linear(frost,.104,.083))
    g.put('Coat IOR',1.51)
    tapered=g.node('Bevel',.051,samples=6).outputs[0]
    if silver:
        # Fine silvering over the engraved brass. The ends and outer bevel have
        # been polished. The white centre scatters through its matte finish.
        grain=g.add(g.mul(pull,.74),g.mul(frost,.26))
        color=g.mix(g.linear(grain,1.25,-.125,True),(.745,.646,.483,1),(.971,.946,.893,1))
        rough=g.add(g.linear(grain,.21,.365),g.linear(halo,-.113,0.))
        rough=g.add(rough,g.add(g.mul(lay,.035),g.mul(arris,-.211)))
        metal=1.
        coat=.084
        texture=g.add(g.mul(feed,.31),g.add(g.mul(pull,.79),g.mul(frost,.68)))
        bump=g.node('Bump',.63,.0053)
    else:
        wash=g.add(g.mul(wave,.58),g.mul(frost,.42))
        color=g.mix(g.linear(wash,1.26,-.136,True),(.550,.356,.169,1),(.918,.805,.626,1))
        rough=g.linear(wash,.147,.206)
        metal=arris
        coat=g.linear(arris,-.73,.85)
        texture=g.add(g.mul(wash,.77),g.mul(frost,.34))
        bump=g.node('Bump',.57,.0065)
    color=g.mix(g.mul(halo,.174),color,(.327,.158,.037,1))
    color=g.mix(arris,color,(.935,.733,.461,1))
    g.wire(bump.inputs['Normal'],tapered)
    g.wire(bump.inputs['Height'],texture)
    g.put('Normal',bump.outputs[0])
    g.put('Coat Normal',bump.outputs[0])
    g.finish(color,g.math('MAXIMUM',rough,.12),metal,coat)
    return g.material


def fit(objects,finish):
    if finish!='original':
        objects['vernier.register'].data.materials[0]=register(finish=='silver')
    objects['vernier.carriage'].data.materials[0]=carriage()
    ring=gilt()
    for i in (-2,11):
        obj=objects['vernier.bolt'+str(i)+'.setting']
        ferrule(obj)
        obj.data.materials[0]=ring

