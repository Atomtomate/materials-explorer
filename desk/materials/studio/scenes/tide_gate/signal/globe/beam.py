"""Directional fluence reaching the gem. No RGB lamp, wavelength conversion or power fit."""
from collections import Counter
import math
from mathutils import Vector
import numpy as np

from . import trace, uv

EDGE_V = -.520
WIDTH = .32


def beam(all_parts,stone,direction,n,blade,save=None):
    """Emit a uniform square bundle of parallel optical test rays in local metres.

    The opaque blade stands outside the globe in the V = -520 mm plane.
    Its upper edge is at Z=0 and its sides extend to U=±250 mm.
    Use direct geometry intersections, with the same blade for both angles.
    """
    d = Vector(direction).normalized()
    right = Vector((d.y,-d.x,0)).normalized()
    up = right.cross(d).normalized()
    step = WIDTH/n
    n0 = 0
    shaded = Counter()
    hits = Counter()
    power = Counter()
    glass = Counter()
    count = Counter()
    angles, paths = [], []
    pictures = np.zeros((3,n,n),dtype='float32') if save else None
    # A second physical test slides the blade to the height of the chief
    # ray aimed at the centre, without changing its orientation or width.
    correction = d.z*EDGE_V/d.y if blade else 0.
    catch = Counter()
    for j in range(n):
        base = up*((n/2-j-.5)*step)-d
        for i in range(n):
            start = base+right*((i+.5-n/2)*step)
            if stone.first(start,d):
                n0 += 1
            q = all_parts.through(start,d,uv.CROWN)
            if not q.hit or q.hit.obj!=trace.ROSE:
                if q.hit:
                    count[q.hit.obj]+=1
                continue
            assert q.exit and q.exit.obj==trace.SHELL
            assert q.entry.mat in ('Glass · Window','Glass · Crown')
            filmed = q.entry.mat=='Glass · Window'
            c0 = abs(q.entry.n.dot(d))
            c1 = abs(q.exit.n.dot(q.dirGlass))
            path = (q.exit.p-q.entry.p).length
            a = q.dirGlass.cross(q.entry.n)
            b = q.dirGlass.cross(q.exit.n)
            aligned = 1. if min(a.length,b.length)<1.e-6 else a.normalized().dot(b.normalized())**2
            c = 'top' if q.hit.p.z>0 else 'base'
            if q.hit.mat.endswith('Table'):
                glass['rearHits']+=1
            glass['filmed' if filmed else 'bare']+=1
            hits[c]+=1
            angles.append(math.degrees(math.acos(min(1.,c0))))
            paths.append(path*1000)
            blocked = adjusted = False
            if blade:
                v = (EDGE_V-start.y)/d.y
                x,_,z = start+d*v
                blocked = 0<v<(q.entry.p-start).length and abs(x)<.25 and -.27<=z<0
                adjusted = (0<v<(q.entry.p-start).length and abs(x)<.25
                            and correction-.27<=z<correction)
                if blocked:
                    shaded[c]+=1
            for key,film in uv.SCENARIOS.items():
                t = uv.wall(c0,c1,path,film if filmed else None,aligned)
                power[key+'_'+c] += t
                if not blocked:
                    power[key+'_'+c+'_blade'] += t
                if key=='design':
                    quadrant=c+('Left' if q.hit.p.x<0 else 'Right')
                    catch[quadrant+'_open']+=t
                    if not blocked:
                        catch[quadrant+'_blade']+=t
                    if not adjusted:
                        catch[quadrant+'_raised']+=t
                    if save:
                        pictures[0,j,i] = t
                        pictures[1,j,i] = 0. if blocked else t
                        pictures[2,j,i] = 0. if adjusted else t
    assert n0 and hits['top'] and hits['base']
    if save:
        assert not pictures[0,0].any() and not pictures[0,-1].any()
        assert not pictures[0,:,0].any() and not pictures[0,:,-1].any()
        np.save(save,pictures)
    stats={}
    area=1e6*step**2
    for key in uv.SCENARIOS:
        a,b = (power[key+'_'+c] for c in ('top','base'))
        row = dict(topAreaMM2=a*area,baseAreaMM2=b*area,
                   forwardPerHit=(a+b)/sum(hits.values()),vsBareJewel=(a+b)/n0)
        if blade:
            s,t = (power[key+'_'+c+'_blade'] for c in ('top','base'))
            row.update(bladeTopAreaMM2=s*area,bladeBaseAreaMM2=t*area,
                       fractionTop=s/a,fractionBase=t/b)
        stats[key]=row
    sectors={}
    if blade:
        for quadrant in ('topLeft','topRight','baseLeft','baseRight'):
            sectors[quadrant]={test:area*catch[quadrant+'_'+test] for test in ('open','blade','raised')}
        for half in ('top','base'):
            stats['design']['aligned'+half.title()]=sum(
                sectors[half+k]['raised'] for k in ('Left','Right'))/stats['design'][half+'AreaMM2']
    return dict(pitchMm=step*1000,bundle=n,localTravel=list(d),mmExtent=WIDTH*1000,
                edgeCorrectionMm=correction*1000,quadrantMM2=sectors,
                bareJewelAreaMM2=n0*area,incidentHits=hits,bladeStops=shaded,
                wall=glass,otherFirstHits=count,
                incidenceDeg=[min(angles),max(angles)],pathMm=[min(paths),max(paths)],
                response=stats)


def inspect(s,parts,dest,grids=(144,288)):
    """Simulated monochromatic test. Site directions do not imply any UV irradiance."""
    from importlib import import_module
    from . import rig
    uv.check()
    keys = import_module('t5_hatch3.vault').KEY
    stone = trace.Tree(s,(trace.ROSE,))
    ref = s.objects[trace.ROSE].matrix_world.inverted().to_3x3()
    bundle = {'normal':(0,1,0),'tilt':(0,math.cos(math.radians(6)),-math.sin(math.radians(6)))}
    for key in ('dawn','day'):
        az,el = map(math.radians,keys[key][:2])
        bundle[key] = ref @ -Vector((math.sin(az)*math.cos(el),math.cos(az)*math.cos(el),math.sin(el)))
    evidence = {'data':uv.results(),'blade':dict(v=EDGE_V,u=[-.25,.25],z=[-.27,0.])}
    for label,d in bundle.items():
        rows=[]
        for n in grids:
            target = dest/(label+'.npy') if n==grids[-1] else None
            row = beam(parts,stone,d,n,label in ('normal','tilt'),target)
            print(label,n,row['wall'],row['response']['design'],flush=True)
            rows.append(row)
        evidence[label]=rows
    return evidence
