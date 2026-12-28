"""An opt-in formed neutral crown over each opal panel. No lamp changes."""
from math import cos,pi,radians,sin
import bpy
from . import module as m, collar

ABSORPTION=1550.   # m^-1, neutral design glass
INDEX=1.47
POLISH=.11
ANGLE=50.
BACK=2.85


def section(a,q,relief=True):
    """Radial thickness (mm) of a moulded filter. q spans the two seats."""
    t=max(0.,min(1.,(q-.55)/.45))
    shoulder=1.46*t*t*(3-2*t)
    bulge=.40*max(0.,1-(a/23.)**2-((q-.41)/.54)**2)**2
    # Matched shallow oval recesses, symmetric about the centre. Both sizes
    # share the same tooling layout, a third of the way up the span.
    seat=max(0.,1-((abs(a)-18.)/7.5)**2-((q-1/3)/.047)**2)**2 if relief else 0.
    return (.315+shoulder+bulge)*(1-.78*seat)


def envelope(parts,spec,mat,profile=section,nu=80,nz=96):
    label,x,v,R,_,lo,hi,*_=spec
    verts,faces=[],[]
    def index(i,j,k):
        return (i*(nz+1)+j)*2+k
    for i in range(nu+1):
        a=ANGLE*(2*i/nu-1)
        theta=radians(a)
        # Gently scallop the polished bottom edge and uncover the rolled heel.
        lower=lo+9.+2.55*cos(pi*a/ANGLE)
        for j in range(nz+1):
            z=lower+(hi-1-lower)*j/nz
            thickness=profile(a,(z-lo)/(hi-lo))
            assert .04<thickness<1.90
            for radius in (R+BACK-thickness,R+BACK):
                verts.append((x+radius*sin(theta),v+radius*cos(theta),z))
            if i>0 and j>0:
                for k in (0,1):
                    face=(index(i-1,j-1,k),index(i,j-1,k),index(i,j,k),index(i-1,j,k))
                    faces.append(face if not k else face[::-1])
    for i in range(nu):
        for j in (0,nz):
            face=(index(i,j,0),index(i+1,j,0),index(i+1,j,1),index(i,j,1))
            faces.append(face if j else face[::-1])
    for j in range(nz):
        for i in (0,nu):
            face=(index(i,j,0),index(i,j,1),index(i,j+1,1),index(i,j+1,0))
            faces.append(face if i else face[::-1])
    obj=parts.mesh(label+" crown",verts,faces,mat,True)
    obj.data.set_sharp_from_angle(angle=.65)
    return obj


def catches(parts,spec):
    """Four short retaining straps from the lip of the insert to the carrier beads."""
    label,x,v,R,_,lo,hi,*_=spec
    gilt=bpy.data.materials[m.PREFIX+'Burnished edges']
    verts,faces=[],[]
    # Follow the back radius. Turn behind the end bead outside the opal panel.
    path=[(47.,2.83),(48.,2.83),(49.,2.83),(50.,2.83),(51.,2.83),
          (52.5,2.83),(52.5,4.05),(51.2,4.05),(51.2,3.21),(47.,3.21)]
    for sign in (-1,1):
        for z in (lo+17,hi-17):
            start=len(verts)
            footprint=path if sign>0 else path[::-1]
            for h in (z-3,z+3):
                for a,d in footprint:
                    u=sign*radians(a)
                    verts.append((x+(R+d)*sin(u),v+(R+d)*cos(u),h))
            n=len(footprint)
            faces.extend((tuple(reversed(range(start,start+n))),tuple(range(start+n,start+2*n))))
            faces.extend((start+i,start+(i+1)%n,start+(i+1)%n+n,start+i+n) for i in range(n))
    parts.mesh(label+' catches',verts,faces,gilt,bevel=.075)


def fit(scene):
    parts=m._Parts(scene,"Pressed crowns")
    mat=m._glass('Pressed neutral glass',INDEX,(ABSORPTION,)*3,POLISH)
    for spec in m.COLUMNS:
        collar.seat(parts,spec)
        envelope(parts,spec,mat)
        catches(parts,spec)
    return dict(name="Pressed crown",absorption_m=ABSORPTION,index=INDEX,polish=POLISH,
                roll_mm=1.32,back_mm=BACK,halfAngle_deg=ANGLE,relief=True)


def build(scene,state="field"):
    from . import candidate
    rec=candidate.build(scene,state)
    other=len(scene.objects)-rec['objects']
    rec['fitting']=fit(scene)
    rec['objects']=len(scene.objects)-other
    return rec
