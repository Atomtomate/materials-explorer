"""Measure hidden fittings in a reopened workshop copy. Never start a render."""
from argparse import ArgumentParser
from collections import Counter
from hashlib import sha256
import json
from math import cos, sin, tau, atan2, hypot
from pathlib import Path
from statistics import median

import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree

from cycles_device import configure
from ..joinery import X, Y, Z
from ..frame import C
from .module import ORIGINAL, STUDY
from .valve import INLET

HERE = Path(__file__).parent


def mm(v):
    return round(1000*v, 4)


def limits(values):
    return [mm(min(values)), mm(max(values))]


class Surface:
    """One local space for all tests. Preserve the actual polygon chords."""
    def __init__(self, obj, frame, mesh=None):
        self.mesh = mesh if mesh is not None else obj.data
        matrix = frame.matrix_world.inverted() @ obj.matrix_world
        self.v = [matrix @ p.co if obj!=frame else p.co.copy() for p in self.mesh.vertices]
        self.f = [tuple(face.vertices) for face in self.mesh.polygons]
        self.finish = [self.mesh.materials[face.material_index].name for face in self.mesh.polygons]

    def tree(self, faces=None):
        return BVHTree.FromPolygons(self.v, self.f if faces is None else [self.f[i] for i in faces])

    def span(self, name):
        start = self.mesh['first_face_'+name]
        end = min((v for k,v in self.mesh.items() if k.startswith('first_face_') and v>start),
                  default=len(self.f))
        return range(start,end)

    def bodies(self, section=None, finish=None):
        indices = self.span(section) if section else range(len(self.f))
        linked = {}
        for i in indices:
            if finish and self.finish[i]!=finish:
                continue
            for v in self.f[i]:
                linked.setdefault(v,[]).append(i)
        groups = []
        while linked:
            stack = [next(iter(linked))]
            faces, verts = set(), set()
            while stack:
                v = stack.pop()
                if v not in linked:
                    continue
                verts.add(v)
                for i in linked.pop(v):
                    if i not in faces:
                        faces.add(i)
                        stack.extend(self.f[i])
            groups.append((sorted(verts),sorted(faces)))
        return groups


def hit(tree, p, d, maximum=.12):
    result=tree.ray_cast(p,d,maximum)
    if result[0] is None:
        raise ValueError(f"No contact from {p} along {d}")
    return result[0]


def cups(mounts, before, glass):
    """Measure parallel to the polar axis, over the whole common annulus."""
    tree = glass.tree()
    metal = before.tree()
    liner = mounts.tree([i for i in mounts.span("cups")
                         if mounts.finish[i]=="T0 · Graphite seal"])
    out = {}
    for pole in (-1,1):
        up = pole*Z
        rows = []
        # Interior stations avoid the horizontal edges of the gasket.
        for r in (132,135,138,141.5,145,148.5,152,155.5,158):
            gaps = [[],[]]
            for i in range(192):
                t = (i+.125)*tau/192
                p = C+.001*r*(cos(t)*X+sin(t)*Y)
                front = hit(tree,p+.432*up,-up)
                for gap,target in zip(gaps,(metal,liner)):
                    inner = hit(target,p+.323*up,up)
                    gap.append((inner-front).dot(up))
            rows.append(dict(radiusMm=r,original=limits(gaps[0]),fitted=limits(gaps[1]),
                             medianMm=[mm(median(gap)) for gap in gaps]))
        out["upper" if pole==1 else "lower"] = rows
    return dict(around=192,axis="Z",**out)


def bonnet(mounts):
    # Connected solids remain individually inspectable after batching. Check
    # the central stack, ignoring decorative pins on the outside of its body.
    stack=[]
    for verts,faces in mounts.bodies("bonnet"):
        pts=[mounts.v[i] for i in verts]
        centre=sum(pts,Vector())/len(pts)
        if hypot(centre.x,centre.y)>.001:
            continue
        lo,hi=min(p.z for p in pts),max(p.z for p in pts)
        if hi-lo<.009 or min(hypot(p.x,p.y) for p in pts)>.107:
            continue
        stack.append((lo,hi,mounts.tree(faces),mounts.finish[faces[0]]))
    stack.sort(key=lambda i:i[0])
    rows=[]
    for (a,b,first,material),(c,d,second,other) in zip(stack,stack[1:]):
        rows.append(dict(below=material,above=other,axialOverlapMm=mm(b-c),
                         crossedPairs=len(first.overlap(second))))
    return dict(joints=rows,tipHeightMm=mm(stack[-1][1]))


def ticks(bows):
    blue = bows.tree([i for i in bows.span("meridians") if bows.finish[i]=="T0 · Cobalt glaze"])
    stat = {"front":[],"inclined":[]}
    for verts,faces in bows.bodies("meridians","T0 · Gilt inlay"):
        assert len(verts)==8
        pts = [bows.v[i] for i in verts]
        mid = sum(pts,Vector())/8-C
        key = "front" if mid.length<.448 else "inclined"
        normal = -Y if key=="front" else X*sin(.803)-Y*cos(.803)
        d = (mid-normal*mid.dot(normal)).normalized()
        heights=[]
        for p in pts:
            landing=hit(blue,p+.003*d,-d,.006)
            heights.append((p-landing).dot(d))
        widths=[p.dot(normal) for p in pts]
        stat[key].append((min(heights),max(heights),round((max(widths)-min(widths))*1000,2)))
    out={}
    for k,rows in stat.items():
        out[k]=dict(count=len(rows),suspended=sum(lo>0 for lo,hi,w in rows),
                    hidden=sum(hi<0 for lo,hi,w in rows),
                    shortestEntryMm=mm(min(-lo for lo,hi,w in rows)),
                    leastRaisedMm=mm(min(hi for lo,hi,w in rows)),
                    spansMm=dict(sorted(Counter(w for lo,hi,w in rows).items())))
    return out

def gear(bows, mounts):
    groups = bows.bodies("gear")
    rails = [pair for pair in groups if len(pair[0])>500]
    pegs = [pair for pair in groups if len(pair[0])<=500]
    barrel = [faces for vertices,faces in mounts.bodies("pivots","T0 · Cast brass")
              if len(vertices)==7*48]
    assert len(rails)==len(barrel)==2
    socket = mounts.tree(barrel[0]+barrel[1])
    ends=[]
    for verts,faces in rails:
        assert len(verts)==73*9
        # The two faces with nine vertices are the actual end caps.
        caps=[bows.f[i] for i in faces if len(bows.f[i])==9]
        assert len(caps)==2
        for ring in caps:
            axis=X if bows.v[ring[0]].x>0 else -X
            depth=[]
            for j in ring:
                p=bows.v[j]
                q = hit(socket,p-.03*axis,axis,.06)
                far = hit(socket,p+.08*axis,-axis,.12)
                depth.append((p-q).dot(axis))
                assert (far-p).dot(axis)>0.
            ends.append(dict(rail=bows.finish[faces[0]],side="right" if axis.x>0 else "left",
                             insertionMm=limits(depth),vertices=len(depth)))
    trees=[bows.tree(part[1]) for part in rails]
    seated=0
    for verts,faces in pegs:
        # The peg ends lie inside the tubes. Check that the peg also crosses
        # both skins, so a detached radial spoke cannot pass by proximity.
        p=bows.tree(faces)
        seated+=all(bool(p.overlap(t)) for t in trees)
    return dict(ends=ends,pegs=len(pegs),bridged=seated)


def equator(bows,before):
    result={}
    up=(Y-.227*Z).normalized()
    for key,surface in (("original",before),("fitted",bows)):
        n=144 if key=="original" else 180
        wires=[]
        for verts,faces in surface.bodies(None if key=="original" else "equator"):
            if len(verts)!=n*9:
                continue
            pts=[surface.v[i]-C for i in verts]
            if max(abs(p.dot(X.cross(up))) for p in pts)>.010:
                continue
            wires.append((sum(p.length for p in pts)/len(pts),surface.tree(faces)))
        assert len(wires)==2,(key,len(wires))
        inner,outer = [tree for r,tree in sorted(wires)]
        steps=720
        clear=[]
        for i in range(steps):
            t=(i+.13)*tau/steps
            d=cos(t)*X+sin(t)*up
            p=hit(inner,C+.46*d,-d)
            q=hit(outer,C+.39*d,d)
            clear.append((q-p).dot(d))
        result[key]=dict(samples=steps,radialGapMm=limits(clear),
                         medianMm=mm(median(clear)),crossedPairs=len(inner.overlap(outer)))
    return result


def feed(valve,before,tube):
    def end(surface):
        # The gauge feed and the valve feed lie on opposite sides of this
        # plane. Read the actual points of their end polygons.
        return [v for v in surface.v if abs(v.x-INLET.x)<.00001 and (v-INLET).length<.0091]
    receiver=end(tube)
    assert len(receiver)==48,len(receiver)
    def measure(points):
        centre=sum(points,Vector())/len(points)
        return dict(vertices=len(points), centreMm=[mm(k) for k in centre],
                    radiusMm=limits([(p-centre).length for p in points]),
                    errorMm=mm((centre-INLET).length))
    out=dict(inlet=measure(receiver))
    for k,obj in (("original",before),("fitted",valve)):
        ring=end(obj)
        assert len(ring) in (14,20,48)
        out[k]=measure(ring)
        if len(ring)==len(receiver):
            out[k]["nearestVertexMm"]=mm(max(min((p-q).length for q in receiver) for p in ring))
        # Compare the chords between vertices, as well as the circumradius.
        def height(pts):
            ordered=sorted((p-INLET for p in pts),key=lambda p:atan2(p.z,p.y))
            planes=[(p,(q-p).cross(X)) for p,q in zip(ordered,ordered[1:]+ordered[:1])]
            for i in range(720):
                t=i*tau/720
                d=cos(t)*Y+sin(t)*Z
                yield min(p.dot(n)/d.dot(n) for p,n in planes if d.dot(n)>1.e-9)
        out[k]["edgeDifferenceMm"]=mm(max(abs(a-b) for a,b in zip(height(ring),height(receiver))))
    return out


def inspect(s):
    def native(name):
        return s.objects["T0 · "+name]
    mounts,bows,line=map(native,("Polar mounts","Meridians","Hydraulic lines"))
    for o in (mounts,bows,line):
        assert o.data==o[STUDY]
    m=Surface(mounts,mounts)
    b=Surface(bows,mounts)
    old=Surface(bows,mounts,bows[ORIGINAL])
    return dict(cups=cups(m,Surface(mounts,mounts,mounts[ORIGINAL]),
                          Surface(s.objects['Glass · Hollow crown'],mounts)),
                bonnet=bonnet(m),ticks=ticks(b),gear=gear(b,m),equator=equator(b,old),
                feed=feed(Surface(line,mounts),Surface(line,mounts,line[ORIGINAL]),
                          Surface(s.objects['Fluids · Feed'],mounts)))


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("blend",type=Path)
    parser.add_argument("dest",type=Path)
    parser.add_argument("--receipt",type=Path,default=HERE/"measurements.json")
    args=parser.parse_args()
    if args.dest.exists():
        raise FileExistsError("Choose a fresh report destination")
    expected=json.loads(args.receipt.read_text(encoding="utf-8"))["copy"]
    digest=sha256(args.blend.read_bytes()).hexdigest()
    assert digest==expected["sha256"]
    assert 'FINISHED' in bpy.ops.wm.open_mainfile(filepath=str(args.blend),use_scripts=False)
    s=bpy.context.scene
    device=configure(s,"CPU")
    bpy.context.view_layer.update()
    record=dict(blend=digest,source=sha256(Path(__file__).read_bytes()).hexdigest(),
                device=device,observed=inspect(s))
    report=record["observed"]
    assert report["gear"]["pegs"]==report["gear"]["bridged"]==35
    assert min(min(row["insertionMm"]) for row in report["gear"]["ends"])>1
    assert all(r["crossedPairs"] for r in report["bonnet"]["joints"])
    assert all(row["count"]==96 and not row["suspended"] and not row["hidden"]
               for row in report["ticks"].values())
    assert report["equator"]["fitted"]["radialGapMm"][0]>2
    for side in ("upper","lower"):
        assert all(0<min(row["fitted"]) and max(row["fitted"])<1
                   for row in report["cups"][side])
    pipe=report["feed"]["fitted"]
    if pipe["vertices"]==48:
        assert pipe["nearestVertexMm"]<.001 and pipe["edgeDifferenceMm"]<.001
    args.dest.write_text(json.dumps(record,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print("Inspected",list(record["observed"]))


if __name__=="__main__":
    main()
