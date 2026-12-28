"""An optional front-facing stair, using the unchanged shoal material treatment.
A positive local v runs inboard from the exposed lip. All dimensions in metres.
"""
import math
import random

import bpy

from . import module as base, shoal

P = base.PREFIX
SKEW = -1.02
STAIRS = ((8.38,.14),(7.23,.35),(6.26,.61),(5.35,.93))
ENDS = ((2.68,5.),(1.82,5.),(1.38,4.62),(.96,3.72))
BACK = (9.28,8.38,7.23,6.26)
DEPTH_BELOW = (.35,.61,.93,1.30)
STAFF = (4.20,4.614)
CUTS = ((2.68,3.18,3.81,4.35,5.), (1.82,2.38,3.04,3.75,4.59,5.),
        (1.38,2.,2.46,3.27,3.89,4.62),(.96,1.5,2.21,2.91,3.72))


def point(j,x,v=0,z=0):
    """Plan x, offset behind lip v, height z above tread, all in metres."""
    q,d=STAIRS[j]
    return (x,q+SKEW*(x-.9)+v,-d+z)


def remap(j,xyz):
    """Map original module.py garden points. Reverse face winding after this map."""
    x,y,z=xyz
    a,b=ENDS[j]
    xx=a+(x-.9)*(b-a)/4.1
    v=base.STAIRS[j][0]+base.SKEW*(x-.9)-y
    return (xx,point(j,xx,v)[1],z)


def _replace(obj,batch,materials):
    mesh=bpy.data.meshes.new(obj.name+" · Turned")
    mesh.from_pydata(batch.verts,[],batch.faces)
    for m in materials:
        mesh.materials.append(m)
    mesh.polygons.foreach_set('material_index',batch.slots)
    mesh.update()
    obj.data=mesh


def _block(batch,j,x0,x1,v0,v1,z0,z1,slot):
    # Reuse the baseline winding, then set the exact eight corners without clipping.
    start=len(batch.verts)
    batch.block(x0,x1,3.,4.,z0,z1,slot)
    for k in range(8):
        x,_,z=batch.verts[start+k]
        batch.verts[start+k]=(x,point(j,x,v0 if k%4<2 else v1)[1],z)


def _stonework(s):
    rng=random.Random(3109)
    core,slabs,rim=base._Masonry(),base._Masonry(),base._Masonry()
    obj=lambda key:s.objects[P+key]
    rock=list(obj('Limestone').data.materials)
    # Shade on a real vertical return, with the same weathered rock as the apron.
    rock.append(bpy.data.materials[P+"Shell sand"])
    for j,(q,d) in enumerate(STAIRS):
        a,b=ENDS[j]
        span=BACK[j]-q
        _block(core,j,a+.004,b-.004,.007,span-.005,-11.9,-d-.05,0)
        for left,right in zip(CUTS[j],CUTS[j][1:]):
            _block(slabs,j,left+.004,right-.004,.003,span-.003,
                   -DEPTH_BELOW[j]-.024,-d,rng.randrange(4))
            slabs.slots[-4]=4  # front, pointing toward negative X and negative Y
        for i in range(32):
            left=a+i*(b-a)/32
            _block(rim,j,left+.001,left+(b-a)/32-.001,.337,.408,-d-.017,-d+.005,0)
    _replace(obj("Stair core"),core,list(obj("Stair core").data.materials))
    _replace(obj("Limestone"),slabs,rock)
    rim.finish(obj("Limestone").users_collection[0],"Dark edge",[bpy.data.materials[P+"Tessera 0"]],.002)
    for key in ("Cobalt rim","Star rule","Shingle","Kelp"):
        mesh=obj(key).data
        for v in mesh.vertices:
            if key in ("Shingle","Kelp"):
                pocket=7*v.index//len(mesh.vertices)
                j=(0,0,0,1,1,2,3)[pocket]
            else:
                j=min(range(4),key=lambda j:abs(v.co.z+STAIRS[j][1]))
            v.co=remap(j,v.co)
            if key in ("Shingle","Kelp") and pocket==4:
                # Move the old sheltered clump along the lip, clear of the new seat.
                v.co.x-=.62
                v.co.y-=.62*SKEW
        mesh.flip_normals()
        mesh.update()
    # The shallow apron in the old layout would bury the forward lower courses.
    # Shape the rock below and just ahead of them, maintaining a dark threshold.
    mesh=obj("Sounding 11.6 m").data
    for v in mesh.vertices:
        x,y,z=v.co
        if .25<x<5.68 and 1.65<y<8.05:
            q=y-SKEW*(x-.9)
            base_depth=1.36+.055*math.sin(5.4*x+1.3*y)+.037*math.sin(8.7*y)
            bed=base_depth+max(0.,5.09-q)**2*.81
            v.co.z=min(z,-bed)
    mesh.update()
    _leaves(obj("Limestone").users_collection[0])


def _leaves(col):
    leaf=base._Masonry()
    rng=random.Random(2844)
    for j,sx,reach in ((0,3.44,1.23),(1,2.64,.96),(2,2.4,1.27),(3,1.78,1.18)):
        for k in range(7):
            x=sx+rng.uniform(-.046,.044)
            h=rng.uniform(.034,.051) if not j else rng.uniform(.066,.135)
            length=reach*rng.uniform(.57,1.03)
            phase=rng.random()*math.tau
            q=rng.uniform(.57,.74)
            for i in range(19):
                t=i/18
                v=q+.055*math.sin(9*t+phase)
                z=h*math.sin(2.94*t)-.008
                roll=math.sin(7*t+phase)
                w=.034*math.sqrt(1-.988*t)
                for side in (-1,1):
                    leaf.verts.append(point(j,x+length*t,v+side*w*math.cos(roll),
                                             z+side*w*.58*math.sin(roll)))
                if i:
                    n=len(leaf.verts)
                    leaf.faces.append((n-4,n-2,n-1,n-3))
                    leaf.slots.append(k%3)
    obj=leaf.finish(col,"Long eelgrass",[bpy.data.materials[P+"Kelp "+str(i)] for i in range(3)],0)
    obj.data.polygons.foreach_set('use_smooth',[True]*len(leaf.faces))


def apply(scene):
    """Call once on the ordinary water field. Garden and staff alignment is separate."""
    info=shoal.apply(scene,"finish")
    _stonework(scene)
    info.update(mode='turned',changedLayout=True,stairs=STAIRS,skew=SKEW,
                ends=ENDS,back=BACK,staff=STAFF,depthBelow=DEPTH_BELOW)
    return info


def build(scene,state="field"):
    info=base.build(scene,state)
    if state=="field":
        info.update(apply(scene))
    return info
