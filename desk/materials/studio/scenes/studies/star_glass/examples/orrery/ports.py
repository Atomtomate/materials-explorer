"""Check the real mouths and the smooth normals around six dark specks."""
from math import degrees
from pathlib import Path
import argparse
import numpy as np
from . import measure, rays, returns, speculum as optic


SITES=((239,635),(218,698),(440,1036),(1104,643),(970,779),(1200,765))


def surface(x,y):
    # Pixel centres of the common 6x gate, followed back to the spherical bowl.
    px=((x+.5)/6+288)*1672./1664.-836
    py=300.-((y+.5)/6+147)*1672./1664.
    d=optic.unit(np.stack([px,py,np.full_like(px,-1750)],axis=-1))
    first,glass=returns.toward(rays.EYE-rays.O,d,107.,1./rays.INDEX)
    p,d=returns.toward(first,glass,102.,rays.INDEX)
    k=-(p*d).sum(-1)
    f=k+np.sqrt(92**2-102**2+k*k)
    return rays.O+p+d*f[...,None]


def audit():
    # Build only the receiver. Neither the outer assembly nor a render is
    # needed to inspect the split normals on its evaluated face.
    import bpy
    from mathutils.bvhtree import BVHTree
    from mathutils import Vector
    from mathutils.geometry import barycentric_transform
    from scenes.studies.star_glass.parts import Parts, link
    from . import materials,receiver,vault
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root=link('Probe')
    p=Parts(materials.stocks(),root,'stars',vault.O)
    holes=vault.mask(p)
    obj=next(o for o in root.children_recursive if o.get('pieceId')=='stars.vault')
    mesh=obj.data
    bpy.context.view_layer.update()
    saved=[v.co[:] for v in mesh.vertices],[f.vertices[:] for f in mesh.polygons]
    tree=BVHTree.FromPolygons(*saved)

    def degrees_off(a,b):
        u,v=optic.unit(np.asarray(a)),optic.unit(np.asarray(b))
        return degrees(np.arctan2(np.linalg.norm(np.cross(u,v)),u@v))

    def local(q):
        q=Vector(q)
        n=(vault.O-q).normalized()
        pt,face,k,_=tree.ray_cast(q+3.*n,-n)
        if k is None or k>=obj['frontFaces']:
            return None
        f=mesh.polygons[k]
        abc=[mesh.vertices[j].co for j in f.vertices]
        dirs=[mesh.corner_normals[j].vector for j in f.loop_indices]
        interp=barycentric_transform(pt,*abc,*dirs).normalized()
        return np.array([degrees_off(face,n),degrees_off(interp,n)])

    def test():
        result=[]
        for x,y in SITES:
            v,u=np.mgrid[y-5:y+6,x-5:x+6]
            points=surface(u,v)
            hits=[t[1] for q in points.reshape(-1,3) if (t:=local(q)) is not None]
            geometry,shade=local(points[5,5])
            result.append([geometry,shade,max(hits)])
        return np.array(result)

    uncut=test()
    receiver.polish(obj)
    bpy.context.view_layer.update()
    assert saved==([v.co[:] for v in mesh.vertices],[f.vertices[:] for f in mesh.polygons])
    assert obj['polishedEdges']==384+sum(28 if r>.5 else 16 for x,y,r,t in holes)
    split=test()
    assert np.max(split[:,2])<.04
    assert np.max(np.abs(uncut[:,0]-split[:,0]))<1e-6
    print('6x pixel, face error, old normal error, old 11 x 11 maximum, new normal error, new maximum in degrees')
    for site,first,last in zip(SITES,uncut,split):
        print(site,np.round([*first,*last[1:]],4))


def image_check(im,record):
    assert record['view']=='pair' and record['angle']==0
    assert record['factor']==6 and record['rect']==[288,147,226,205]
    y=np.asarray(im,dtype=float)@measure.LUMA
    result=[]
    v,u=np.mgrid[-18:19,-18:19]
    r2=u*u+v*v
    for a,b in SITES:
        crop=y[b+v,a+u]
        centre=np.median(crop[r2<=9])
        ring=np.median(crop[(r2>=144)&(r2<=324)])
        result.append(dict(point=[a,b],centre=round(float(centre),2),local=round(float(ring),2),
                           deficit=round(float(ring-centre),2)))
    return result


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths',nargs='*',type=Path)
    parser.add_argument('--mesh',action='store_true')
    args=parser.parse_args()
    if args.mesh or not args.paths:
        audit()
    for path in args.paths:
        print(path.name,image_check(*measure.registered(path)))
