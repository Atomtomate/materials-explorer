"""Curved pierced mask and narrow blind ring. Coordinates are in the viewing frame."""
from math import cos, sin, tau, radians, atan2, sqrt, hypot
from random import Random
from mathutils import Vector
from mathutils.geometry import delaunay_2d_cdt
from scenes.studies.star_glass.celestial import SIDE as X, POLE as Z
from scenes.trial.workshop import UP as Y
from scenes.trial.instrument import CENTER as O

RAD = 92.
RIM = 84.
LIP = -sqrt(RAD**2-RIM**2)
DEPTH = .64
MARGIN = .12

def front(x, y):
    return -sqrt(RAD*RAD-x*x-y*y)


def point(x, y, z):
    return O+X*x+Y*y+Z*z


def index_mask():
    """Drill locations in an orthographic layout on the rear hemisphere."""
    # The two original groups remain recognisable without an illuminated line.
    figures = [
       [(-64,23),(-52,46),(-32,33),(-21,62),(-1,46),(17,58)],
       [(-16,-19),(6,-9),(20,-20),(42,-11),(49,4),(62,-1),(56,-15)]]
    rng = Random(1229)
    holes = []
    for group in figures:
        for i,(x,y) in enumerate(group):
            holes.append((x,y,(.70,1.14,.58,.98,.69,.85,.58)[i],1 if i%2 else 0))
    for k in range(220):
        x = rng.uniform(-78,78)
        y = rng.gauss(33-x*.69,10.5) if rng.random()<.57 else rng.uniform(-79,79)
        r = .157 + .49*rng.random()**3.8
        slot = 2 if r < .37 else (1 if rng.random()<.25 else 0)
        if hypot(x,y)>78 or (-52<x<65 and abs(y-x*.36-12)<11):
            continue
        if any(hypot(u-x,v-y)<r+s+1.6 for u,v,s,_ in holes):
            continue
        holes.append((x,y,r,slot))
    return holes


def mask(p,clean=False,terminals=(),layout=None):
    """Punch a spherical sheet with circular ports parallel to the viewing axis.

    Each opening is a complete tapered wall, a short cylindrical land and a
    separate luminous plug flanged on the back of the sheet.
    """
    holes = index_mask()
    if layout:
        holes=layout(holes)
    planar, edges, loops = [], [], []
    def circle(x,y,r,n):
        k = len(planar)
        planar.extend(Vector((x+r*cos(tau*i/n),y+r*sin(tau*i/n))) for i in range(n))
        edges.extend((k+j-1 if j else k+n-1,k+j) for j in range(n))
        return list(range(k,k+n))
    rim = circle(0,0,RIM,384)
    for x,y,r,_ in holes:
        loops.append(circle(x,y,r+MARGIN,28 if r>.5 else 16))
    # Offset neighbours avoid regular light stripes. Insert a finer belt near
    # the rim where the cone angle increases rapidly.
    for j in range(1,48):
        rr=RAD*sin(j/48*1.15026)
        count=round(tau*rr/2.1)
        for i in range(count):
            angle=tau*(i+.381966*j)/count
            x,y=rr*cos(angle),rr*sin(angle)
            if rr < RIM-.37 and all((x-u)**2+(y-v)**2>(s+.44)**2 for u,v,s,_ in holes):
                planar.append(Vector((x,y)))
    coords,_,faces,orig,_,_=delaunay_2d_cdt(planar,edges,[],0,1e-5,True)
    assert len(coords)==len(planar) and all(len(source)==1 for source in orig)
    # Original indices make the emitted mesh independent of CDT vertex order.
    tags={i:j for j,loop in enumerate(loops) for i in loop}
    upper=[]
    for f in faces:
        tri=tuple(orig[i][0] for i in f)
        if tri[0] in tags and all(tags.get(k)==tags[tri[0]] for k in tri):
            continue
        upper.append(tri)
    verts=[point(x,y,front(x,y)) for x,y in planar]
    solids=list(upper)
    channels=[]
    def join(a,b,out=False):
        for j in range(len(a)):
            face=(a[j-1],a[j],b[j],b[j-1])
            solids.append(face[::-1] if out else face)
    # One bevel and land per aperture. The dish back has the same topology.
    throat={}
    for loop,(x,y,r,_) in zip(loops,holes):
        for k in loop:
            u,v=planar[k]
            throat[k]=(x+(u-x)*r/(r+MARGIN),y+(v-y)*r/(r+MARGIN))
    n=len(verts)
    verts.extend(point(x,y,front(x,y)-DEPTH) for x,y in
                 (throat.get(i,uv) for i,uv in enumerate(planar)))
    solids.extend(tuple(i+n for i in reversed(f)) for f in upper)
    join(rim,[k+n for k in rim],True)
    body=len(solids)
    for loop in loops:
        k=len(verts)
        for i in loop:
            x,y=throat[i]
            verts.append(point(x,y,front(x,y)-.18))
        land=list(range(k,len(verts)))
        join(loop,land)
        join(land,[v+n for v in loop])
    obj=p.solid('vault',verts,solids,'dome',smooth=True)
    obj.data.materials.append(p.m['steel'])
    for f in list(obj.data.polygons)[body:]:
        f.material_index=1
    obj['apertures']=len(holes)
    obj['frontFaces']=len(upper)
    if clean:
        from .receiver import polish,inlets
        polish(obj)
        inlets(p)
    # The visible end of each plug clears its aperture. Its foot is wider
    # and rests on the back land. Components share one mesh per colour.
    for tone,slot in enumerate(('port','port2','port3')):
        verts,polys=[],[]
        terminal=[]
        for index,(loop,(x,y,r,color)) in enumerate(zip(loops,holes)):
            if tone!=color:
                continue
            count=len(loop)
            initial=len(polys)
            prev=None
            for z,rad in [(-.98,r+.21),(-.625,r+.21),(-.625,r-.018),(-.39,r-.018),(-.33,r-.036)]:
                k=len(verts)
                for i in range(count):
                    u=x+rad*cos(tau*i/count)
                    v=y+rad*sin(tau*i/count)
                    verts.append(point(u,v,front(u,v)+z))
                layer=list(range(k,len(verts)))
                if prev is None:
                    polys.append(tuple(reversed(layer)))
                else:
                    for j in range(count):
                        polys.append((prev[j-1],prev[j],layer[j],layer[j-1]))
                prev=layer
            polys.append(tuple(layer))
            if clean and ((index<13 and index!=2) or index in terminals):
                terminal.extend(range(initial,len(polys)))
        obj=p.solid('ports'+str(tone),verts,polys,slot,smooth=True)
        if terminal:
            obj.data.materials.append(p.m['inlet'])
            for j in terminal:
                obj.data.polygons[j].material_index=1
    return holes


def rim(p):
    p.band('hem',Z,[(83.2,LIP-.95),(83.5,LIP-1.6),(85.86,LIP-1.6),
                    (86.1,LIP-1.3),(86.1,LIP+4.4),(85.8,LIP+4.7),
                    (84.2,LIP+4.7),(83.87,LIP+4.45),(83.87,LIP-.49)],
           'bronze',steps=360)
    p.ring('horizon',O+Z*(LIP+4.45),Z,84.6,.59,'satin',360)
    # An indirect blue return. The lamp belongs to the recess, is smaller
    # than the lip and sits behind it. The room rig is never altered.
    p.band('strip',Z,[(82.7,LIP+1.7),(83.92,LIP+1.7),(83.92,LIP+4.11),
                      (82.7,LIP+4.11),(82.2,LIP+3.75),(82.2,LIP+2.01)],
           'scatter',steps=360)
    p.band('blind',Z,[(80.65,LIP+4.13),(84.1,LIP+4.13),(84.1,LIP+4.65),
                      (81.05,LIP+4.65),(80.65,LIP+4.48)],'deep',steps=360)


def pads(p,shell):
    """Conformal rear beds cut directly from the inside of the crystal."""
    data=shell.data
    split=len(data.vertices)//2
    for j,angle in enumerate((90,210,330)):
        a=radians(angle)
        normal=(cos(a)*X+sin(a)*Y)*.606-Z*sqrt(1-.606**2)
        target=O+normal*102
        found=[]
        # The source mesh stores its own points directly in Studio's frame.
        for f in data.polygons[len(data.polygons)//2:]:
            if (f.center-target).length < 5.3 and len(f.vertices)==4:
                found.append(tuple(f.vertices))
        ids=sorted({i for face in found for i in face})
        assert ids and min(ids)>=split
        remap={k:i for i,k in enumerate(ids)}
        rear=[data.vertices[k].co.copy() for k in ids]
        # Turn an annulus of facets into a bearing with the precise rear
        # footprint and a flanged inner surface on the back of the bowl.
        toe=[]
        for v in rear:
            x,y=(v-O).dot(X),(v-O).dot(Y)
            toe.append(point(x,y,front(x,y)-.56))
        k=len(ids)
        back=[tuple(remap[i] for i in reversed(f)) for f in found]
        bed=[tuple(k+i for i in reversed(f)) for f in back]
        edges={(f[j-1],i) for f in back for j,i in enumerate(f)}
        skin=sorted((b,a,a+k,b+k) for a,b in edges if (b,a) not in edges)
        obj=p.solid('bed'+str(j),rear+toe,back+bed+skin,'cup')
        obj['matched']=k
