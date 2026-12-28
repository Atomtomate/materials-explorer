"""Read the actual numbered joint in a fresh mounted globe, without recutting.

Use either assembly. No file writes and no saved Blender session required.
A coincident floor in a model is not a bond strength test.
"""
from argparse import ArgumentParser
from collections import Counter
import json
from pathlib import Path
import bpy
import numpy as np
from scenes.trial import workshop
from ..vitreous.qa.joint import geometry as g


def reference():
    file=Path(g.__file__).with_name('joint-data.js')
    prefix='window.StarGlassSeat='
    data=file.read_text(encoding='utf-8').strip()
    assert data.startswith(prefix) and data.endswith(';')
    return json.loads(data[len(prefix):-1])['control']


def host(sides):
    """Orient every blue panel from the shared floor towards its mouth."""
    assert set(sides.values())=={1}
    q=np.frombuffer(b''.join(sides),dtype=np.float32).reshape(-1,4,3)
    x,y,z=np.moveaxis((q-np.asarray(g.CENTER))@g.BASIS.T,-1,0)
    d=166.+g.land(z,g.LIP)[0]-np.hypot(x,y)
    low=abs(d-.115)<g.LIMIT
    start=low&np.roll(low,-1,axis=1)
    assert (start.sum(axis=1)==1).all()
    q=q[np.arange(len(q))[:,None],(np.argmax(start,axis=1)[:,None]+np.arange(4))%4]
    paired={face[:2].tobytes():face for face in q}
    assert len(paired)==len(q)
    return paired


def diagonal(faces,triangles):
    """Recover the actual triangle diagonal of a positively oriented quad."""
    def contains(a,b,c):
        return np.array([g.key(t) in triangles for t in faces[:,(a,b,c)]])
    main=contains(0,1,2)
    assert np.array_equal(main,contains(0,2,3))
    assert np.array_equal(~main,contains(0,1,3))
    assert np.array_equal(~main,contains(1,2,3))
    return main


def surface(p,main,u,v):
    """Piecewise affine interpolation in a contact wall's local rectangle."""
    p00,p10,p11,p01=p.astype(float).transpose(1,0,2)
    b=np.where(main,np.minimum(u,v),np.maximum(0.,u+v-1.))
    return p00+(p10-p00)*np.asarray(u)[...,None]+(p01-p00)*v+(p11-p10-p01+p00)*b[:,None]


def bounds(white,fw,blue,fb):
    """Upper bound on nearest distance over each wall, by correspondence.

    Both walls span u from 0 to 1, but the glass continues above the fill.
    Normalise the white height to one. Each surface is linear on either
    side of its mesh diagonal. Split on both diagonals. On each polygon
    the norm of the mismatch is convex, hence bounded by its vertex values.
    """
    assert np.array_equal(white[:,:2],blue[:,:2])
    k=.080/.115
    cross=1./(1.+k)
    # Two top corners and the point where the glass diagonal meets the
    # white top rim. Include the internal crossing of unlike diagonals.
    cuts=((0.,1.),(1.,1.),(np.where(fb,k,1.-k),1.),(np.where(fw,cross,1.-cross),cross))
    gap=[]
    for u,v in cuts:
        diff=surface(white,fw,u,v)-surface(blue,fb,u,k*v)
        gap.append(np.linalg.norm(diff,axis=1))
    return np.max(gap,axis=0)*1000.


def check(root):
    recorded=reference()
    obj={o.get('pieceId'):o for o in root.children_recursive if 'pieceId' in o}
    assert len(obj)==604 and root['enamelTrial']=='flinque'
    floors,sides,triangles=g.pairs(obj['equator.face'],False)
    lookup=host(sides)
    rows=[]
    records=[]
    for deg in range(0,360,10):
        part=obj['equator.number'+str(deg)]
        g.vertices(part)
        xyz,_,bottom,wall,_,_=g.read(part,deg,g.LIP)
        base=xyz[np.asarray(bottom)]
        side=xyz[np.asarray(wall)]
        match=Counter(map(g.key,base[:,::-1]))
        assert not match-floors,deg
        floors.subtract(match)
        mask=np.array([len(f.vertices)==4 for f in part.data.polygons])
        white_tri=Counter(g.key(xyz[list(t.vertices)[::-1]]) for t in part.data.loop_triangles
                          if mask[t.polygon_index])
        assert len(white_tri)==2*len(side)
        white=side[:,::-1]
        blue=np.stack([lookup.pop(face[:2].tobytes()) for face in white])
        fm=diagonal(white,white_tri)
        bm=diagonal(blue,triangles)
        rows.append(bounds(white,fm,blue,bm))
        records.append([deg,len(base),len(side),g.area(base),g.area(side)])
    assert not lookup and not any(floors.values())
    np.testing.assert_allclose(records,recorded['contacts'],atol=5.e-8,rtol=0.)
    print('All numbers, then 40. Faces under, side faces, floor and side areas in square mm')
    print(np.round(np.sum(records,axis=0)[1:],6),np.round(records[4][1:],6))
    for label,values in (('all',np.concatenate(rows)),('40',rows[4])):
        print(label,'wall distance bounds in microns, median / p95 / max',
              np.round(np.percentile(values,[50,95,100]),6))
    # Regression limits on the existing meshes in micrometres.
    assert np.max(rows[4])<.68 and np.max(np.concatenate(rows))<.79
    section=g.draw(obj)
    for name,value in section.items():
        assert value==recorded[name],name
    print('The cut agrees with the original 40, including its backing and all four strokes.')


def run(terminal):
    if terminal:
        from .terminal import study
    else:
        from . import study
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with workshop.section('02 · Star glass'):
        root=study.build(workshop.materials())
    bpy.context.view_layer.update()
    assert root['interior']=='almanac'
    assert root.get('terminalDeg',0)==(-15 if terminal else 0)
    check(root)


if __name__=='__main__':
    args=ArgumentParser(description=__doc__)
    args.add_argument('--terminal',action='store_true',help='Use the separate inclined end fitting')
    run(args.parse_args().terminal)
