"""Joinery and upholstery. One drawing unit is 1/1200 of the instrument width."""
from math import sin,cos,pi,sqrt
from random import Random
import bpy
import studio as s
from alloy import Graph

def ground(m,finish,*,hide=None,roughness=.58):
    m['ebony']=s.solid('Ebonised walnut',(.019,.007,.004),0,.38,.28)
    m['silk']=s.solid('Waxed linen',(.33,.125,.042),0,.6)
    m['wood']=s.solid('Shellac on walnut',(.113,.035,.012),0,.34,.34)
    m['hide']=s.solid('Forest goatskin',(.008,.037,.026),0,.58)
    if finish=='new':return
    g=Graph(m['wood'])
    uv=g.pos2((1/1200,0,0),(0,1/720,0))
    c=g.tex('wood',uv,True)
    h,r,v=g.rgb(g.tex('woodwork',uv))
    if finish in ('blend','grown','burl','joiner','maple'):
        real=finish!='grown'
        kind='timber' if finish=='blend' else 'grain-'+finish
        c=g.tex(kind if real else 'veneer/color',uv,True)
        h,r,v=g.rgb(g.tex(kind+'-maps' if real else 'veneer/response',uv))
    if finish=='oxblood': c=g.mix(.77,c,(.245,.24,.31,1),'MULTIPLY')
    g.put('Base Color',c)
    g.put('Roughness',g.lin(r,.74,.162))
    g.put('Coat Roughness',g.lin(r,.77,.036))
    g.put('Coat Weight',g.lin(v,.47,.02))
    g.put('Specular IOR Level',.25)
    g.bump(h,1.3,.52,True)
    if finish in ('blend','grown','burl','joiner','maple'):
        # Turn the grain along the stiles independently of the horizontal rails.
        stile=m['wood'].copy()
        stile.name='Quarter turn · stile stock'
        for node in stile.node_tree.nodes:
            if node.type=='VECT_MATH' and node.operation=='DOT_PRODUCT':
                d=node.inputs[1].default_value
                d[0],d[1]=-d[1],d[0]
        m['stile']=stile
    g=Graph(m['hide'])
    uv=g.pos2((1/1080,0,0),(0,1/458,0),(-60/1080,-203/458))
    c=g.tex('leather',uv,True)
    h,r,v=g.rgb(g.tex('leatherwork',uv))
    if hide=='oxblood' or (hide is None and finish=='oxblood'):
        m['hide'].name='Oxblood goatskin'
        red,green,blue=g.rgb(c)
        c=g.node('CombineColor',g.lin(green,1.83,.008),g.lin(red,.45,0),g.lin(blue,.31,.003)).outputs[0]
    g.put('Base Color',g.mix(v,c,(.83,.463,.122,1)))
    g.put('Metallic',v)
    # Keep the grain's local variation around the requested surface finish.
    if roughness!=.58:
        r=g.math('MINIMUM',g.math('MAXIMUM',g.math('ADD',r,roughness-.58),.02),1.)
    g.put('Roughness',r)
    g.put('Specular IOR Level',.28)
    g.put('Sheen Weight',.046)
    g.bump(h,1.69,.62)

def frames(name,outer,profile,m):
    left,bottom,right,top=outer
    # Stack mitred loops inwards. Each land can be a different inlaid strip.
    v=[];f=[];ids=[]
    for i,step in enumerate(profile):
        d,z,*material=step
        v.extend([(left+d,bottom+d,z),(right-d,bottom+d,z),(right-d,top-d,z),(left+d,top-d,z)])
        if i:
            for j in range(4):
                a=(i-1)*4+j;b=(i-1)*4+(j+1)%4
                f.append((a,b,b+4,a+4));ids.append(material[0] if material else 'wood')
    o=s.mesh(name,v,f,None)
    slots=list(dict.fromkeys(ids))
    for k in slots:o.data.materials.append(m[k])
    for p,k in zip(o.data.polygons,ids):p.material_index=slots.index(k)
    return o

def pad(m):
    # The perimeter falls away under the wooden rebate.
    s.box('Hide · rolled over the edge',(600,432,-10),(1080,458,20),m['hide'],7)
    rnd=Random(87)
    for center,axis,n in [((600,209.6),(1,0),137),((600,654.4),(1,0),137),((66.6,432),(0,1),56),((1133.4,432),(0,1),56)]:
        path=bpy.data.curves.new('Lockstitch','CURVE');path.dimensions='3D'
        path.bevel_depth=.52;path.bevel_resolution=1
        for i in range(n):
            t=(i-(n-1)*.5)*7.65
            sp=path.splines.new('POLY');sp.points.add(4)
            for p,k in zip(sp.points,(-1,-.8,0,.8,1)):
                a=t+3.45*k;b=.26*k+rnd.uniform(-.135,.135)
                p.co=(center[0]+a*axis[0]+b*axis[1],center[1]+a*axis[1]-b*axis[0],.22-.83*k**4,1)
        path.materials.append(m['silk'])
        bpy.context.collection.objects.link(bpy.data.objects.new('Waxed stitch',path))

def inlay(m):
    # The four point lozenges are separate pieces of ebony, copper and gilt metal.
    for y in (692,):
        for x in (186,1014):
            for j in range(-4,5):
                cx=x+25*j
                for r,z,k in ((1,9.33,'ebony'),(.79,9.56,'copper'),(.47,9.8,'ebony')):
                    v=[(cx+12*r,y,z),(cx,y+6.6*r,z),(cx-12*r,y,z),(cx,y-6.6*r,z),(cx,y,z+.25)]
                    s.mesh('Lozenge',v,[(i,(i+1)%4,4) for i in range(4)],m[k])
                if j%2==0:s.ball('Pin',(cx,y,10),(1.2,1.2,1.2),m['gold'],12)

def columns(m):
    # Fluted pilasters with turned bands, on separate plinths.
    for x in (33,1167):
        s.box('Stile',(x,439,-22),(64,556,49),m['wood'],2.3)
        for side in (-1,1):
            s.box('String',(x+side*25.8,441,3.8),(1.7,535,2.4),m['brass'],.7)
            s.box('String',(x+side*28,441,3.3),(.72,535,1.1),m['ebony'],.27)
        # Real changes of section from a flared foot to a reeded shaft.
        vals=[(200,20,0),(204,20,0),(206,23,0),(210,23,0),(212,21,0),(214,17,0),(216,16,0),(221,16,0),(223,18,0),(224,20,0),(228,21,0),(231,21,0),(234,19,0),(235,17,0),(237,19,0),(240,20,0),(243,19,0),(245,16,0),(249,15.2,0),(253,15.5,0),(258,16,1),(264,16,2.1),(275,16,2.1),(388,17.4,2.1),(438,17.6,2.1)]
        vals+= [(876-y,r,t) for y,r,t in vals[-2::-1]]
        v=[];f=[];idx=[]; n=200
        for j,(y,r,t) in enumerate(vals):
            for i in range(n):
                a=i*2*pi/n
                rad=r-t*(.5+.5*cos(a*10))**.61
                v.append((x+rad*sin(a),y,6+rad*cos(a)))
                if j:
                    u=(j-1)*n+i;z=(j-1)*n+(i+1)%n
                    f.append((u,z,z+n,u+n))
                    dist=min(y,876-y)
                    idx.append(2 if 215<=dist<222 or 233<=dist<=236 else 1 if dist<=212 or 222<=dist<=234 or 236<=dist<=244 else 3 if 244<dist<250 else 0)
        shaft=s.mesh('Reeded walnut half-column',v,f,m['wood'],True)
        for k in ('brass','bronze','gold'):shaft.data.materials.append(m[k])
        for p,k in zip(shaft.data.polygons,idx):p.material_index=k
        for y in (192,688):
            s.box('Capital',(x,y,4),(53,30,31),m['wood'],3.2)
            s.box('Black line',(x,y,19),(45,24,4),m['ebony'],1.8)
            s.box('Pedestal',(x,y,21),(43,22,4),m['brass'],1.75)
            for k in range(12):
                a=pi*k/6
                p=s.ball('Petal',(x+9*cos(a),y+5*sin(a),23),(6.4,1.4,1.67),m['bronze'],12)
                p.rotation_euler[2]=a
            s.ball('Raised boss',(x,y,24),(5.4,5.4,3.7),m['gold'],24)
            s.ball('Inset garnet',(x,y,26),(3.35,3.35,3.1),m['ruby'],24)

def cabinet(m,finish,*,hide=None,roughness=.58):
    ground(m,finish,hide=hide,roughness=roughness)
    s.box('Backboard',(600,360,-47),(1730,1200,38),m['ebony'])
    for x in (-30,1230):
        s.box('Side return',(x,360,-20),(55,738,28),m['ebony'],4)
        s.box('Arris',(x,360,-6),(4,738,3),m['bronze'],1.3)
    s.box('Plinth',(600,4,-10),(1200,18,30),m['ebony'],2)
    s.box('Rail',(600,690,-11),(1200,60,40),m['wood'],3)
    s.box('Sill',(600,196,-15),(1200,21,46),m['wood'],3)
    s.box('Sill bead',(600,195,9),(1200,6,6),m['brass'],2.55)
    for i in (0,1):
        for a,b,c,k in ((2,4,0,'ebony'),(8,10,7,'wood'),(15,1.9,10,'brass'),(18,1,9.5,'ebony')):
            s.box('String',(600,720-a if i==0 else a*.68,c),(1230,b if i==0 else b*.77,8),m[k],min(b*.32,1.8))
    # Top light falls into this cove directly behind the brass bead.
    frames('Rebate',(48,188,1152,676),[(0,-26),(0,0),(2,6),(4,9),(7,10),(9,9),(10.2,6),(10.6,4,'bronze'),(11,7,'brass'),(12,8,'gold'),(13,7,'brass'),(13.6,4,'bronze'),(14,2,'ebony'),(15,1,'ebony'),(15.7,-3,'ebony')],m)
    for x in (16,1184):s.box('Foot',(x,96,-11),(31,165,42),m['wood'],3)
    s.box('Front',(600,101,-16),(1134,169,32),m['wood'],3)
    frames('Raised moulding',(34,17,1166,185),[(0,-14),(0,1),(1.5,3),(3.5,4.7),(5.6,5),(7,4.6),(8.2,3.2),(9.5,1.3),(10.2,.9),(11,.9,'bronze'),(12,2.5,'gold'),(13.5,2.5,'brass'),(14,.8,'bronze'),(15,.4,'ebony'),(16.6,1.5),(18,1.9),(19,1),(20,-1.2)],m)
    frames('Double filets',(51,34,1149,168),[(0,-.1),(0,1.4,'ebony'),(1,1.4,'ebony'),(1.3,1.6,'brass'),(2.2,1.4,'brass'),(2.7,.3,'ebony'),(3,-.1,'ebony')],m)
    columns(dict(m,wood=m.get('stile',m['wood'])))
    inlay(m)
    pad(m)


