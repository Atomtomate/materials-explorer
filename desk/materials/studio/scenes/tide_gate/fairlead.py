"""Two flush enamel lamps under the horns of the deck cleat.

These are replacements for specific patches of the bearing surface.
Nothing projects into the rope's passage. The switch belongs to Pilot.
"""
from .quay import A,B,Z
from .inventory.landing import FOOT
from .clockwork import opal

COLOUR=(1.,.51,.196)
BUDGET=.077
# (side of cleat, section, angular index of the lower land).
# The axis is the local A vector in quay.py. A positive angle tips toward B.
DETAIL=tuple((side,k,i) for side,cols,indices in (
    (-1,(51,63,75,89),(2,3)),(1,(51,63,75),(4,5))
) for k in cols for i in indices)


def sectors(s):
    owner=s.objects['T0 · Fenders']
    assert owner.get('tideStudyMesh')==owner.data
    rows={}
    m=owner.data
    for f in m.polygons:
        if len(f.vertices)!=4 or f.normal.z>-.655 or f.center.z<.894:
            continue
        c=f.center-FOOT
        x=c.dot(A)
        if not .044<=abs(x)<=.125 or abs(c.dot(B))>.025:
            continue
        if not m.materials[f.material_index].name.endswith('Burnished edges'):
            continue
        u=round(abs(x)*1000)
        if u not in (51,50,62,63,75,88,89,104,105,119,120):
            raise AssertionError((u,x))
        section=min((51,63,75,89,105,120),key=lambda q:abs(q-u))
        # Sort by across-grain coordinate below. Angles on the elliptical
        # section are uneven in the plane of the normal.
        rows.setdefault((1 if x>0 else -1,section),[]).append(f)
    result={}
    for (side,j),facets in sorted(rows.items()):
        ring=sorted(facets,key=lambda item:(item.center-FOOT).dot(B))
        assert len(ring)==8,(side,j,len(ring))
        for i,f in enumerate(ring):
            result[side,j,i]=f
    assert len(result)==96,len(result)
    return owner,result


def build(s,active=True):
    owner,slots=sectors(s)
    assert DETAIL
    chosen=[slots[k] for k in DETAIL]
    assert len(set(DETAIL))==len(chosen)
    area=sum(f.area for f in chosen)
    lit=active and s['tidePilot'] and s['tideMood'] in ('dawn','night')
    material=opal('Footing opal',COLOUR,BUDGET/area if lit else 0.)
    owner.data.materials.append(material)
    for f in chosen:
        f.material_index=len(owner.data.materials)-1
    owner.data.update()
    owner.lightgroup='Pilot'
    return dict(circuit='Pilot',object=owner.name,lit=bool(lit),area=area,
                power=BUDGET/area if lit else 0.,choice='live' if active else 'covered',
                budget=BUDGET if lit else 0.,colour=COLOUR,windows=DETAIL)
