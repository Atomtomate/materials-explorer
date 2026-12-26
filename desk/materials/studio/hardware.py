"""Cast hardware for the astronomical cabinet.
All profiles are in cabinet units. XY is the face, positive Z out of the drawer.
"""
from math import sin, cos, pi, tau, asin, radians
import bpy
from mathutils import Vector

def cubic(start, *nodes, n=14):
    a=Vector(start)
    out=[a]
    for j in range(0,len(nodes),3):
        b,c,d=map(Vector,nodes[j:j+3])
        for i in range(1,n+1):
            t=i/n
            u=1-t
            out.append(u*u*u*a+3*u*u*t*b+3*u*t*t*c+t*t*t*d)
        a=d
    return out


class Casting:
    # Batch small scored, raised and pierced details to avoid many dependency nodes.
    def __init__(self,x):
        self.x=x
        self.v=[]
        self.f=[]
        self.names=[]
        self.smooth=[]
        self.mats=[]
    def face(self,inds,mat,smooth=True):
        self.f.append(inds)
        if mat not in self.mats: self.mats.append(mat)
        self.names.append(self.mats.index(mat))
        self.smooth.append(smooth)
    def finish(self,m,name,angle=0):
        mesh=bpy.data.meshes.new(name)
        mesh.from_pydata([(x,y-130,z-26) for x,y,z in self.v],[],self.f)
        for ma in self.mats: mesh.materials.append(m[ma])
        mesh.polygons.foreach_set('use_smooth',self.smooth)
        mesh.polygons.foreach_set('material_index',self.names)
        mesh.update()
        ob=bpy.data.objects.new(name,mesh)
        bpy.context.collection.objects.link(ob)
        ob.location=(self.x,130,26)
        ob.rotation_euler.x=-radians(angle)
        return ob
    def loft(self,rings,mat,close=False):
        n=len(rings[0])
        base=len(self.v)
        for r in rings:
            self.v.extend(r)
        for i in range(len(rings)-1+int(close)):
            a=base+i*n
            b=base+((i+1)%len(rings))*n
            col=mat if isinstance(mat,str) else mat[i]
            for k in range(n):
                h=(k+1)%n
                self.face((a+k,a+h,b+h,b+k),col)
        if not close:
            self.face(tuple(range(base+n-1,base-1,-1)),mat if isinstance(mat,str) else mat[0],False)
            a=base+(len(rings)-1)*n
            self.face(tuple(range(a,a+n)),mat if isinstance(mat,str) else mat[-1],False)
    def turn(self,center,profile,mat,n=48,lobes=0,ripple=0,axis='z',close=False):
        # Ordered travelling cuts on a lathe, including stepped returns and lips.
        x,y,z=center
        rings=[]
        for r,h in profile:
            ring=[]
            for j in range(n):
                a=tau*j/n
                k=r*(1+ripple*cos(lobes*a))
                u,v=cos(a)*k,sin(a)*k
                ring.append((x+h,y+u,z+v) if axis=='x' else (x+u,y+v,z+h))
            rings.append(ring)
        self.loft(rings,mat,close)
    def bead(self,x,y,z,r,mat='gold',d=1,n=14):
        self.turn((x,y,z),[(r*cos(a*.48*pi/4),r*d*sin(a*.48*pi/4)) for a in range(-4,5)],mat,n=n)
    def mould(self,x,y,z,r,t,mat='gold',n=56):
        self.turn((x,y,z),[(r+t*cos(tau*i/10),t*sin(tau*i/10)) for i in range(10)],mat,n=n,close=True)
    def sweep(self,pts,width,mat='brass',depth=1,n=12,reed=0,phase=0):
        pts=list(map(Vector,pts))
        rings=[]
        for i,p in enumerate(pts):
            tangent=(pts[min(len(pts)-1,i+1)]-pts[max(i-1,0)]).normalized()
            N=Vector((-tangent.y,tangent.x,0)).normalized()
            B=tangent.cross(N)
            t=i/(len(pts)-1)
            w=width(t) if callable(width) else width
            ring=[]
            for j in range(n):
                a=tau*j/n
                k=w*(1+reed*cos(8*a+phase*t))
                ring.append(tuple(p+k*(cos(a)*N+depth*sin(a)*B)))
            rings.append(ring)
        self.loft(rings,mat)
    def leaf(self,ctrl,width,mat='brass',depth=3):
        # Fold a sheet over a main rib. Hollow the side planes to catch a broad light.
        pts=cubic(*ctrl,n=21)
        rings=[]
        vein=[]
        for i,p in enumerate(pts):
            tangent=(pts[min(i+1,len(pts)-1)]-pts[max(i-1,0)]).normalized()
            N=Vector((-tangent.y,tangent.x,0)).normalized()
            B=tangent.cross(N)
            t=i/(len(pts)-1)
            w=max(.025,sin(pi*t)**.7*(1.15-.4*t))
            ring=[]
            for s,h in [(-1,0),(-.78,-.42),(0,-.8),(.78,-.42),(1,0),(.96,.2),(.62,.27),(.17,.79),(0,1.08),(-.15,.84),(-.68,.22),(-.95,.18)]:
                ring.append(tuple(p+w*(s*width*N+h*depth*B)))
            rings.append(ring)
            vein.append(tuple(p+B*w*depth*1.03))
        self.loft(rings,mat)
        self.sweep(vein,lambda t:.08+.45*sin(pi*t)**.5,'gold',n=7)
    def sun(self,x,y,z,r,mat='gold',n=8):
        v=len(self.v)
        self.v.append((x,y,z+r*.35))
        for i in range(2*n):
            a=pi*i/n
            k=r*(.32 if i%2 else (.72 if i%4 else 1))
            self.v.append((x+k*cos(a),y+k*sin(a),z+(0 if i%2 else .22)))
        for i in range(2*n):
            self.face((v,v+1+i,v+1+(i+1)%(2*n)),mat if i%2 else 'brass',False)
        self.face(tuple(range(v+2*n,v,-1)),'bronze',False)
    def screw(self,x,y,z,r,theta):
        # A real kerf. Each half has a straight wall, a rolled edge and a low dome.
        c,s=cos(theta),sin(theta)
        self.turn((x,y,z),[(r*1.12,-.7),(1.12*r,.1),(1.08*r,.35),(.02,.35)],'black')
        self.mould(x,y,z+.28,r*1.12,.65,'bronze')
        self.turn((x,y,z),[(r,0),(r,.94),(.03,.94)],'bronze')
        for side in (-1,1):
            rings=[]
            for w,gap,h in [(1,.126,.90),(1,.126,1.9),(.98,.126,2.4),(.94,.126,2.7),(.88,.16,2.92),(.5,.16,3.54),(.24,.16,3.68)]:
                a=asin(gap/w)
                ring=[]
                for i in range(25):
                    q=a+(pi-2*a)*i/24
                    u,v=side*r*w*cos(q),side*r*w*sin(q)
                    ring.append((x+c*u-s*v,y+s*u+c*v,z+h))
                rings.append(ring)
            self.loft(rings,['bronze','brass','gold','brass','brass','brass'])


def trunnion(a,side,index):
    x=side*102
    y=130
    # Low scalloped rosette and a crown of radial gadroons.
    a.turn((x,y,0),[(27.3,-.6),(27.5,1.8),(26.6,3.4),(25.7,3.8),(23.8,4.1),(21.2,4.2)],['bronze','brass','gold','bronze','brass'],n=112,lobes=14,ripple=.09)
    a.turn((x,y,0),[(24,3),(23.7,4.8),(22,5.5),(19.9,6.1),(.1,6.1)],'bronze')
    for j in range(14):
        b=tau*j/14
        cx,sy=cos(b),sin(b)
        point=lambda t,z:(x+cx*t,y+sy*t,z)
        a.leaf([point(14.5,6),point(18,6),point(23,5),point(27.5,3.9)],3.3,'brass',2)
    a.mould(x,y,6.5,18.3,.86)
    a.turn((x,y,0),[(17.9,4),(17.9,6.8),(17,8.7),(14.6,9.2),(13.8,10.3),(13,11.8),(12,12.4),(12,14.2),(10,15.2),(8.2,18),(7.5,21)],['bronze','brass','brass','bronze','gold','gold','brass','bronze','brass','brass'])
    a.mould(x,y,10.1,14.7,.84,'gold')
    # A pierced barrel facing the matching barrel across the drawer.
    a.turn((x,y,26),[(5.35,-10),(8,-10),(9,-9.6),(10.8,-7.2),(11.6,-4.8),(11.8,0),(11.6,4.8),(10.8,7.2),(9,9.6),(8,10),(5.35,10),(5.35,9)],['bronze','gold','brass','brass','bronze','bronze','brass','brass','gold','bronze','black','black'],axis='x',close=True)
    for end in (-1,1):
        a.turn((x+end*8,y,26),[(9.3,-1),(10.4,-.7),(10.6,0),(10.4,.7),(9.3,1)],'gold',axis='x',close=True)
    a.turn((x,y,36),[(8,-2.6),(8.1,-.2),(7.8,1.2),(7.2,1.7),(.1,1.7)],'brass')
    a.screw(x,y,37.6,6.1,(1.17 if side==1 else -.56)+index*.67)


def back(a):
    # A dial in miniature. Its central ornament appears between two true piercings.
    a.turn((0,129,0),[(29,-.5),(29,2.4),(28.3,3.8),(27.5,4.5),(26,4.9),(24,5.1),(22.5,5.3)],['bronze','brass','gold','bronze','bronze','brass'],n=96,lobes=12,ripple=.055)
    a.mould(0,129,5.2,25.8,1.16,'brass')
    a.turn((0,129,0),[(24,4),(24,6),(23,7),(22.5,7.2),(20.5,7.2),(20.4,6.5),(1,6.5)],'bronze')
    a.turn((0,129,0),[(21,6),(20.8,7.4),(17,8.1),(9,8.55),(.1,8.6)],'enamel',n=64)
    a.mould(0,129,7.4,21.5,.87,'gold')
    for j in range(28):
        t=tau*j/28
        a.bead(23.8*cos(t),129+23.8*sin(t),6.6,1.26,'brass',n=9)
    a.sun(0,129,8.2,19.5)
    a.mould(0,129,13,4.4,.9)
    a.bead(0,129,13.1,3.9,'ruby',n=26)
    for s in (-1,1):
        def at(x,y,z=4): return (s*x,y,z)
        def path(*ctrl):
            return [at(*point) for point in ctrl]
        # S scrolls. Leave the centers open to expose a strip of the wood.
        vine=cubic(*path((19,114),(36,98),(82,102),(80,130),(79,151),(48,155),(45,136),(43,122),(60,119),(63,129),(64,135),(57,138),(55,134)))
        a.sweep(vine,lambda t:3.85-1.6*t,'brass',n=14)
        a.sweep([(x,y,z+2.55) for x,y,z in vine],.94,'gold',n=8)
        a.bead(*at(55,134,5.2),3.7,'brass')
        a.sweep(cubic(*path((16,145),(32,133),(30,155),(48,156),(64,157),(74,138),(92,143))),lambda t:3.35-1.35*t,'bronze')
        a.sweep(cubic(*path((22,128),(34,125),(39,111),(54,109),(74,106),(83,96),(92,106))),2.88,'bronze')
        for ctrl,w in [
            (((20,145,5),(21,153,6),(30,162,6),(41,164.4,3.7)),6),
            (((23,142,6),(36,151,7),(49,162,9),(68,149,4)),5.9),
            (((25,138,6),(34,141,7),(42,150,9),(52,149,5)),4.25),
            (((22,125,5),(39,121,7),(34,133,8),(42,138,4)),4.6),
            (((21,115,5),(34,120,7),(39,114,10),(52,113,6)),5.5),
            (((41,108,5),(56,106,9),(63,106,6),(73,118,5)),4),
            (((57,109,4),(73,98,8),(79,113,8),(91,105,4)),5),
            (((74,120,5),(74,138,9),(83,146,7),(89,150,5)),4.2),
            (((110,113,2),(127,105,7),(128,121,7),(143,130,2)),6),
            (((111,145,2),(127,153,7),(130,137,8),(143,130,2)),6),
            (((124,130,4),(129,136,9),(135,129,8),(143,130,3)),4.5),
        ]:
            a.leaf(path(*ctrl),w)
        a.bead(*at(34,130,5),3.5,'brass')
    for sign in (-1,1):
        a.leaf([(0,129+sign*t,z) for t,z in [(24,4),(28,8),(33,8),(36,3)]],5)

def bail(a):
    for s in (-1,1):
        # The pin runs through each open journal. Roll out from the turned grip.
        a.turn((102*s,130,26),[(4.9,-12),(4.9,12)],'steel',axis='x')
        cap=[(3,-3.2),(6,-2.5),(7,-1.7),(7,.5),(6,2.4),(.2,3.5)]
        a.turn((115*s,130,26),[(r,s*t) for r,t in cap[::s]],'brass',axis='x')
        def at(x,y,z):
            return (s*x,y,z)
        path=cubic(at(36,56,35),at(59,56,35),at(74,61,34),at(85,77,32),
            at(97,95,31),at(75,109,27),at(77,122,26),
            at(78,128,26),at(81,130,26),at(91,130,26),n=18)
        def width(t):
            return 5.1+4.4*(1-t)**2+ 2.8*sin(pi*min(t*1.41,1))**2
        a.sweep(path,width,'brass',n=32,reed=.073,phase=-3.2)
        ridge=[]
        for i,p in enumerate(path):
            q=i/(len(path)-1)
            ridge.append((p.x,p.y,p.z+.98*width(q)))
        a.sweep(ridge,lambda t:.43+.76*sin(t*pi),'gold',n=9)
        # A pair of small reverse scrolls and a high acanthus shoulder.
        scroll=cubic(*[at(*p) for p in [
            (60,58,34),(81,50,36),(103,61,36),(102,74,34),
            (101,84,34),(90,84,35),(91,76,37),
            (91,72,37),(96,72,38),(96,75,38)]],n=11)
        a.sweep(scroll,lambda t:3.88-2.19*t,'brass',n=12)
        a.sweep([(x,y,z+3.1-1.6*i/33) for i,(x,y,z) in enumerate(scroll)],.76,'gold',n=8)
        a.bead(*at(96,75,38.5),2.65,'brass')
        for ctrl,w,mat in [
            (((55,59,39),(65,66,42),(57,76,42),(76,77,34)),5.4,'brass'),
            (((57,58,39),(75,69,44),(67,75,43),(87,87,38)),7.3,'brass'),
            (((59,56,39),(80,52,39),(76,68,43),(95,67,37)),5.2,'brass'),
            (((69,62,39),(89,67,47),(97,81,40),(88,93,37)),5.9,'brass'),
            (((84,79,39),(92,96,44),(71,103,39),(78,117,32)),5.9,'brass'),
            (((82,78,40),(77,88,41),(71,86,42),(73,98,36)),5,'brass'),
            (((80,96,35),(80,103,41),(89,106,38),(81,114,31)),4.3,'brass')
        ]:
            a.leaf([at(*p) for p in ctrl],w,mat,3.35)
        # Turn a deep tulip profile just above the grip. The ring planes tilt
        # away from the straight center to follow the tangent of the arm.
        cuts=[(-5,8),(-4.3,10.2),(-3.2,11),(-2.2,11),(-1.5,9.3),(-1,8.85),(1,8.75),(2.4,9.2),(3.8,11.3),(4.5,13.4),(5.4,14.4),(6.35,14.65),(7,13.5),(7.7,12.5),(8.2,13),(9,13.7),(10.1,13.2),(11,11.2),(11.3,8.1)]
        rings=[]
        for d,r in cuts:
            ring=[]
            for j in range(72):
                q=s*tau*j/72
                k=r*(1+max(d-1,0)*.006*cos(q*12))
                ring.append(at(53+.967*d-.255*k*cos(q),57.2+.255*d+.967*k*cos(q),34.8+k*sin(q)))
            rings.append(ring)
        a.loft(rings,['bronze','brass','gold','brass','bronze','bronze','copper','brass','brass','gold','gold','brass','bronze','bronze','brass','gold','brass','bronze'])
        # Separate collar, flanges and a pair of narrow copper bands.
        for start,radius,z,y in [(86,6.6,26,130),(48,10.6,35,56.6)]:
            center=at(start,y,z)
            a.turn(center,[(radius*.75,-4.75),(radius*.91,-4.75),(radius,-4),(radius,-3.3),(radius*.86,-2.3),(radius*.9,-.85),(radius*.9,.85),(radius*.86,2.3),(radius,3.3),(radius,4),(radius*.91,4.75),(radius*.75,4.75)],['bronze','gold','brass','gold','bronze','copper','bronze','gold','brass','gold','bronze'],axis='x')
    # A gadrooned barrel with a slightly swollen center.
    a.turn((0,56,35),[(8,-46),(11,-41),(11.3,-37),(10.7,-32),(11,-28),(12.3,-22),(13,-15),(13.5,-8),(13.6,0),(13.5,8),(13,15),(12.3,22),(11,28),(10.7,32),(11.3,37),(11,41),(8,46)],'brass',n=96,lobes=12,ripple=.062,axis='x')
    for s in (-1,1):
        a.turn((s*37.5,56,35),[(10,-6),(11.4,-5.7),(12.3,-5),(12.4,-4.2),(11.9,-3.6),(11.9,-2.5),(13.2,-2),(14,-1),(14,1),(13.2,2),(11.9,2.5),(11.9,3.6),(12.4,4.2),(12.3,5),(11.4,5.7),(10,6)],['bronze','gold','brass','gold','bronze','bronze','brass','gold','brass','bronze','bronze','gold','brass','gold','bronze'],axis='x')
    # Light scoring leaves room for a hand-polished patch.
    for i in (-26,-23,23,26):
        a.turn((i,56,35),[(10,-.95),(12.34,-.64),(12.65,0),(12.34,.64),(10,.95)],'gold',n=72,lobes=12,ripple=.062,axis='x')


def plaque(a):
    def outline(d,z):
        # Profile offset around a scallop at each corner.
        X=184-d
        Y=44-d
        R=16+d*.17
        q=[(X,0),(X,13-d*.59),(X-2,15-d*.59),(X-9,16-d*.59),(X-12,20-d*.69)]
        cx=X-12
        q.append((cx,Y-R))
        for j in range(1,11):
            angle=pi*.50*j/10
            q.append((cx-R*sin(angle),Y-R*cos(angle)))
        q.extend([(cx-R-6,Y),(cx-R-7,Y-.86),(cx-R-10,Y-.86),(cx-R-11,Y),(0,Y)])
        # Keep the outline counterclockwise in front elevation.
        top=q+[(-x,y) for x,y in reversed(q[:-1])]
        return [(x,y+103,z) for x,y in top+[(x,-y) for x,y in reversed(top[1:-1])]]
    shapes=[(0,-.7),(0,2.7),(.7,3.8),(1.6,4.1),(2.7,4.18),(3.3,4.25),(3.8,5.4),(4.5,6.6),(5.4,7.2),(6.1,7.5),(7.5,7.52),(8.3,7.2),(9.5,6.1),(9.9,5.8),(11.2,5.8),(11.45,6.31),(11.9,6.45),(12.7,6.47),(12.9,6.1),(13.22,5.93),(13.7,5.95),(14.1,6.35),(14.7,6.42)]
    a.loft([outline(*q) for q in shapes],['bronze','brass','brass','bronze','bronze','bronze','brass','gold','gold','brass','brass','bronze','bronze','bronze','brass','gold','gold','bronze','bronze','bronze','brass','plaque'])
    for s in (-1,1):
        x=s*154
        a.turn((x,103,0),[(16.6,5),(16.7,6.8),(15.8,7.5),(14.6,7.8),(14.3,8.5),(13.8,9.3),(13,9.6),(12,9.5),(11.3,9),(10.9,8.2),(2,8.2)],['bronze','brass','bronze','brass','brass','gold','gold','bronze','bronze','bronze'],n=72,lobes=8,ripple=.056)
        a.screw(x,103,8.2,9.3,1.04 if s>0 else -.42)
        for parity in (-1,1):
            # Paired lancet leaves curl around, clear of the inscription.
            a.leaf([(s*x,103+parity*y,z) for x,y,z in [(143,11,6.5),(142,16,8.5),(131,14,9),(129,23,6.8)]],3.7,'brass',1.45)
            a.sweep(cubic(*[(s*x,103+parity*y,6.47) for x,y in [(141,10),(127,7),(131,22),(116,22),(111,22),(109,18),(112,16)]]),lambda t:1.04-t*.53,'bronze',n=10)
            a.bead(s*112,103+parity*16,6.57,1.5,'brass')
        a.sun(s*127,103,6.15,8,'bronze',4)


def register_grip(obj):
    """Keep pits on the grip when it spins. Use the same coordinates it
    would have had in world space with the handle hanging at rest."""
    for i,base in enumerate(obj.data.materials):
        if not base.node_tree: continue
        mat=base.copy()
        tree=mat.node_tree
        pos=[link for link in tree.links if link.from_node.type=='NEW_GEOMETRY' and link.from_socket.name=='Position']
        if not pos:
            bpy.data.materials.remove(mat)
            continue
        obj.data.materials[i]=mat
        mat.name=base.name+' · grip'
        local=tree.nodes.new('ShaderNodeTexCoord').outputs['Object']
        pos0=tree.nodes.new('ShaderNodeVectorMath')
        pos0.operation='ADD'
        tree.links.new(local,pos0.inputs[0])
        pos0.inputs[1].default_value=obj.location
        for link in pos:
            tree.links.new(pos0.outputs[0],link.to_socket)
        # Hands burnish the middle. The oxide atlas stores verdigris in G,
        # whereas the new brass response map uses G for roughness.
        def link_scalar(op,a,b):
            node=tree.nodes.new('ShaderNodeMath')
            node.operation=op
            tree.links.new(a,node.inputs[0])
            node.inputs[1].default_value=b
            return node.outputs[0]
        xyz=tree.nodes.new('ShaderNodeSeparateXYZ')
        tree.links.new(local,xyz.inputs[0])
        x=link_scalar('ABSOLUTE',xyz.outputs['X'],0)
        t=link_scalar('ADD',link_scalar('MULTIPLY',x,.031),.14)
        t=link_scalar('MINIMUM',t,1)
        if 'Deposit' in tree.nodes:
            mask=tree.nodes['Deposit'].inputs[0]
            contact=tree.nodes.new('ShaderNodeMath')
            contact.operation='MULTIPLY'
            tree.links.new(mask.links[0].from_socket,contact.inputs[0])
            tree.links.new(t,contact.inputs[1])
            tree.links.new(contact.outputs[0],mask)
        elif any(n.type=='TEX_IMAGE' and n.image and n.image.filepath.endswith('rub-data.png') for n in tree.nodes):
            # The centre of a moving handle loses oxide fastest.
            bs=tree.nodes.get('Principled BSDF')
            for name,rgb in [('Base Color',(.68,.51,.24,1)),('Metallic',(.99,.99,.99,1))]:
                slot=bs.inputs[name]
                mix=tree.nodes.new('ShaderNodeMixRGB')
                tree.links.new(t,mix.inputs[0])
                mix.inputs[1].default_value=rgb
                tree.links.new(slot.links[0].from_socket,mix.inputs[2])
                tree.links.new(mix.outputs[0],slot)
        for node in list(tree.nodes):
            if node.type!='SEPARATE_COLOR': continue
            src=next((e.from_node for e in node.inputs[0].links if e.from_node.type=='TEX_IMAGE'),None)
            if not src or not src.image: continue
            atlas=src.image.filepath.replace('\\','/').lower().split('/')[-1]
            if atlas=='oxide.png':
                wear=t
            elif atlas in ('response.png','metal-maps.png','rub-data.png'):
                wear=link_scalar('ADD',link_scalar('MULTIPLY',t,.28),.72)
            else:
                continue
            green=node.outputs[1]
            targets=[e.to_socket for e in green.links]
            mul=tree.nodes.new('ShaderNodeMath')
            mul.operation='MULTIPLY'
            tree.links.new(green,mul.inputs[0])
            tree.links.new(wear,mul.inputs[1])
            for dest in targets:
                tree.links.new(mul.outputs[0],dest)


def build(m,angle=0,*,handles=None,plaque_materials=None):
    """angle=0 hangs the bail down. Positive angles lift it towards camera."""
    objects=[]
    for i,origin in enumerate((233.5,966.5)):
        stock,lift=handles[i] if handles is not None else (m,angle)
        fixed=Casting(origin)
        back(fixed)
        for side in (-1,1): trunnion(fixed,side,i)
        objects.append(fixed.finish(stock,'Trunnions and pierced star · '+str(i+1)))
        moving=Casting(origin)
        bail(moving)
        objects.append(moving.finish(stock,'Swinging grip · '+str(i+1),lift))
        register_grip(objects[-1])
    label=Casting(600)
    plaque(label)
    objects.append(label.finish(plaque_materials or m,'Music · solid brass cartouche'))
    return objects


def check_joints(angles=(*range(0,81,10),63)):
    """Optional geometry check. No scene objects or material graphs needed."""
    from mathutils import Matrix
    from mathutils.bvhtree import BVHTree
    class TestPiece(Casting):
        def __init__(self):
            super().__init__(0)
            self.bounds=[(0,0)]
        def loft(self,*args,**kwargs):
            super().loft(*args,**kwargs)
            self.bounds.append((len(self.v),len(self.f)))
        def sun(self,*args,**kwargs):
            super().sun(*args,**kwargs)
            self.bounds.append((len(self.v),len(self.f)))
        def groups(self):
            # First reject disjoint bounding boxes. Test the actual triangles
            # for the remaining pairs, including folded leaves and screw heads.
            previous=[]
            labels=list(range(len(self.bounds)-1))
            for i,((v0,f0),(v1,f1)) in enumerate(zip(self.bounds,self.bounds[1:])):
                vertices=self.v[v0:v1]
                faces=[tuple(k-v0 for k in f) for f in self.f[f0:f1]]
                box=[(min(q),max(q)) for q in zip(*vertices)]
                tree=BVHTree.FromPolygons(vertices,faces)
                for j,(other,prior) in enumerate(previous):
                    if labels[i]==labels[j]: continue
                    if any(c>b or d<a for (a,b),(c,d) in zip(box,other)): continue
                    if tree.overlap(prior):
                        labels=[labels[i] if label==labels[j] else label for label in labels]
                previous.append((box,tree))
            return len(previous),len(set(labels))
    mount,handle,plate=TestPiece(),TestPiece(),TestPiece()
    back(mount)
    for sign in (-1,1): trunnion(mount,sign,0)
    bail(handle)
    plaque(plate)
    fixed=BVHTree.FromPolygons(mount.v,mount.f)
    collisions={}
    shift=Matrix.Translation((0,130,26))
    for degrees in angles:
        matrix=shift@Matrix.Rotation(-radians(degrees),4,'X')@shift.inverted()
        moving=BVHTree.FromPolygons([matrix@Vector(p) for p in handle.v],handle.f)
        collisions[degrees]=len(moving.overlap(fixed))
    return dict(mount=mount.groups(),grip=handle.groups(),plaque=plate.groups(),
                collisions=collisions)

