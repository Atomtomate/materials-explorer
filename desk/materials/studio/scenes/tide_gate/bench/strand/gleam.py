"""Check the first reflected buoy image through model-10's actual triangles.

Uses the same disposable CPU scene and archive as check.py. Report direct
rays to the float assembly and the silhouette of the mantle behind its glass.
"""
from collections import Counter
import json
from hashlib import sha256
from math import cos,radians
from check import (ARCHIVE,OUT,HOME,bpy,BVHTree,paths,T,View,Candidate,launch,
                   occult,port,module,Vector,KEYS)


def crosses(p,d,b):
    # Ellipsoid enclosing the faceted mantle. Propagate in a straight line
    # inside the glass here to identify possible paths, without tracing caustics.
    x,y=port.BUOYS[b]
    h=p-Vector((x,y,1.177))
    u=d.copy()
    h.z/=1.855
    u.z/=1.855
    t=-h.dot(u)/u.dot(u)
    return t>0 and (h+t*u).length<.113


def main():
    s,record=launch()
    m=module()
    c=Candidate(m,m._SIZE)
    deps=bpy.context.evaluated_depsgraph_get()
    sea=BVHTree.FromObject(s.objects[T.P+'Open tide'],deps)
    obj=s.objects['T0 · Mooring lights']
    assert obj.matrix_world.is_identity
    hull=BVHTree.FromObject(obj,deps)
    cast,_=occult.visibility(s,record)
    v=View('inlet',1024)
    flat={k:(paths.axis(a,e),cos(radians(d)/2)) for k,(a,e,d) in KEYS.items()}
    blocks={k:Counter() for k in ('before','covered','reflected')}
    bounds=[840,354,1024,537]
    spots={k:[] for k in blocks}
    for y in range(bounds[1],bounds[3]):
        for x in range(bounds[0],bounds[2]):
            d=v.aim(x+.5,y+.5)
            p,n,_,limit=sea.ray_cast(v.eye,d,40.)
            if p is None or cast(v.eye,d,limit)[0] or n.dot(d)>=0.:
                continue
            u=d-2.*n.dot(d)*n
            if u.z<=0:
                continue
            full=c.cut(v.eye,d,limit)
            _,_,_,gap=c.tree.ray_cast(p,u,16.)
            here=[]
            hit,_,index,leg=hull.ray_cast(p,u,160.)
            solar=[k for k,(axis,a) in flat.items() if u.dot(axis)>=a]
            if hit is None and not solar:
                continue
            if hit is not None:
                obj_key,_,_=cast(p,u,leg+.002)
                if obj_key!=obj.name or sea.ray_cast(p+.002*u,u,leg-.002)[0] is not None:
                    continue
                q=min(range(len(port.BUOYS)),key=lambda i:abs(port.BUOYS[i][0]-hit.x))
                mat=obj.data.materials[obj.data.polygons[index].material_index].name
                here+=['hardware','float'+str(q+1),mat]
                if mat.endswith('Flint lantern') and crosses(p,u,q):
                    here+=['mantle']
            elif (cast(p,u,700.)[0] is None and
                  sea.ray_cast(p+.002*u,u,700.)[0] is None):
                here+=solar
            if not here:
                continue
            groups=['before']
            if full:
                groups+=['covered']
            elif gap is not None and (leg is None or gap<leg):
                groups+=['reflected']
            for name in groups:
                blocks[name].update(here)
                if 'mantle' in here:
                    spots[name].append((x,y))
    result=dict(bounds=bounds,paths=blocks,archive=str(ARCHIVE),
                source=sha256((HOME/'strand.py').read_bytes()).hexdigest(),
                mantleBounds={k:[i for axis in zip(*points) for i in
                               (min(axis),max(axis))] for k,points in spots.items()})
    OUT.mkdir(exist_ok=True)
    (OUT/'gleam.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
    print(result,flush=True)


if __name__=='__main__':
    main()

