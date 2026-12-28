"""Stretch the fine direction of polishing along each curved tube.

The old curve profile supplies a UV pair for each side quad. U runs
with spline sample number, V follows the circular profile. Reconstruct
a circular coordinate across V=0. Interpolate U back into centreline mm.
"""
import numpy as np
from math import tau
from .engraving import Layer
from scenes.studies.reading_lamp.surfaces import _distance


def length(g,uv,axis):
    path=np.array([v.co.xyz for v in axis.data.splines[0].points])
    lengths=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    n=len(lengths)-1
    snaps=[0,n]
    # Chord-length interpolation with a 0.045 mm error bound at all
    # centreline nodes. Extra knots occur at transitions in sampling.
    def split(i,j):
        run=np.linspace(lengths[i],lengths[j],j-i+1)
        err=np.abs(lengths[i:j+1]-run)
        if err.max()>.045:
            k=i+int(err.argmax())
            snaps.append(k)
            split(i,k)
            split(k,j)
    split(0,n)
    snaps.sort()
    u=g.mul(g.dot(uv,(1,0,0)),n)
    last=0
    span=None
    for i,j in zip(snaps,snaps[1:]):
        slope=(lengths[j]-lengths[i])/(j-i)
        if not i:
            span=g.mul(u,float(slope))
        else:
            past=g.math('MAXIMUM',g.add(u,-i),0)
            span=g.add(span,g.mul(past,float(slope-last)))
        last=slope
    return span,float(lengths[-1])


def pull(obj,gland):
    g=Layer(obj.active_material,'Longitudinal polish · '+obj['partId'])
    uv=g.node('UVMap',uv_map='UVMap').outputs[0]
    tangent=g.node('Tangent',direction_type='UV_MAP',uv_map='UVMap').outputs[0]
    radius=obj.data.bevel_depth
    distance,total=length(g,uv,obj)
    a=g.mul(g.dot(uv,(0,1,0)),tau)
    c,s=g.mul(g.cos(a),radius),g.mul(g.math('SINE',a),radius)
    # Finite strokes follow the length of the draw. Build
    # these in a circular domain so no axial seam appears in the texture.
    domain=g.node('CombineXYZ',c,s,g.mul(distance,.04)).outputs[0]
    lathe=g.noise(.122,1.56,domain,.031)
    cut=g.noise(.375,1.7,domain,.038)
    cloth=g.grain((1.69,1.53,1.74),2.6,.24)
    smear=g.noise(.271,2.4)
    tooth=g.cut(g.add(g.mul(cloth,.31),lathe),.812,8.6)
    grain=g.add(g.mul(cut,.53),g.mul(lathe,.41))
    # Material near the return is protected by the shoulder. Keep all
    # transitions part-local, including the lip on the diagonal neck.
    neck=obj['partId']=='neck'
    if neck:
        left,right=4.60,total-.6
    else:
        left=1.
        # The shaft is upright over both insertions.
        right=total-(258-270-min(v.co.z for v in gland.data.vertices))
    end=g.math('MAXIMUM',_distance(g,distance,left,1.54),_distance(g,distance,right,1.83))
    pocket=g.mul(end,g.linear(g.add(smear,g.mul(cloth,.65)),1.54,-.54,True))
    # Burnish the exposed surface selectively. The long streak across the
    # inside curve is a reflection caused by curvature, never a colour mask.
    dark=g.mix(.35,g.source('Base Color'),(.642,.364,.13,1))
    g.put('Base Color',g.mix(g.mul(pocket,.78),dark,(.124,.043,.012,1)))
    scatter=g.add(g.linear(grain,.168,-.054),g.add(g.mul(tooth,.096),g.mul(pocket,.174)))
    g.put('Roughness',g.linear(g.add(g.source('Roughness'),scatter),1,.018,True))
    g.put('Metallic',g.linear(g.add(g.source('Metallic'),g.mul(pocket,-.54)),1,0,True))
    g.put('Tangent',tangent)
    g.put('Anisotropic',g.linear(pocket,-.29,.49))
    g.put('Anisotropic Rotation',.25)
    g.put('Coat Roughness',g.linear(g.add(g.source('Coat Roughness'),g.mul(scatter,.5)),1,.018,True))
    g.put('Coat Weight',g.linear(pocket,-.157,.32))
    for k,height in [('Normal',.022),('Coat Normal',.008)]:
        chip=g.node('Bump',.54,height)
        g.wire(chip.inputs['Normal'],g.source(k))
        g.wire(chip.inputs['Height'],g.add(grain,g.add(g.mul(pocket,.29),g.mul(tooth,-.62))))
        g.put(k,chip.outputs[0])
    obj.material_slots[0].material=g.material


def apply(parts):
    for key in ('stem.crank','neck'):
        pull(parts[key],parts['stem.gland'])


def cast(parts,satin=True):
    """Soft cross polish on the short casting only. This trial changes
    metal and scatter across the complete part, without shading the bend
    from a chosen camera or colouring individual reflections.
    """
    slot=parts['stem.crank'].material_slots[0]
    h=Layer(slot.material,'Offset · satin casting')
    low=h.noise(4.29,1.9)
    mottle=h.noise(.421,2.4)
    seed=h.add(h.mul(low,.62),h.mul(mottle,.36))
    gold=h.mix(seed,(.473,.321,.124,1),(.792,.646,.348,1))
    if not satin:
        # Keep the metallic surface and grain. A much smaller increase
        # in roughness protects the difference between polished and dark
        # areas alongside the thin lacquer at the inside of the casting.
        h.put('Base Color',h.mix(.43,h.source('Base Color'),gold))
        h.put('Roughness',h.linear(h.add(h.source('Roughness'),h.mul(seed,.031)),1,.018,True))
        h.put('Coat Roughness',h.linear(h.source('Coat Roughness'),1,.021,True))
        slot.material=h.material
        return
    h.put('Base Color',h.mix(.61,h.source('Base Color'),gold))
    h.put('Metallic',h.linear(h.source('Metallic'),.91,0,True))
    h.put('Roughness',h.linear(h.add(h.source('Roughness'),h.mul(seed,.094)),1,.055,True))
    h.put('Coat Roughness',h.linear(h.source('Coat Roughness'),1,.055,True))
    h.put('Anisotropic',h.mul(h.source('Anisotropic'),.81))
    slot.material=h.material
