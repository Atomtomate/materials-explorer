"""Night garden • free-standing chased mounts for the astronomy case.

Dimensions here are in cabinet units. Each local (0,0) is in the middle of
one leather field. Separate surfaces are cast, wired and riveted together.
"""
from math import pi, sin, cos, sqrt
from collections import defaultdict
import numpy as np


def interpolate(a,b,t):
    return a+(b-a)*t


def cubic(a,b,c,d,t):
    return (1-t)**3*a+3*t*(1-t)**2*b+3*t**2*(1-t)*c+t**3*d


def curve(points,n=24):
    p=np.asarray(points,float)
    u=np.linspace(0,1,n+1)[:,None]
    return np.vstack([cubic(*p[i:i+4],u[int(i>0):]) for i in range(0,len(p)-1,3)])


def normalise(a):
    return a/np.maximum(1e-8,np.linalg.norm(a,axis=-1,keepdims=True))


def frame(path):
    t=normalise(np.gradient(path,axis=0))
    n=normalise(np.column_stack([-t[:,1],t[:,0],np.zeros(len(t))]))
    return n,np.cross(t,n)


class Garden:
    def __init__(self):
        self.parts=defaultdict(list)
        self.sides=1
        self.indices={}

    def grid(self,m,p,loop=True,flip=False):
        a,b,_=p.shape
        key=(a,b,loop,flip)
        if key not in self.indices:
            j=np.arange(a*b).reshape(a,b)
            k=np.roll(j,-1,axis=1)
            f=np.stack([j[:-1],k[:-1],k[1:],j[1:]],axis=-1)
            if not loop: f=f[:,:-1]
            f=f.reshape(-1,4)
            self.indices[key]=f[:,::-1] if flip else f
        q=p.reshape(-1,3)
        f=self.indices[key]
        self.parts[m].append((q,f))
        if self.sides==2:
            self.parts[m].append((q*[-1,1,1],f[:,::-1]))

    def check_contacts(self):
        """Optional geometry check in Blender, independent of lighting.

        A small patch such as a bead must touch another patch all the way
        back to the screws. Test mesh intersections, rather than a 2D
        silhouette, to catch details which only look attached head-on.
        """
        from mathutils.bvhtree import BVHTree
        patches=[p for group in self.parts.values() for p in group]
        lo=np.stack([q.min(0) for q,f in patches])
        hi=np.stack([q.max(0) for q,f in patches])
        trees=[BVHTree.FromPolygons(q.tolist(),f.tolist()) for q,f in patches]
        components=np.arange(len(trees))
        for i,tree in enumerate(trees):
            possible=np.where(np.all((lo[:i]<=hi[i]) & (hi[:i]>=lo[i]),axis=1))[0]
            for j in possible:
                if components[i]!=components[j] and tree.overlap(trees[j]):
                    components[components==components[j]]=components[i]
        return dict(patches=len(patches),quads=sum(len(f) for q,f in patches),
                    components=len(np.unique(components)),low=lo.min(0),high=hi.max(0))

    def cast(self,mats,glazes=None):
        import bpy
        from alloy import Graph
        # A shell-coloured vitreous enamel over metal. Preserve the studio's
        # weathering nodes for the fired surface. Colour changes with the fold
        # and a mottled translucency field gives the glass an uneven depth.
        mats=dict(mats)
        for key,dark,light in [
                ('celadon',(.029,.233,.223,1),(.41,.70,.55,1)),
                ('peacock',(.005,.047,.079,1),(.026,.27,.39,1))]:
            if glazes is not None:
                dark,light=glazes[key]
            mat=mats[key]=mats['enamel'].copy()
            mat.name=key
            g=Graph(mat)
            fleck=g.node('TexNoise',g.pos)
            g.set(fleck.inputs['Scale'],.195)
            g.set(fleck.inputs['Detail'],3.6)
            phase=g.node('LayerWeight',.54).outputs['Facing']
            shade=g.math('ADD',g.lin(fleck.outputs['Fac'],1.15,-.28),phase)
            glaze=g.mix(shade,dark,light)
            c=g.bs.inputs['Base Color']
            if c.is_linked and c.links[0].from_node.inputs[0].is_linked:
                # Keep the enamel's existing soil mask.
                glaze=g.mix(c.links[0].from_node.inputs[0].links[0].from_socket,glaze,dark)
            g.put('Base Color',glaze)
            g.put('Metallic',.33)
            g.put('Coat Weight',.54)
            g.put('Coat Roughness',.21)
        for mat,group in self.parts.items():
            n=0
            indices=[]
            for q,f in group:
                indices.append(f+n)
                n+=len(q)
            verts=np.vstack([q for q,f in group])+[218,432,0]
            fs=np.vstack(indices)
            label='Nocturne · '+mat
            me=bpy.data.meshes.new(label)
            # All surfaces are quad grids. Use bulk setters to keep build time down.
            v=verts.astype(np.float32)
            f=fs.astype(np.int32)
            me.vertices.add(len(v))
            me.vertices.foreach_set('co',v.ravel())
            me.loops.add(4*len(f))
            me.loops.foreach_set('vertex_index',f.ravel())
            me.polygons.add(len(f))
            me.polygons.foreach_set('loop_start',np.arange(len(f),dtype=np.int32)*4)
            me.polygons.foreach_set('use_smooth',np.full(len(f),mat!='facet',dtype=bool))
            me.update(calc_edges=True)
            me.materials.append(mats['gold' if mat=='facet' else mat])
            for side in ['Port','Starboard']:
                obj=bpy.data.objects.new(label+' · '+side,me)
                obj['nocturne_mount']=True
                slot={'brass':'casting','ruby':'jewel','celadon':'enamel.light',
                      'peacock':'enamel.dark'}.get(mat,mat)
                obj['nocturne_part']=('left.' if side=='Port' else 'right.')+slot
                bpy.context.collection.objects.link(obj)
                if side=='Starboard':
                    obj.scale.x=-1
                    obj.location.x=1200

    def wire(self,path,r,mat='brass',height=1,segs=9,twist=0):
        p=np.asarray(path)
        N,U=frame(p)
        phase=np.arange(segs)[None,:,None]*2*pi/segs
        if twist: phase=phase+np.linspace(0,twist,len(p))[:,None,None]
        q=np.cos(phase)*N[:,None,:]+height*np.sin(phase)*U[:,None,:]
        self.grid(mat,p[:,None,:]+q*np.asarray(r).reshape(-1,1,1))

    def stalk(self,cp,w,mat='brass',ridge=True):
        p=curve(cp,18)
        t=np.linspace(0,1,len(p))
        r=np.interp(t,np.linspace(0,1,len(w)),w)
        N,U=frame(p)
        self.wire(p,r,mat,.84,12)
        if ridge:
            for a,m in [(.42,'bronze'),(-.3,'gold')]:
                self.wire(p+U*(.76*r[:,None])+N*(a*r[:,None]),.17*r,m,segs=6)
        return p

    def oval(self,x,y,z,w,h,d,m='brass',seg=20,theta=0.):
        a=np.linspace(-pi/2+.001,pi/2-.001,seg//2+1)[:,None]
        b=np.arange(seg)[None,:]*2*pi/seg
        X=w*np.cos(a)*np.cos(b)
        Y=h*np.cos(a)*np.sin(b)
        Z=d*np.sin(a)+0*b
        self.grid(m,np.stack([x+X*cos(theta)-Y*sin(theta),y+Y*cos(theta)+X*sin(theta),z+Z],axis=-1))

    def ring(self,x,y,z,w,h,r,m='gold',theta=0.,n=40):
        a=np.linspace(0,2*pi,n+1)
        X=w*np.cos(a)
        Y=h*np.sin(a)
        self.wire(np.column_stack([x+X*cos(theta)-Y*sin(theta),y+Y*cos(theta)+X*sin(theta),np.full(n+1,z)]),r,m,segs=10)

    def jewel(self,x,y,z,w,h,m='ruby',theta=0,large=False):
        self.oval(x,y,z,w*1.29,h*1.2,w*.46,'bronze',32,theta)
        self.ring(x,y,z+.23*w,w*1.12,h*1.1,w*.15,'brass',theta)
        self.oval(x,y,z+w*.15,w,h,w*.72,m,36,theta)
        self.ring(x,y,z+w*.39,w,h*.97,w*.082,'gold',theta)
        if large:
            for t in np.arange(12)*pi/6:
                X,Y=w*1.2*cos(t),h*1.15*sin(t)
                self.oval(x+X*cos(theta)-Y*sin(theta),y+Y*cos(theta)+X*sin(theta),z+w*.34,.113*w,.113*w,.15*w,'gold',10)

    def leaf(self,cp,width,mat='brass',twist=.7,lobes=3):
        # The coiled plate has a folded middle rib and two convex lobes.
        # Each cusp climbs the rib a little before it curls away.
        p=curve(cp,30)
        t=np.linspace(0.,1.,len(p))[:,None]
        N,U=frame(p)
        a=twist*(t-.32)*2
        n=N*np.cos(a)+U*np.sin(a)
        u=U*np.cos(a)-N*np.sin(a)
        r=(.04+np.sin(pi*t**1.25)**.84)*width
        b=np.arange(24)[None,:]*2*pi/24
        l=np.cos(b)
        k=np.sin(b)
        q=(.94+.10*np.sin((t*.84-.11*np.abs(l))*2*pi*lobes))*l
        # A scalloped and concave leaf section. Its underside is solid.
        rib=.24+.25*np.abs(l)+.1*np.cos(4*pi*l)
        side=p[:,None,:]+n[:,None,:]*(r*q)[:,:,None]
        side+=u[:,None,:]*(r*(k*rib+.14*l**2))[:,:,None]
        self.grid(mat,side)
        self.wire(p+u*r*.36,r[:,0]*.105,'gold',segs=7)
        for h in (2,10):
            self.wire(side[:,h,:],r[:,0]*.048,'gold' if mat=='brass' else 'brass',segs=6)

    def star(self,x,y,z,r):
        # Folded metal points alternate between ridges and valleys.
        b=np.arange(16)*2*pi/16
        l=np.tile([1,.272,.62,.272],4)
        X=np.array([.78,1,1,.48,.03])[:,None]
        H=np.array([-.12,-.07,0,.12,.17])[:,None]+(l[None,:]-.4)*np.array([0,0,0,.15,0])[:,None]
        side=np.stack([x+X*r*l*np.cos(b),y+X*r*l*np.sin(b),z+H*r],axis=-1)
        self.grid('facet',side)
        for i in range(0,16,2):
            self.wire(side[2:,i],r*.026,'gold',segs=8)
            self.wire(side[2,[i-1,i,(i+1)%16]],r*.021,'brass',segs=7)
        self.ring(x,y,z+r*.19,.16*r,.16*r,.034*r,'gold')
        self.oval(x,y,z+r*.21,.139*r,.139*r,.117*r,'ivory',18)

    def wings(self,upper):
        # A surface fan runs to individually drawn cusps. Each bay between
        # the primary veins bows outward. The shadows include both wings.
        if upper:
            cp=[(108,79),(111,64),(113,57),(108,47),
                (109,41),(107,33),(101,28),
                (102,22),(100,14),(94,10),
                (93,2),(90,-3),(82,-6),
                (78,-12),(74,-15),(65,-17),
                (58,-23),(51,-24),(44,-21),
                (37,-24),(30,-19),(26,-14)]
            root=(5,13)
            power=1.
        else:
            cp=[(83,3),(90,-15),(88,-28),(79,-36),
                (80,-44),(75,-50),(64,-53),
                (52,-62),(76,-89),(51,-112),
                (62,-86),(35,-74),(38,-61),
                (30,-67),(20,-62),(19,-55),
                (10,-52),(8,-43),(10,-31)]
            root=(5,2)
            power=.74
        segs=(len(cp)-1)//3

        def point(u,v):
            # v indexes the edge bays. Interpolate the exact cubic path.
            i=np.clip(np.floor(v).astype(int),0,segs-1)*3
            q=np.asarray(cp)
            x,y=np.moveaxis(cubic(q[i],q[i+1],q[i+2],q[i+3],(v-i/3)[...,None]),-1,0)
            p=v/segs
            bend=np.sin(u*pi)
            X=interpolate(root[0],x,u)+bend*(3-5*p if upper else -2+4*p)
            Y=interpolate(root[1],y,u)+bend*((1-p)**4*10-6*p if upper else -2+3*p)
            Z=(19+13*u+6*u*(1-p)) if upper else (16+4*u-7*p*u)
            Z=Z+power*(bend*5+2.25*np.sin(pi*v)**2*np.sin(pi*u**1.5))
            return np.stack(np.broadcast_arrays(X,Y,Z),axis=-1)

        u=np.linspace(.012,1,28)[:,None]
        v=np.linspace(0,segs,12*segs+1)[None,:]
        face=point(u,v)
        for i in range(segs):
            material=(['brass','celadon','peacock','peacock','celadon','enamel','brass'] if upper else ['copper','celadon','peacock','celadon','enamel','copper'])[i]
            self.grid(material,face[:,12*i:12*i+13,:],False)
        self.grid('bronze',face-[0,0,1.35],False,True)
        for i in range(segs+1):
            t=np.linspace(.016,1,32)
            p=point(t,np.full_like(t,i))
            thick=(2.65 if i==0 else 1.65 if i==segs else 1.05) * (1.-.40*t)
            self.wire(p,thick,'gold' if i in (0,segs) else 'brass',1.18,10)
            if i==0:
                self.wire(p+[0,0,1.85],.54,'gold',segs=7)
            if i<segs:
                v1=i+.5+.12*np.sin(t*pi)
                t=.55+.45*t
                self.wire(point(t,v1),.43,'gold',segs=6)
        self.wire(face[-1],1.45,'gold',1.22,10)
        for a,b,w in [(.23,.07,.63),(.65,-.08,.72),(.85,.024,.72),(.92,.032,.42)]:
            p=point(a+b*np.cos(v[0]*pi),v[0])
            self.wire(p+[0,0,.25],w,'gold' if a>.8 else 'brass',segs=7)
        for i in range(segs):
            if not upper and i in (2,3): continue
            t=np.array([i+.5])
            x,y,z=point(np.array([.912]),t)[0]
            self.oval(x,y,z+.5,1.67,1.67,1.55,'gold',12)
            self.oval(x,y,z+1.6,.89,.89,.88,'ivory',10)
        if upper:
            # A band of milled channels below the leading spar. Narrow enough
            # to merge as brushed metal at the size of the instrument.
            for i in range(19):
                t=np.linspace(0,1,10)
                u=.235+.035*i-.05*t+.032*np.sin(pi*t)
                p=point(u,.09+.48*t)
                self.wire(p,(.055+.246*np.sin(pi*t)),'bronze',segs=6)
            for u in np.linspace(.25,.91,18):
                x,y,z=point(np.array([u]),np.array([.78]))[0]
                self.oval(x,y,z+.32,1.05,1.05,1.04,'gold',10)
            for u in np.linspace(.32,.97,23):
                x,y,z=point(np.array([u]),np.array([.0]))[0]
                self.oval(x,y,z+1.85,1.14,1.14,1.14,'ivory',10)

    def insect(self):
        self.sides=2
        self.wings(False)
        self.wings(True)
        self.jewel(64,29,36.8,8,11,'ruby',-.43,True)
        self.jewel(35,-32,22.2,5,7,'enamel',.53)
        self.stalk([(4,22,22),(22,49,26),(52,59,22),(50,69,26),(49,83,27),(31,72,29),(43,69,27)],[1.7,1.2,.7],'gold',False)
        self.oval(43,69,27,2.1,2.1,2.1,'gold')
        self.oval(5,29,30,3.3,3.9,3.6,'peacock')
        self.leaf([(3,19,31),(10,32,31),(16,28,30),(19,34,32)],2.3,'gold',-.5,2)
        self.sides=1
        self.oval(0,0,10,9,23,11,'bronze')
        self.oval(0,25,25,8,10,8,'brass')
        self.oval(0,30,32,2.4,4,1.5,'gold',16)
        self.jewel(0,8,27,10,16,'ruby',0,True)
        for i in reversed(range(7)):
            r=7.65-.74*i
            self.oval(0,-11-i*6.28,23-i*.87,r,6.6,r*.81,'gold' if i in (0,6) else 'brass',24)
            self.oval(0,-11-i*6.28,23-i*.87+r*.66,r*.54,3.55,1.65,'peacock',14)

    def stud(self,x,y,r,slot):
        self.oval(x,y,3,r*1.12,r*1.12,3.8,'bronze')
        self.ring(x,y,5,r*.9,r*.9,1.2,'gold')
        self.oval(x,y,6,r*.78,r*.78,1.5,'black')
        # The two halves of the countersunk screw are separate D sections.
        # Their facing walls return into the slot.
        for a in [slot,slot+pi]:
            phase=np.linspace(.13,pi-.13,26)
            u,v=np.cos(phase),np.sin(phase)
            profile=np.array([[.70,5],[.73,7.65],[.72,8.15],[.66,8.65],[.60,8.77],[.35,8.89],[.02,8.91]])
            d=profile[:,0,None]*r
            X,Y=u*d,(v-.13)*d+r*.10
            Z=profile[:,1,None]+0*X
            self.grid('steel',np.stack([x+X*cos(a)-Y*sin(a),y+Y*cos(a)+X*sin(a),Z],axis=-1))

    def garden(self):
        # The top rosette, pierced rails and paired acanthus volutes.
        self.sides=1
        self.ring(0,125,5,27,27,3.5,'bronze',n=64)
        self.ring(0,125,7.8,28.6,28.6,1.0,'brass',n=64)
        self.ring(0,125,7.3,25.9,25.9,.85,'gold',n=64)
        for t in np.arange(24)*pi/12:
            self.oval(cos(t)*27.3,125+sin(t)*27.3,8.35,1.24,1.24,1.38,'gold',10)
        self.oval(0,125,3,26,26,4,'enamel',48)
        self.ring(0,125,7,18,18,.67,'brass')
        self.star(0,125,8.5,26.5)
        self.leaf([(0,166,4),(1,174,6),(-1,180,7),(0,189,4)],4,'gold',.52)
        self.ring(0,168,4,5,5,1.76)
        self.oval(0,168,4,4,4,4,'ruby')
        self.sides=2
        self.stalk([(3,3,7),(9,45,6),(5,69,2),(4,95,5),
                    (31,108,8),(80,88,3),(93,114,4),
                    (105,139,5),(72,158,5),(61,137,6),
                    (53,122,6),(72,114,7),(75,127,7)],
                   [3.1,3.25,4.2,5.4,4.65,4.3,3.4,2.4,1.9])
        self.oval(75,127,7,3.94,3.94,3.38,'gold')
        self.stalk([(28,120,5),(36,180,8),(103,182,5),(111,137,5),
                    (122,84,5),(81,51,5),(88,14,4)],[1.7,2.4,3.25,2.5,2.4,1.5],'bronze')
        self.oval(89,29,4,4.2,6.1,4.1,'bronze')
        self.stalk([(1,165,5),(15,148,5),(69,181,4),(95,155,4)],[2.5,3.3,1.9])
        self.stalk([(12,97,5),(34,80,5),(53,95,4),(58,109,4),
                    (64,122,5),(38,130,6),(43,112,7)],[1.4,2.3,1.6,1.25])
        self.oval(43,112,7,2.1,2.1,2.1,'gold')
        self.stud(105,96,7.8,.56)
        self.stalk([(105,96,3),(100,101,4),(97,114,4),(95,119,4)],[3.5,1.4])
        self.leaf([(95,117,6),(111,134,10),(111,157,8),(88,166,3)],9.4,'brass',-.65,4)
        self.leaf([(104,132,5),(109,152,8),(123,151,6),(113,167,4)],5,'gold',.5)
        self.leaf([(105,103,7),(99,120,11),(118,128,14),(113,143,9)],7.3,'brass',.9)
        self.leaf([(18,158,5),(40,165,11),(47,157,9),(56,170,7)],6,'brass',-.55)
        self.leaf([(8,162,5),(26,166,11),(17,175,10),(49,177,6)],5,'brass',.85)
        self.leaf([(58,100,6),(76,92,9),(88,108,13),(85,119,9)],7,'gold',.57)
        self.leaf([(64,102,4),(89,90,8),(87,82,6),(91,74,3)],6.5,'brass',-1)
        self.leaf([(3,51,6),(6,68,12),(30,77,8),(17,94,5)],6,'brass',-.55)
        self.leaf([(5,53,6),(5,67,13),(32,64,5),(25,80,5)],4.6,'gold',.65)
        # A low lateral stem holds the forewing from behind.
        self.stalk([(89,27,4),(99,23,5),(121,4,5),(108,-31,5),
                    (96,-60,5),(71,-64,6),(85,-95,5),
                    (91,-109,6),(114,-101,5),(106,-84,5),
                    (103,-76,5),(93,-82,6),(97,-88,7)],
                   [2.,3.7,4.6,3.7,3.4,3.1,2.9,1.3],'bronze')
        self.oval(97,-88,7,2.84,2.84,2.82,'gold',14)
        self.leaf([(102,-36,6),(119,-15,11),(101,1,13),(111,14,5)],8,'brass',.84,4)
        self.leaf([(103,-44,7),(111,-28,11),(125,-27,9),(117,-7,4)],5.4,'brass',-.92)
        self.leaf([(85,-78,5),(91,-61,13),(113,-62,9),(114,-39,6)],7,'brass',.55)
        self.leaf([(84,-69,5),(86,-69,8),(108,-69,8),(111,-76,7)],5,'gold',.66)
        # Interlaced stems return to the bottom ferrule.
        self.stalk([(4,-5,9),(5,-54,5),(5,-83,5),(25,-107,5),
                    (48,-135,6),(106,-102,4),(105,-143,4),
                    (104,-173,5),(62,-164,4),(70,-143,4),
                    (75,-132,5),(88,-139,6),(83,-147,7)],
                   [3.2,2.8,4,4.5,4.4,3.85,3.3,2.7,2.1])
        self.oval(83,-147,7,3.88,3.88,3.7,'gold')
        self.stalk([(0,-157,5),(34,-139,7),(48,-165,5),(91,-164,5),
                    (121,-163,4),(118,-109,3),(105,-96,4)],[3,2.4,3.2,2,1.9],'bronze')
        self.stalk([(3,-137,7),(24,-153,6),(60,-143,4),(56,-111,5)],[2.7,2.,4.7])
        self.stud(106,-116,8,-.25)
        self.leaf([(102,-122,5),(87,-143,5),(119,-149,13),(93,-169,4)],9,'brass',-.79,4)
        self.leaf([(105,-133,5),(116,-144,9),(111,-150,12),(118,-158,5)],4.8,'gold',.65,2)
        self.leaf([(76,-116,5),(61,-121,13),(74,-135,11),(58,-141,8)],6,'brass',.66)
        self.leaf([(76,-110,4),(77,-111,10),(52,-114,7),(65,-92,5)],6.4,'brass',-.78)
        self.leaf([(33,-146,6),(35,-158,7),(67,-157,9),(75,-171,6)],8.7,'brass',.61,4)
        self.leaf([(47,-153,6),(33,-157,7),(53,-174,9),(30,-177,4)],6.2,'brass',-.59,3)
        self.leaf([(36,-118,6),(18,-111,12),(30,-94,8),(21,-79,6)],6.52,'gold',.8,4)
        self.leaf([(5,-63,6),(8,-75,10),(30,-74,9),(28,-62,7)],4.4,'brass',-.8)
        self.stalk([(1,-89,6),(0,-116,11),(48,-105,9),(13,-157,7),
                    (5,-165,4),(3,-172,5),(0,-179,5)],[2,4,3.4,2.6,1.4])
        self.leaf([(3,-151,9),(14,-156,13),(25,-151,12),(23,-168,8)],5.5,'gold',.9)
        self.sides=1
        self.jewel(0,-130,9,10,16,'peacock',large=True)
        self.oval(0,-100,9,3.1,3.1,3.1,'gold')
        self.oval(0,-157,7,4.5,4.5,4.5,'gold')
        self.oval(0,-172,4,8,8,2.7,'bronze')
        self.ring(0,-172,5,8,8,1.3)
        self.star(0,-172,8,15)


def build(m,*,glazes=None):
    g=Garden()
    g.insect()
    g.garden()
    g.cast(m,glazes)


def flatten():
    """Press both ornaments into 1.5 units of relief above the leather.

    The centre line, material slots and front silhouette stay registered.
    Scaling the instances lets Cycles transform normals and trace the new
    shadows. The backs still seat slightly below the leather surface.
    """
    import bpy
    for obj in bpy.context.scene.objects:
        if obj.get('nocturne_mount'):
            obj.scale.z=1.5/43.76
