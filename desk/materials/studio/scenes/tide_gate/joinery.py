"""Small batched mesh tools. Distances are in metres. No operators or view context."""
from math import cos, sin, tau, pi
from mathutils import Vector
import bpy

X,Y,Z = Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))
FRONT = -Y


def axes(axis):
    e = Vector(axis).normalized()
    x = (X if abs(e.x)<.99 else Y)
    y = e.cross(x).normalized()
    return y.cross(e),y,e


def torus(centre,radius,start=0,end=tau,n=72,u=X,v=Y):
    p,x,y = Vector(centre),Vector(u)*radius,Vector(v)*radius
    return [p+cos(t)*x+sin(t)*y for i in range(n+1) for t in (start+(end-start)*i/n,)]


def arc3(p,r,a,b,n=40):
    """Arc on a vertical dial. Angles increase from right to top."""
    return torus(p,r,a,b,n,X,Z)


def roundline(points, bend, steps=6):
    pts = list(map(Vector,points))
    path = [pts[0]]
    for prev,p,q in zip(pts,pts[1:],pts[2:]):
        r = min(bend,.494*(p-prev).length,.494*(q-p).length)
        a,b = p+r*(prev-p).normalized(),p+r*(q-p).normalized()
        for i in range(steps+1):
            t = i/steps
            path.append(a*(1.-t)**2 + p*(2.*t*(1.-t)) + b*t*t)
    return path+[pts[-1]]


def cubic(a,b,c,d,steps=24):
    a,b,c,d = map(Vector,(a,b,c,d))
    return [(1-t)**3*a+3*t*(1-t)**2*b+3*t*t*(1-t)*c+t**3*d
            for i in range(steps+1) for t in (i/steps,)]


def collection(scene,title):
    c = bpy.data.collections.new('T0 · '+title)
    scene.collection.children.link(c)
    return c


class Hull:
    """One indexed mesh per part of the assembly. U,V,W must be right handed."""
    def __init__(self,parent,mats,name,origin=(0,0,0),u=X,v=Y,w=Z,circuit=None):
        self.parent,self.mats,self.name,self.circuit = parent,mats,'T0 · '+name,circuit
        self.origin,self.u,self.v,self.w = map(Vector,(origin,u,v,w))
        self.pts,self.faces,self.ids,self.smooth = [],[],[],[]
        self.lookup = {}

    def world(self, point):
        return self.origin+point[0]*self.u+point[1]*self.v+point[2]*self.w

    def mesh(self,mat,verts,faces,soft=False):
        count = len(self.pts)
        self.pts.extend(map(tuple, verts))
        idx = self.lookup.setdefault(mat,len(self.lookup))
        for f in faces:
            self.faces.append(tuple(k+count for k in f))
            self.ids.append(idx)
            self.smooth.append(bool(soft))

    def stack(self,mat,rings,cap=True,soft=True,seam=False):
        """Rows in ascending order, each counterclockwise about the travel axis."""
        cols,rows = len(rings[0]),len(rings)
        faces = []
        for j in range(rows if seam else rows-1):
            a,b = j*cols,((j+1)%rows)*cols
            for i in range(cols):
                k = (i+1)%cols
                faces.append((a+i,a+k,b+k,b+i))
        if cap and not seam:
            faces += [tuple(reversed(range(cols))),tuple(range((rows-1)*cols,rows*cols))]
        self.mesh(mat,(p for row in rings for p in row),faces,soft)
        if cap and not seam:
            self.smooth[-2:] = [False,False]

    def lathe(self,mat,base,profile,sides=48,axis=Z,cap=True,soft=True,angle=0.,seam=False):
        u,v,w = axes(axis)
        p = Vector(base)
        rim = [u*cos(a)+v*sin(a) for i in range(sides) for a in (angle+tau*i/sides,)]
        rings = [[p+w*h+r*ray for ray in rim] for h,r in profile]
        self.stack(mat,rings,cap,soft,seam)

    def pin(self,mat,p,q,r,sides=16,top=None,bevel=0.,soft=None):
        p,q = Vector(p),Vector(q)
        d = (q-p).length
        top = r if top is None else top
        e = min(bevel,d*.44,r*.45,top*.45)
        shape = [(0,r-e),(.32*e,r-.22*e),(e,r),(d-e,top),(d-.32*e,top-.22*e),(d,top-e)] if e else [(0,r),(d,top)]
        self.lathe(mat,p,shape,sides,q-p,soft=sides>9 if soft is None else soft)

    def drum(self,mat,xy,bottom,top,r,sides=64,rt=None,bevel=0.):
        self.pin(mat,(*xy,bottom),(*xy,top),r,sides,rt,bevel)

    def sphere(self,mat,centre,r,n=16,s=8,scale=(1.,1.,1.),soft=True):
        p = Vector(centre)
        # Separate poles keep the silhouette watertight and the foreshortening smooth.
        vs = [p-r*scale[2]*Z,p+r*scale[2]*Z]
        for j in range(1,s):
            a = pi*j/s
            for i in range(n):
                b = tau*i/n
                vs.append(p+r*Vector((scale[0]*sin(a)*cos(b),scale[1]*sin(a)*sin(b),-scale[2]*cos(a))))
        fs = []
        for i in range(n):
            u,v = 2+i,2+(i+1)%n
            fs.append((0,v,u))
            for _ in range(s-2):
                fs.append((u,v,v+n,u+n))
                u,v = u+n,v+n
            fs.append((1,u,v))
        self.mesh(mat,vs,fs,soft)

    def wire(self,mat,path,r,sides=10,loop=False,soft=True):
        """Parallel-transport a polygon down the centreline."""
        pts = list(map(Vector,path))
        if loop and (pts[-1]-pts[0]).length<1e-5:
            pts.pop()
        rings,normal = [],None
        for i,p in enumerate(pts):
            lo = pts[i-1] if i or loop else p
            hi = pts[(i+1)%len(pts)] if i+1<len(pts) or loop else p
            w = ((p-lo).normalized()+(hi-p).normalized()).normalized()
            if normal is None:
                normal = axes(w)[0]
            y = w.cross(normal).normalized()
            normal = y.cross(w)
            radius = r[i] if isinstance(r,(list,tuple)) else r
            rings.append([p+radius*(cos(t)*normal+sin(t)*y) for j in range(sides) for t in (tau*j/sides,)])
        self.stack(mat,rings,not loop,soft,loop)

    def band(self,mat,centre,r,tube,axis=Z,steps=48,sides=10):
        u,v,_ = axes(axis)
        self.wire(mat,torus(centre,r,0,tau,steps,u,v),tube,sides,loop=True)

    def box(self,mat,centre,size,u=X,v=Y,w=Z):
        p = Vector(centre)
        a,b,c = [Vector(q)*(.5*s) for q,s in zip((u,v,w),size)]
        self.stack(mat,[[p-a-b+h,p+a-b+h,p+a+b+h,p-a+b+h] for h in (-c,c)],True,False)

    def plate(self,mat,outline,y0,y1):
        """Positive winding in X,Z with the visible side at the smaller Y."""
        self.stack(mat,[[(x,y,z) for x,z in outline] for y in (max(y0,y1),min(y0,y1))],True,False)

    def rose(self,mat,centre,r,depth,points=8,slender=.19,secondary=.66):
        x,y,z = centre
        front = Vector((x,y-depth,z))
        vs = [front,Vector((x,y,z))]
        fs = []
        for i in range(2*points):
            t = pi*i/points
            rad = r*(slender if i%2 else secondary if i%4 else 1.)
            vs.append(Vector((x+rad*cos(t),y,z+rad*sin(t))))
            j,k = 2+i,2+(i+1)%(2*points)
            fs.extend([(0,j,k),(1,k,j)])
        self.mesh(mat,vs,fs)

    def finish(self,bevel=0.):
        from mathutils import Matrix
        data = bpy.data.meshes.new(self.name)
        data.from_pydata(self.pts,[],self.faces)
        for key in self.lookup:
            data.materials.append(self.mats[key])
        data.polygons.foreach_set('material_index',self.ids)
        data.polygons.foreach_set('use_smooth',self.smooth)
        data.update()
        obj = bpy.data.objects.new(self.name,data)
        obj.matrix_world = Matrix.Translation(self.origin)@Matrix((self.u,self.v,self.w)).transposed().to_4x4()
        if self.circuit:
            obj['tideCircuit'] = self.circuit
        if bevel:
            edge = obj.modifiers.new('Rounded arris','BEVEL')
            edge.width,edge.segments,edge.harden_normals = bevel,2,True
            edge.angle_limit = .62
        self.parent.objects.link(obj)
        self.pts.clear()
        self.faces.clear()
        self.ids.clear()
        self.smooth.clear()
        return obj
