"""Support and registration of the front-facing flight, in metres."""
from math import hypot,atan2,degrees
from mathutils import Vector,Matrix
from .water import turned as T
from . import port


def align(tally,tally_ends,bed,weed_ends,water):
    """Reuse the original authored stones in local coordinates for every step."""
    assert tuple(water['stairs'])==T.STAIRS and water['skew']==T.SKEW
    info = dict(stairs=T.STAIRS,skew=T.SKEW,ends=T.ENDS,back=T.BACK,
                direction='into positive q',courses=[])
    for part,bounds in ((tally,tally_ends),(bed,weed_ends)):
        start,face=0,0
        assert len(bounds)==len(T.STAIRS)
        for j,(end,limit) in enumerate(bounds):
            from_x,to_x=T.ENDS[j]
            front,depth=T.STAIRS[j]
            assert start<end and face<limit
            changed = [T.remap(j,p) for p in part.pts[start:end]]
            for i in range(face,limit):
                indices=part.faces[i]
                assert min(indices)>=start and max(indices)<end
                part.faces[i]=tuple(reversed(indices))
            part.pts[start:end]=changed
            if part is tally:
                n=end-start
                assert n==8*(48+8*j)
                offsets=[y-T.SKEW*(x-.9)-front for x,y,z in changed]
                heights=[z+depth for x,y,z in changed]
                assert all(from_x<=x<=to_x for x,y,z in changed)
                assert min(offsets)>.215 and max(offsets)<.337
                assert min(heights)>-.007 and max(heights)<.012
                info['courses'].append(dict(blocks=n//8,offset=[min(offsets),max(offsets)],
                                            height=[min(heights),max(heights)]))
            else:
                info['courses'][j]['shoreVertices']=len(changed)
            start,face=end,limit
        assert len(part.pts)==start and len(part.faces)==face
    return info


def staff(s,water,detailed):
    """Move the entire carrier with the scale, bolts and heel on the second step."""
    assert tuple(water['staff'])==T.STAFF
    obj=s.objects['T0 · Tide staff']
    a=Vector((*port.ROD,0.))
    b=Vector((*T.STAFF,0.))
    # A detailed scale faces the fixed entrance. The simpler scale is
    # translated without a change of heading, as in the assembly test.
    angle=atan2(a.x,a.y+3.4)-atan2(b.x,b.y+3.4) if detailed else 0.
    rot=Matrix.Rotation(angle,4,'Z')
    obj.matrix_world=Matrix.Translation(b)@rot@Matrix.Translation(-a)
    assigned=obj.matrix_world.copy()
    assert ((assigned@a)-b).length<1.e-6
    if detailed:
        origin=Vector((0.,-3.4,0.))
        assert ((rot@(origin-a).normalized())-(origin-b).normalized()).length<1.e-6
    front,depth=T.STAIRS[1]
    normal=hypot(1.,T.SKEW)
    margin=.170
    q=b.y-T.SKEW*(b.x-.9)
    free=min((q-front-.408)/normal,(T.BACK[1]-q)/normal,
             b.x-T.ENDS[1][0],T.ENDS[1][1]-b.x)-margin
    assert free>.06
    foot=[assigned@p.co for p in obj.data.vertices if p.co.z<=-depth+.002]
    assert foot
    radius=max(hypot(p.x-b.x,p.y-b.y) for p in foot)
    assert radius<margin
    if detailed:
        assert abs(min(p.z for p in foot)+depth)<1.e-6
    return dict(rod=T.STAFF,staffFit=dict(turnDegrees=degrees(angle),reference='inlet',
                bearingClearance=free,seatZ=min(p.z for p in foot),radius=radius))
