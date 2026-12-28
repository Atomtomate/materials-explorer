"""Attenuation sensitivity for the short underwater leg, with flat Snell refraction."""
from math import sqrt


def factor(g,ray,vertical,coefficients,index):
    """Correct only the optical depth on one direct segment in homogeneous water.

    This ratio is safe only where the straight ray had that much attenuation
    in the first place. Use the same non-negative extinction coefficients,
    one water exit and a fixed upward shadow ray. Never apply to camera paths.
    """
    assert index>1 and len(coefficients)==3 and min(coefficients)>=0
    op=g.op
    cos_i=op('MINIMUM',op('MAXIMUM',0.,vertical),1.)
    sin2t=op('MULTIPLY',op('SUBTRACT',1.,op('MULTIPLY',cos_i,cos_i)),1./(index*index))
    cos_t=op('SQRT',op('SUBTRACT',1.,sin2t),label='Refracted cosine')
    saved=op('MULTIPLY',ray,op('SUBTRACT',1.,op('DIVIDE',cos_i,cos_t)),label='Shorter path in water')
    # Exclude untested distances. Maximum in the four plane trial is 5.14 m.
    saved=op('MINIMUM',op('MAXIMUM',0.,saved),6.)
    c=g.add('CombineXYZ','Direct spectral loss ratio, sampled RGB')
    for j,k in enumerate(coefficients):
        g.link(op('EXPONENT',op('MULTIPLY',saved,k)),c.inputs[j])
    return g.place(c).outputs[0]


def paths(depth,sine,index):
    assert depth>0. and 0.<sine<=1. and index>1.
    return depth/sine,depth/sqrt(1.-(1.-sine*sine)/(index*index))


def apply(g,distance,down,place,stairs,skew,coefficients,index,gain,layout=None):
    """Apply the flat refraction ratio only near the four decorated treads."""
    v,o=g.vec,g.op
    vertical=v('DOT_PRODUCT',down,(0.,0.,-1.))
    ratio=factor(g,distance,vertical,coefficients,index)
    x,y,z=place
    q=o('SUBTRACT',y,o('MULTIPLY',skew,o('SUBTRACT',x,.9)))
    last=-1.
    hit=0.
    for j,(end,depth) in enumerate(stairs):
        if layout is not None:
            front,back=end,layout['back'][j]
            a,b=layout['ends'][j]
            span=o('MULTIPLY',o('GREATER_THAN',x,a),o('LESS_THAN',x,b))
            along=o('MULTIPLY',o('GREATER_THAN',q,front),o('LESS_THAN',q,back))
            strip=o('MULTIPLY',span,along)
        else:
            strip=o('MULTIPLY',o('GREATER_THAN',q,last),o('LESS_THAN',q,end))
        depth_error=o('ABSOLUTE',o('ADD',z,depth))
        # The inlaid stars stand 11 mm above stone. Leave room for
        # interpolation and the reconstruction uncertainty at grazing.
        rim=g.smooth(depth_error,.021,.014)
        hit=o('MULTIPLY_ADD',strip,rim,hit)
        last=end
    return g.mix(hit,(.81,.81,.81),v('MULTIPLY',gain,ratio),'Short leg near the engraved stone')
