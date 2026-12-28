"""Mechanical finishing trials in local millimetres. Original parents and part keys survive."""
from math import tau,pi,radians,sin,cos
import bpy
import numpy as np


def coordinates(data):
    vertices=np.empty((len(data.vertices),3),dtype='f')
    data.vertices.foreach_get('co',vertices.ravel())
    return vertices


def mesh(part,positions,faces,stock,indices=None,sharp=32):
    data=bpy.data.meshes.new('Lamp · '+part['partId'])
    data.from_pydata(positions,[],faces)
    data.update()
    assert not data.validate(), part.name
    for m in stock:
        data.materials.append(m)
    if indices is not None:
        data.polygons.foreach_set('material_index',np.asarray(indices,dtype='i'))
    data.polygons.foreach_set('use_smooth',np.ones(len(data.polygons),dtype=bool))
    data.set_sharp_from_angle(angle=radians(sharp))
    data.update()
    part.data=data
    return data


# lower face, upper face, bore, root, depth, teeth per turn, repeat over the usable width
SLEEVES={'socket.ring':(45.72,50.55,11.76,12.23,.34,56,2),
         'pivot.nut':(11.55,15,4,9.48,.48,52,1.5),
         'balance.lock':(-22,-18,3.5,6.15,.38,36,2)}


def sleeve(part,bright,crossed=True,lap=False):
    """Two diagonal tool passes. The diamond tips are truncated and eased.
    The retaining lips are a little lower than the crests. Intersections of
    the two cuts, rows and lands all fall on the same angular grid.
    """
    lo,hi,bore,floor,depth,count,repeat=SLEEVES[part['partId']]
    around=24
    n=count*around
    steps=round(repeat*around)
    z=(hi+lo)/2
    x=np.arange(n)/around
    a=x*tau/count
    c,s=np.cos(a),np.sin(a)
    rows=[]
    def row(height,radius,slot=1):
        rows.append((height,floor+radius,slot))
    # Circular lands and small rolled shoulders. Keep the existing bore
    # completely straight. Both axial contact planes retain full support.
    top=depth*.64
    ends=[(0,-.19,1),(.025,-.054,1),(.058,.034,1),(.142,top,1),
          (.196,top+.018,1),(.236,top-.004,1),(.272,top-.046,1),(.304,.008,0),
          (.323,-.047,0),(.392,-.047,0),(.419,-.027,0)]
    for h,r,k in ends:
        row(lo+h,r,k)
    def flank(v):
        # C1 runout at the bottom, straight flanks and a lapped plateau.
        return 2*np.abs((v+.5)%1-.5)
    for j in range(steps+1):
        t=(j-steps*.5)/around
        d=np.minimum(flank(x+t),flank(x-t)) if crossed else flank(x)
        # Truncate both the tooth and the gullet, easing the last few hundredths.
        cut=np.interp(d,[0,1/12,2/12,8/12,9/12,10/12,1],
                        [0,.042,.15,.872,.959,.993,1])
        if lap:
            cut=np.interp(d,np.arange(13)/12,
                [0,.047,.146,.271,.42,.569,.714,.835,.925,.976,.996,1,1])
        cap=min(1,min(j,steps-j)/2+.13)
        h=lo+.485+(hi-lo-.970)*j/steps
        row(h,depth*cap*cut,0)
    for i,(h,r,_) in enumerate(reversed(ends)):
        row(hi-h,r,ends[max(0,len(ends)-2-i)][2])
    rows.extend(((hi,bore,0),(lo,bore,0)))
    verts=np.concatenate([np.stack([r*c,r*s,np.full(n,h)],axis=1) for h,r,k in rows])
    ix=np.arange(n*len(rows)).reshape(-1,n)
    jx=np.roll(ix,-1,axis=1)
    faces=np.stack([ix,jx,np.roll(jx,-1,axis=0),np.roll(ix,-1,axis=0)],axis=-1).reshape(-1,4)
    indices=np.repeat([k for h,r,k in rows],n)
    data=mesh(part,verts.tolist(),faces.tolist(),[part.active_material,bright],indices,63 if lap else 42)
    return data


def grip(parts,crossed=True):
    bright=parts['pivot.welt'].active_material
    for key in SLEEVES:
        sleeve(parts[key],bright,crossed)


def mixed(parts):
    """Distinguish a retaining ring, a preload control and a locking nut."""
    from .engraving import Layer
    old=parts['pivot.welt'].active_material
    g=Layer(old,'Satin clutch surround')
    g.put('Base Color',g.mix(.40,g.source('Base Color'),(.343,.153,.045,1)))
    g.put('Roughness',g.linear(g.source('Roughness'),1,.072,True))
    g.fixed('Coat Weight',.083)
    parts['pivot.welt'].material_slots[0].material=g.material
    for key in SLEEVES:
        cross=key!='socket.ring'
        sleeve(parts[key],g.material if cross else old,cross,cross)


def crank(parts):
    """Two tangent bends between the collar and gland. Provide a straight
    lead at both ends so the 13.8 mm tube does not break the gland wall."""
    from math import atan
    part=parts['stem.crank']
    curve=part.data=part.data.copy()
    path,=curve.splines
    count=len(path.points)
    assert count==121 and abs(curve.bevel_depth-6.9)<1e-5
    start,end,dz=.78,24.70,20
    height=end-start
    radius=(height**2+dz**2)/(4*dz)
    turn=2*atan(dz/height)
    points=[(0,start*i/2,0,1) for i in range(3)]
    for i in range(1,55):
        a=i*turn/54
        points.append((0,start+radius*sin(a),radius*(cos(a)-1),1))
    for i in range(53,-1,-1):
        a=i*turn/54
        points.append((0,end-radius*sin(a),-dz+radius*(1-cos(a)),1))
    points.extend((0,end+(39-end)*i/10,-dz,1) for i in range(1,11))
    assert len(points)==count
    for k,point in zip(path.points,points):
        k.co=point
    curve.bevel_resolution=32  # 68 sides across the tube in Blender 5.2
    curve.update_tag()


def swage(parts,amplitude=.126):
    """Press a bead above the band. Carry the shoulder on both sides
    with the same offset profile so the spun sheet retains its gauge."""
    p=parts['shade']
    data=p.data
    n=576
    assert len(data.vertices)%n==0
    v=np.empty((len(data.vertices),3),dtype='f')
    data.vertices.foreach_get('co',v.ravel())
    v=v.reshape(-1,n,3)
    m=np.empty(len(data.polygons),dtype='i')
    data.polygons.foreach_get('material_index',m)
    m=m.reshape(-1,n)
    lo,=np.where(np.isclose(v[:,0,2],2.35))[0]
    hi,=np.where(np.isclose(v[:,0,2],1.84))[0]
    assert abs(v[lo+1,0,2]-4)<1e-4 and hi>lo+3
    unit=np.array([np.cos(tau*np.arange(n)/n),np.sin(tau*np.arange(n)/n),np.zeros(n)]).T
    dr=v[lo+1,0,2]-v[lo,0,2]
    dh=v[lo,0,0]-v[lo+1,0,0]
    normal=(unit*dr+(0,0,dh))/np.hypot(dr,dh)
    sections,surfaces=[],[]
    for i in range(len(v)):
        if i not in (lo,hi-1):
            sections.append(v[i])
            surfaces.append(m[i])
            continue
        for j in range(24):
            t=j/24
            u=t*(1-t)
            arc=16*u*u
            sections.append((1-t)*v[i]+t*v[i+1]+amplitude*arc*normal)
            surfaces.append(m[i])
    ix=np.arange(n*len(sections)).reshape(-1,n)
    jx=np.roll(ix,-1,axis=1)
    faces=np.stack([ix,jx,np.roll(jx,-1,axis=0),np.roll(ix,-1,axis=0)],axis=-1).reshape(-1,4)
    mesh(p,np.vstack(sections).tolist(),faces.tolist(),list(data.materials),
         np.ravel(surfaces),37)
