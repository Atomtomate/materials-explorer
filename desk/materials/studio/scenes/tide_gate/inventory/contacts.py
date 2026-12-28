"""Inspect the actual front of each casting and the relief on its chart."""
from math import hypot

from mathutils import Vector
from mathutils.bvhtree import BVHTree

from .pedestal import STARS
from ..joinery import Y


def points(mesh):
    # Batch names hide the individual small solids. Follow connected edges
    # within each finish to distinguish wire, pressed stars and headed studs.
    gold = mesh.materials.find("T0 · Burnished edges")
    chart = mesh.materials.find("T0 · Gilt inlay")
    blue = mesh.materials.find("T0 · Cobalt glaze")
    v = [p.co.copy() for p in mesh.vertices]
    shell = BVHTree.FromPolygons(v, [tuple(p.vertices) for p in mesh.polygons
                                      if p.material_index==blue])
    graph, finish = {}, {}
    for p in mesh.polygons:
        if p.material_index not in (chart,gold):
            continue
        i = p.vertices[0]
        if v[i].y>-.09 or v[i].z>1.49 or v[i].z<1.28:
            continue
        for a,b in p.edge_keys:
            graph.setdefault(a,set()).add(b)
            graph.setdefault(b,set()).add(a)
            finish[a] = finish[b] = p.material_index
    assert min(blue, chart, gold) >= 0
    gaps, relief, sections = [], [], []
    while graph:
        a = next(iter(graph))
        nodes, stack = set(), [a]
        while stack:
            i = stack.pop()
            if i in graph:
                nodes.add(i)
                stack.extend(graph.pop(i))
        if not nodes:
            continue
        pts = [v[i] for i in sorted(nodes)]
        middle = sum(pts,Vector())/len(pts)
        if finish[a]==gold and min(hypot(middle.x-u,middle.z-z) for u,z in STARS)>.005:
            continue
        # A positive sample is proud of the enamel, negative is buried.
        cuts = []
        for p in pts:
            seat = shell.ray_cast(Vector((p.x,-.6,p.z)),Y)[0]
            if seat is not None:
                cuts.append((seat.y-p.y)*1000)
        if cuts:
            pair = [round(min(cuts),3), round(max(cuts),3)]
            if finish[a]==gold:
                gaps.append([round(middle.x*1000,1),round(middle.z*1000,1),*pair])
            else:
                relief.append(pair)
                # Fitted wires have eight vertices per section, in sweep order.
                if mesh.get("first_face_chart") is not None and len(pts)>32:
                    assert len(pts)==len(cuts) and len(pts)%8==0
                    sections.extend((min(group),max(group)) for start in range(0,len(cuts),8)
                                    for group in (cuts[start:start+8],))
    wires = dict(sections=len(sections))
    if sections:
        wires.update(leastExposedMm=round(min(b for a,b in sections),3),
                     leastEmbeddedMm=round(min(-a for a,b in sections),3),
                     loose=sum(a>0 for a,b in sections), buried=sum(b<=0 for a,b in sections))
    return dict(studs=sorted(gaps), otherElements=sorted(relief), wires=wires,
                looseStuds=sum(g[2]>0 for g in gaps), embeddedStuds=sum(g[3]<=0 for g in gaps),
                looseRelief=sum(g[0]>0 for g in relief))
