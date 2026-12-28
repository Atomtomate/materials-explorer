"""An awning on the landward edge of the quay. No lamps or camera flags.

On a clear morning the sun can shine over the landing onto the sail.
The pale cloth then reflects into the shade under the work light. A dark
lining can be swapped with exactly the same geometry to test the bounce.
"""
from math import cos,sin,pi
from .quay import HEAD,A,B,Z
from .paint import finish
from .joinery import collection,Hull

# Signed quay coordinates, metres. Posts in the penultimate deep board.
FOOT=-3.288
START,END=-2.423,1.173
BOTTOM,TOP=.245,2.978


def surface(u,v):
    # Seven narrow pockets sag at the middle, tensioned along the battens.
    s=sin(7*pi*u)**2
    arc=sin(pi*v)
    x=START+(END-START)*u
    depth=FOOT-(.113*sin(pi*u)+.054*s)*arc+.012*sin(14*pi*u)*sin(2*pi*v)
    z=BOTTOM+(TOP-BOTTOM)*v-.065*sin(pi*u)*(.58+.42*cos(2*pi*v))
    return (x,depth,z)


def build(scene,palette,*,dark=False):
    col=collection(scene,'Canvas windbreak')
    m=dict(palette)
    tint=(.032,.053,.092) if dark else (.89,.817,.667)
    m['canvas']=finish('Reefed indigo' if dark else 'Bleached flax',tint,.782,
                       pattern=1.376,low=tuple(.69*x for x in tint),relief=.00023)
    m['stripe']=finish('Narrow blue tape',(.011,.058,.19),.735)
    m['band']=finish('Ochre hem',(.537,.226,.069),.559)
    h=Hull(col,m,'Windbreak cloth',HEAD,A,B,Z)
    cloth=[]
    nx,ny=7*12,32
    # Use separate faces to keep the highlights broken at each turn.
    for j in range(ny):
        for i in range(nx):
            vs=[surface((i+p)/nx,(j+q)/ny) for p,q in ((0,0),(0,1),(1,1),(1,0))]
            key=('stripe' if j in (0,1,29,30) else 'band' if j in (3,28,31) else 'canvas')
            h.mesh(key,vs,[(0,1,2,3)])
            cloth.append(key)
    obj=h.finish()
    metal=Hull(col,m,'Braces along the inner quay',HEAD,A,B,Z)
    for i in range(8):
        u=i/7
        if i in (0,7):
            x=START if i==0 else END
            end=TOP+.124
            metal.drum('iron',(x,FOOT),-.067,end,.037)
            metal.drum('brass',(x,FOOT),-.004,.071,.071,20,rt=.054)
            metal.sphere('gold',(x,FOOT,end),.047,12,6)
            for height in (BOTTOM-.051,BOTTOM+.11,TOP-.114,TOP+.051):
                metal.drum('brass',(x,FOOT),height,height+.028,.046,16)
        else:
            metal.wire('blue',[surface(u,j/ny) for j in range(ny+1)],.009,7)
    for v in (0.,1.):
        metal.wire('brass',[surface(i/nx,v) for i in range(nx+1)],.02,10)
    spars=metal.finish()
    assert len(cloth)==len(obj.data.polygons)
    return dict(face=obj.name,spars=spars.name,cloth=cloth.count('canvas'),border=cloth.count('stripe'),
                lining='indigo' if dark else 'flax',width=END-START,height=TOP-BOTTOM)
