"""Ideal smooth rays at the actual 40. They indicate paths, not brightness."""
import json
import bpy
import numpy as np
from mathutils import Vector,Matrix
from mathutils.geometry import barycentric_transform
from mathutils.bvhtree import BVHTree
from .geometry import SOURCE,vertices,Z,CUT,D0
from PIL import Image
from ...measure import luma
from scenes.studies.star_glass.study import CENTER
from ... import render

WORK=render.WORK
EPS=.00035  # mm, ray origin offset and contact tolerance
IOR=1.515


class Shape:
    def __init__(self,obj):
        mesh=obj.data
        xyz=vertices(obj)
        local=(xyz.astype(float)-np.asarray(CENTER))@CUT.T
        region=(np.abs(local[:,0])<11.)&(local[:,1]>164.)&(np.abs(local[:,2]-Z)<6.)
        f=np.empty((len(mesh.loop_triangles),3),dtype='i')
        g=np.empty(f.shape,dtype='i')
        mesh.loop_triangles.foreach_get('vertices',f.ravel())
        mesh.loop_triangles.foreach_get('loops',g.ravel())
        normals=np.empty((len(mesh.loops),3),dtype='f')
        mesh.corner_normals.foreach_get('vector',normals.ravel())
        keep=region[f].any(axis=1)
        u,inv=np.unique(f[keep].ravel(),return_inverse=True)
        self.xyz=[Vector(v) for v in xyz[u]]
        self.tri=inv.reshape(-1,3)
        self.normals=normals[g[keep]]
        self.tree=BVHTree.FromPolygons(self.xyz,self.tri.tolist(),all_triangles=True)
    def normal(self,p,i):
        a,b,c=(self.xyz[t] for t in self.tri[i])
        x,y,z=map(Vector,self.normals[i])
        return barycentric_transform(p,a,b,c,x,y,z).normalized()
    def hit(self,origin,d):
        p,_,i,dist=self.tree.ray_cast(origin,d)
        return p,i,1.e6 if p is None else dist


def through(d,n):
    # Air to glass at the smooth normal supplied to the surface.
    c=-d.dot(n)
    t=np.sqrt(max(0.,1.-(1.-c*c)/IOR**2))
    return (d/IOR+float(c/IOR-t)*n).normalized()


def trace(surfaces,o,d):
    glass,white,silver=surfaces
    a,ia,da=glass.hit(o,d)
    f,_,df=white.hit(o,d)
    if df<da+EPS and df<1.e5:
        return 'front',[f]
    if a is None:
        return 'miss',[]
    na=glass.normal(a,ia)
    if na.dot(d)>0:
        return 'rim',[a]
    q=through(d,na)
    p=a+EPS*q
    b,ib,db=silver.hit(p,q)
    w,_,dw=white.hit(p,q)
    c,_,dc=glass.hit(p,q)
    if dw<min(dc,db)+EPS and dw<1.e5:
        return 'side',[a,w]
    if dc<db or b is None:
        return 'rim',[a,c]
    nb=silver.normal(b,ib)
    v=q.reflect(nb).normalized()
    k=b+EPS*v
    r,_,dr=white.hit(k,v)
    h,_,dh=glass.hit(k,v)
    if dr<dh+EPS and dr<1.e5:
        return 'return',[a,b,r]
    if h is None:
        return 'miss',[a,b]
    return 'blue',[a,b,h]


def scan(camera):
    with bpy.data.libraries.load(str(SOURCE),link=False) as (available,section):
        section.collections=['02 · Star glass · precision']
    group,=section.collections
    obj={o['pieceId']:o for o in group.objects if 'pieceId' in o}
    surfaces=[Shape(obj['equator.'+key]) for key in ('face','number40','silver')]
    w,h=camera['resolution']
    M=Matrix(camera['matrix'])
    o=M.translation
    zoom=camera['focal']/camera['sensor']*w
    step=4
    xs=np.arange(211,993,step)
    ys=np.arange(115,700,step)
    names=['miss','front','side','rim','return','blue']
    mask=np.zeros((len(ys),len(xs)),np.uint8)
    paths={}
    rotation=M.to_3x3()
    for j,y in enumerate(ys):
        for i,x in enumerate(xs):
            d=(rotation@Vector((x+.5-w/2,h/2-y-.5,-zoom))).normalized()
            kind,path=trace(surfaces,o,d)
            mask[j,i]=names.index(kind)
            if y==395:
                if kind in ('blue','return','front','side'):
                    paths[str(x)]=[kind,*[list(p) for p in path]]
    for i,name in enumerate(names):
        print(name,np.count_nonzero(mask==i))
    import itertools
    print('Row 395')
    col=xs
    pos=0
    for v,segment in itertools.groupby(mask[list(ys).index(395)]):
        n=len(list(segment))
        print(names[v],col[pos],col[pos+n-1])
        pos+=n
    assert not np.any(mask==0)
    return dict(rows=ys.tolist(),cols=xs.tolist(),mask=mask,names=names,paths=paths)


if __name__=='__main__':
    source=WORK/'joint-reading-seated-1188-64.json'
    camera=json.loads(source.read_text())
    result=scan(camera)
    # The scene data live only in scratch. For the offline viewer keep
    # a compact row map and four intersections rather than an image mask.
    mask=result.pop('mask')
    paths=result.pop('paths')
    field=dict(labels=result['names'],x0=result['cols'][0],y0=result['rows'][0],step=4)
    field['pixels']=[''.join(map(str,row.tolist())) for row in mask]
    field['paths']={}
    for x in ('647','703','751','927'):
        name,*pts=paths[x]
        xy=(np.asarray(pts)-np.asarray(CENTER))@CUT.T
        field['paths'][x]=dict(kind=name,row=395,coords=xy.round(5).tolist())
    # Project the four measured centre stations through the same gate.
    placed=json.loads((WORK/'joint-data.js').read_text(encoding='utf-8').split('=',1)[1].strip().rstrip(';'))
    field['markers']={}
    m=np.asarray(camera['matrix'])
    w,h=camera['resolution']
    zoom=camera['focal']/camera['sensor']*w
    for stage,lift in [('empty',-.080),('seated',0.),('lifted',.180)]:
        path=WORK/f'joint-reading-{stage}-1188-64.png'
        with Image.open(path) as raw:
            y=luma(raw.convert('RGB'))
        for x,ray in field['paths'].items():
            ray[stage]=round(float(y[395,int(x)]),3)
        field['markers'][stage]=[]
        for entry in placed['fit']['widths']:
            dx=entry[2]*.001
            r=np.sqrt(D0**2-dx**2)-entry[4]*.001+lift
            point=np.array([dx,r,Z])@CUT+np.asarray(CENTER)
            a,b,c=(point-m[:3,3])@m[:3,:3]
            field['markers'][stage].append([round(float(w/2-a*zoom/c),2),round(float(h/2+b*zoom/c),2)])
    output='window.StarGlassRays='+json.dumps(field,separators=(',',':'))+';\n'
    (WORK/'joint-rays.js').write_text(output,encoding='utf-8')
