"""Two dished light wells. A rolled margin breaks up the reflected edge."""
import numpy as np
from .folds import SOURCE

# Amplitude, start of the outer roll in mm, rate, fold count, phase, pitch.
# A small asymmetric pitch keeps the light away from the lower rim.
PROFILE=(
    (1.31,1.295,.111,5,-.30,-.04,.020),
    (1.08,1.64,.077,6,-.012,.003,.035),
)
TURN=2.40


def section(r,phi,i):
    strength,start,falloff,n,phase,xs,ys=PROFILE[i]
    base=-2.80+.0756*r**2-.00204*r**4
    a=phi+phase+(.021*i-.018)*r
    h=(.024+.016*r)*r
    env=1.+.205*np.cos(2*a+.72)-.092*np.sin(a-.31)
    cut=falloff*np.maximum(0.,r-start)**2
    pleat=np.cos(n*a)-.155*np.cos(2*n*a)+.245*np.cos(n//2*a+.16)
    inner=strength*h*env*pleat
    t=np.clip((r-TURN+.34)/.61,0.,1.)
    blend=t*t*(3.-2*t)
    rolled=.026*np.cos(17*a+.31)*np.sin(2.94*r)+.032*np.sin((r-TURN)*7.29)
    tilt=r*(xs*np.cos(phi)+ys*np.sin(phi))
    return base-cut+tilt+(1.-blend*.55)*inner+blend*rolled


def reflector(p,q,i,radius,slot):
    """The same closed foil. Gild only the outer land on its working side."""
    from library.trial.window import Finish
    from . import flute
    from .vault import X,Y
    foil=flute.reflector(p,q,i,radius,slot,surface=section)
    metal=Finish('Glass · edge of return '+str(i))
    polish=metal.linear(metal.grain((.48,.21,.56),2,.33),.069,.128)
    hue=(.916,.676,.369,1.) if not i else (.934,.581,.217,1.)
    metal.finish(hue,polish,1.)
    foil.data.materials.append(metal.material)
    for face in foil.data.polygons:
        if face.index%2 or face.index>=2*288*25:
            continue
        d=face.center-q
        if d.dot(X)**2+d.dot(Y)**2>TURN**2:
            face.material_index=1



def finish_pair(p,old):
    """Shade the far collet and expose the wire through the fine indices.

    The seating lands, limbs, clips and the transit positions stay where
    they were. Only the materials of these new instance meshes change.
    """
    from library.trial.window import Finish
    from .materials import marble
    metal=Finish('Glass · blued seat in the shade')
    grain=metal.grain((.56,.33,.79),2.1,.38)
    metal.finish((.069,.117,.156,1.),metal.linear(grain,.106,.152),1.)
    # The held 17-sided radial profile has two tiny polished lands. Retain
    # their original gold on the outer roll and on the inner seating step.
    for j in range(4):
        seat=old[f'stars.reticle0.{j}']
        mesh=seat.data
        assert mesh.users==1 and len(mesh.materials)==1
        assert (len(mesh.polygons)-2)%17==0
        mesh.materials.append(metal.material)
        for f in mesh.polygons[:-2]:
            if f.index%17 not in (6,11):
                f.material_index=1
    # Every first and third bead in a group is clear. Light comes through
    # its actual short window in the continuous lead inside the sphere.
    clear=marble('index over the wire',(.354,.806,1.),.389,.031)
    pieces={o.get('pieceId'):o for o in p.root.children_recursive}
    for j in range(1,26):
        if j%5 in (1,3):
            piece=pieces['stars.minute'+str(j)]
            assert piece.data.users==1
            piece.data.materials[0]=clear
            piece['slotId']='clear-index'
        if j%5==0:
            piece=pieces['stars.minute'+str(j)]
            assert piece.data.users==1
            piece.data.materials[0]=sleeve(piece.data,j)
            piece['slotId']='lit-bore'


def sleeve(mesh,station):
    """Make the wall near the wire luminous. Leave the outside mostly clear."""
    from library.trial.window import Finish
    # The sleeve is turned directly in the local coordinates of this mesh.
    # Rings 40 and 41 are the opposite ends of the straight 0.730 mm bore.
    def centre(i):
        a,b=[mesh.vertices[i*72+k].co for k in (0,36)]
        assert abs((a-b).length-.73)<.00015
        return (a+b)*.5
    a,b=centre(40),centre(41)
    assert abs((a-b).length-1.66)<.00015
    g=Finish('Glass · amber bore '+str(station))
    d=g.vector('SUBTRACT',g.object,tuple((a+b)*.5))
    radial=g.vector('CROSS_PRODUCT',d,tuple((a-b).normalized()))
    dist=g.node('VectorMath',radial,operation='LENGTH').outputs['Value']
    # Approximation of diminishing excitation as the wire gets farther
    # away. This profile belongs to the actual bore and follows the part.
    k=g.linear(dist,-1./.49,1.+.365/.49,True)
    intensity=g.add(.051,g.mul(1.34,g.mul(k,k)))
    glass=g.node('BsdfGlass',(1.,1.,1.,1.),.048,1.485)
    glass.distribution='MULTI_GGX'
    source=g.node('Emission',(1.,.616,.197,1.),intensity)
    dye=g.node('VolumeAbsorption',(1.,.645,.199,1.),.928)
    g.wire(g.out.inputs['Surface'],glass.outputs[0])
    g.wire(g.out.inputs['Volume'],g.node('AddShader',source.outputs[0],dye.outputs[0]).outputs[0])
    return g.material
