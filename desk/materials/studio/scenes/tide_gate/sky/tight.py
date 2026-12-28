"""Empty-corner control and a further silhouette study. No change to the host."""
from itertools import permutations, product
from math import atan2, sqrt


# Constraints on the ordered absolute coordinates x >= y >= z.
# x <= 1, x+y <= PAIR, x+y+z <= TRIPLE, 5x+y <= BEVEL.
# Each right side rounds the corresponding normal length outward. Keeping
# the axial faces small avoids common planes at the highest two lobes.
PAIR,TRIPLE,BEVEL = 1449/1024,1777/1024,5222/1024

# The separate "ledge" trial steps the west flank off the armature, clears
# the east finial and places two rear lobes along the actual 38°/37° daylight.
# This arrangement stays identical in every mood.
LEDGE = {
    20: (115, 350, 85, 11, 12,  7),
    21: (115, 339, 88,  9, 13,  9),
    22: (117, 356, 76, 15, 15,  7),
    23: (121, 334, 79, 13, 13, 13),
    26: (134, 349, 94,  9, 12,  9),
    28: (152, 374, 94, 14, 12, 10),
    31: (149, 340, 93,  8, 12, 10),
    32: (149, 348, 83, 10, 14,  9),
    34: (191, 380, 80, 22, 14,  5),
    35: (179, 359, 85, 12, 16, 11),
}


def ledge(rows):
    return tuple(LEDGE.get(i,b) for i,b in enumerate(rows))


def mesh_data():
    x = (BEVEL-PAIR)/4
    y = (2*BEVEL-TRIPLE)/9
    corners = ((1.,BEVEL-5,BEVEL-5), (x,PAIR-x,TRIPLE-PAIR),
               (y,(TRIPLE-y)/2,(TRIPLE-y)/2))
    vertices = sorted({tuple(a*b for a,b in zip(p,s)) for corner in corners
                       for p in permutations(corner) for s in product((-1,1),repeat=3)})
    def dot(u,v):
        return sum(a*b for a,b in zip(u,v))
    faces = []
    for n in product((-5,-1,0,1,5),repeat=3):
        k = dot(n,n)
        if k not in (1,2,3,26):
            continue
        limit = {1:1.,2:PAIR,3:TRIPLE,26:BEVEL}[k]
        ids = [i for i,p in enumerate(vertices) if dot(n,p)==limit]
        # An oriented basis on this face orders its vertices outward.
        u = [a-b*limit/k for a,b in zip(vertices[ids[0]],n)]
        v = [n[i-2]*u[i-1]-n[i-1]*u[i-2] for i in range(3)]
        faces.append(sorted(ids,key=lambda i:atan2(dot(vertices[i],v),dot(vertices[i],u)*sqrt(k))))
    return vertices,faces


def refit(group,info,*,treatment="spire"):
    """Apply once to the original sky group, before any render."""
    from . import spire
    mesh = group.objects[0].data
    assert treatment in ("spire","towers","ledge")
    assert info["volumes"]==len(group.objects)==len(spire.BANK)
    assert all(o.data==mesh and tuple(o.location)+tuple(o.scale)==b
               for o,b in zip(group.objects,spire.BANK))
    vertices,faces = mesh_data()
    mesh.clear_geometry()
    mesh.from_pydata(vertices,[],faces)
    mesh.update()
    info = dict(info,boundaryFaces=len(faces))
    if treatment=="ledge":
        for i,b in LEDGE.items():
            obj = group.objects[i]
            obj.location,obj.scale = b[:3],b[3:]
        info["treatment"] = treatment
    return info


def build(scene,state="field",*,treatment="spire"):
    """Build the same crests with a shared circumscribed 50-face boundary."""
    from . import spire
    before = set(scene.collection.children)
    info = spire.build(scene,state,treatment="spire" if treatment=="ledge" else treatment)
    if state=="control":
        return info
    group, = set(scene.collection.children)-before
    return refit(group,info,treatment=treatment)
