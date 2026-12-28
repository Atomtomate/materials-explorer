"""Tide Gate | dry hoist locker. Local U,V in metres, Z absolute."""
from math import atan2, cos, sin, tau, radians
from random import Random

import bpy
from mathutils import Vector

PREFIX = "Dust · "
PHI = atan2(.98, 3.15)
SIGMA, G = .35, .50
LAYOUT = 727
MOTES, AIR, BLIND = "Cotton lint", "Dry air", "Slide"


def world(p):
    u, v, z = p
    return (-.98 + cos(PHI)*u - sin(PHI)*v, -.25 + sin(PHI)*u + cos(PHI)*v, z)


def _finish(label, color, roughness, metal=0, grain=None, transmission=0):
    mat = bpy.data.materials.new(PREFIX + label)
    mat.diffuse_color = (*color, 1)
    t = mat.node_tree
    add, link = t.nodes.new, t.links.new
    p = t.nodes["Principled BSDF"]
    p.inputs["Base Color"].default_value = (*color, 1)
    p.inputs["Roughness"].default_value = roughness
    p.inputs["Metallic"].default_value = metal
    if grain:
        low, scale, height = grain
        geom = add('ShaderNodeNewGeometry')
        vec = add('ShaderNodeVectorMath')
        vec.operation = 'MULTIPLY'
        vec.inputs[1].default_value = scale
        link(geom.outputs['Position'], vec.inputs[0])
        noise = add('ShaderNodeTexNoise')
        noise.inputs['Scale'].default_value = 1
        noise.inputs['Detail'].default_value = 3.5
        noise.inputs['Distortion'].default_value = .14
        link(vec.outputs[0], noise.inputs['Vector'])
        ramp = add('ShaderNodeValToRGB')
        a, b = ramp.color_ramp.elements
        a.position, a.color = .31, (*low, 1)
        b.position, b.color = .69, (*color, 1)
        link(noise.outputs['Fac'], ramp.inputs['Fac'])
        link(ramp.outputs['Color'], p.inputs['Base Color'])
        bump = add('ShaderNodeBump')
        bump.inputs['Strength'].default_value = .38
        bump.inputs['Distance'].default_value = height
        link(noise.outputs['Fac'], bump.inputs['Height'])
        link(bump.outputs['Normal'], p.inputs['Normal'])
        for n, x, y in ((geom,-1270,0),(vec,-1070,0),(noise,-850,0),
                        (ramp,-595,140),(bump,-420,-260)):
            n.location = x, y
    if transmission:
        thin = add("ShaderNodeBsdfTranslucent")
        thin.inputs[0].default_value = (*color, 1)
        mix = add("ShaderNodeMixShader")
        mix.inputs[0].default_value = transmission
        link(p.outputs[0], mix.inputs[1])
        link(thin.outputs[0], mix.inputs[2])
        link(mix.outputs[0], t.nodes['Material Output'].inputs['Surface'])
    return mat


def _medium():
    m = bpy.data.materials.new(PREFIX + "Unresolved dust")
    tree = m.node_tree
    tree.nodes.remove(tree.nodes['Principled BSDF'])
    n = tree.nodes.new("ShaderNodeVolumeScatter")
    n.inputs['Density'].default_value = SIGMA
    n.inputs['Color'].default_value = (1, 1, 1, 1)
    n.inputs['Anisotropy'].default_value = G
    tree.links.new(n.outputs[0], tree.nodes['Material Output'].inputs['Volume'])
    return m


class _Parts:
    """Combine independent solids by finish to keep the shared assembly light."""
    def __init__(self):
        self.bins = {}

    def shape(self, mat, pts, faces, edge=0, name=""):
        verts, polys = self.bins.setdefault((mat, edge, name), ([], []))
        k = len(verts)
        verts.extend(pts)
        polys.extend(tuple(k+i for i in f) for f in faces)

    def extrusion(self, mat, xy, bottom, top, edge=0, name=""):
        n = len(xy)
        pts = [(x,y,z) for z in (bottom,top) for x,y in xy]
        faces = [tuple(reversed(range(n))),tuple(range(n,2*n))]
        faces.extend((i,(i+1)%n,(i+1)%n+n,n+i) for i in range(n))
        self.shape(mat, pts, faces, edge, name)

    def box(self, mat, a,b,c,d, z,t, edge=0):
        self.extrusion(mat, [(a,c),(b,c),(b,d),(a,d)], z,t,edge)

    def arc(self, mat, start, end, inner, outer, z, t, edge=0, name=""):
        steps = max(2, round((end-start)/3))
        angles = [radians(start+(end-start)*i/steps) for i in range(steps+1)]
        xy = [(outer*sin(a),-outer*cos(a)) for a in angles]
        xy.extend((inner*sin(a),-inner*cos(a)) for a in reversed(angles))
        self.extrusion(mat,xy,z,t,edge,name)

    def tube(self, mat, path, r, sides=8, edge=0):
        pts, faces = [], []
        path = list(map(Vector,path))
        axis = (path[1]-path[0]).normalized()
        s = axis.orthogonal().normalized()
        for i, p in enumerate(path):
            w = (path[min(len(path)-1,i+1)]-path[max(0,i-1)]).normalized()
            b = w.cross(s).normalized()
            s = b.cross(w)
            pts.extend(p+r*(s*cos(tau*j/sides)+b*sin(tau*j/sides)) for j in range(sides))
            if i:
                for j in range(sides):
                    q, h = (i-1)*sides+j, (i-1)*sides+(j+1)%sides
                    faces.append((q,h,h+sides,q+sides))
        faces.extend((tuple(reversed(range(sides))),tuple(range(len(pts)-sides,len(pts)))))
        self.shape(mat,pts,faces,edge)

    def link(self, scene):
        col = bpy.data.collections.new(PREFIX+"Signal locker")
        scene.collection.children.link(col)
        parts = {}
        for (mat,edge,name),(pts,faces) in self.bins.items():
            label = PREFIX + name if name else mat.name
            mesh = bpy.data.meshes.new(label)
            mesh.from_pydata(pts,[],faces)
            mesh.materials.append(mat)
            obj = bpy.data.objects.new(label,mesh)
            obj.location = world((0,0,0))
            obj.rotation_euler.z = PHI
            col.objects.link(obj)
            if edge:
                bevel = obj.modifiers.new(PREFIX+"Rounded arris", 'BEVEL')
                bevel.width, bevel.segments, bevel.harden_normals = edge, 2, True
            if name:
                parts[name] = obj
        return parts


def _case(b,wood,black,brass,gold,blue):
    # Outer staves, with a continuous inner rebate to exclude light at the seams.
    for a in range(-180,180,10):
        spans = [(.835,1.171)]
        if -20 <= a < 20:
            spans = [(.835,.918),(1.122,1.171)]
        if 100 <= a < 120:
            spans = [(.835,1.058),(1.114,1.171)]
        for z,t in spans:
            b.arc(wood,a,a+10,.425,.460,z,t,.0019)
            b.arc(black,a,a+10,.418,.426,z,t)
    for z,t in ((.805,.847),(1.158,1.197)):
        b.tube(wood,[(0,0,z),(0,0,t)],.459,96,.003)
        for a in range(-180,180,90):
            b.arc(brass,a,a+90,.454,.466,z+.005,t-.005,.0015)
            b.arc(blue,a,a+90,.465,.467,z+.012,t-.012)
            for h in (z+.009,t-.009):
                b.arc(gold,a,a+90,.465,.468,h-.0017,h+.0017,.0007)
        for i in range(24):
            u,v = sin(tau*i/24),-cos(tau*i/24)
            b.tube(gold,[(u*r,v*r,(z+t)/2) for r in (.466,.473)],.006,8,.001)
    for z,t in ((.902,.921),(1.119,1.136)):
        b.arc(brass,-22,22,.414,.464,z,t,.001)
        b.arc(gold,-22,22,.463,.466,z+.004,z+.007,.0008)
    for a in (-22,19.5):
        b.arc(brass,a,a+2.5,.414,.464,.92,1.12,.001)
        for z in (.933,1.107):
            h = radians(a+1.25)
            b.tube(gold,[(r*sin(h),-r*cos(h),z) for r in (.463,.468)],.005,12,.0008)
    b.box(black,-.31,.206,.003,.022,.838,1.165)
    b.box(black,-.265,-.24,-.31,.005,.84,1.16)
    b.box(wood,-.197,.197,-.36,.002,.846,.904,.002)
    # Bronze weather fin and sliding shutter. The slide parks below the slot.
    b.arc(brass,100,120,.417,.477,1.089,1.099,.001)
    b.arc(brass,100,120,.416,.476,1.111,1.116,.001)
    b.arc(black,98,122,.411,.415,.989,1.053,.0005,BLIND)
    for ang in (97,122):
        b.arc(brass,ang,ang+1,.409,.419,.984,1.120,.0004)
    b.arc(brass,97,123,.409,.419,.984,.989,.0004)


def _hoist(b,brass,gold,blue,cotton,black):
    x,y = -.098,-.285
    def turn(mat,r,z,t,sides=48):
        b.tube(mat,[(x,y,z),(x,y,t)],r,sides,.00075)
    for m,r,z,t in ((brass,.054,.904,.919),(gold,.049,.919,.924),(blue,.041,.924,.941),
                    (brass,.054,.941,.950),(gold,.055,.948,.952),(blue,.038,.952,1.050),
                    (brass,.054,1.05,1.061),(gold,.055,1.05,1.054),(blue,.045,1.061,1.068),
                    (gold,.037,1.068,1.072),(brass,.022,1.072,1.151)):
        turn(m,r,z,t)
    turn(gold,.030,1.075,1.094,8)
    turn(blue,.023,1.098,1.129)
    turn(gold,.024,1.100,1.102)
    turn(gold,.024,1.122,1.124)
    turn(brass,.043,1.145,1.159)
    for i in range(18):
        a = tau*i/18
        b.tube(gold,[(x+r*sin(a),y-r*cos(a),1.061) for r in (.044,.047)],.0024)
    # The loose end leaves tangentially and runs through the brake to a return guide.
    path = [(x+.041*sin(tau*i/44), y-.041*cos(tau*i/44),1.046-.0075*i/44)
            for i in range(12*44+1)]
    path.extend([(x+.221,y-.041,.956),(.139,-.323,.956),(.156,-.311,.956),
                 (.168,-.289,.956),(.168,-.085,.956)])
    b.tube(cotton,path,.00375,10)
    # Three worn plies stand proud of the core on the tensioned span.
    for j in range(3):
        strand = []
        for i in range(169):
            a = tau*(i/12+j/3)
            strand.append((x+.202*i/168,y-.041+.003*cos(a),.956+.003*sin(a)))
        b.tube(cotton,strand,.00122,5)
    b.box(brass,.106,.133,-.34,-.308,.904,.948,.0015)
    b.box(black,.104,.135,-.335,-.316,.947,.953,.0006)
    b.box(black,.104,.135,-.335,-.316,.959,.965,.0006)
    b.box(brass,.106,.133,-.317,-.308,.94,.974,.001)
    b.box(gold,.102,.136,-.34,-.308,.965,.975,.001)
    for r,z,t,m in ((.018,.975,.980,blue),(.011,.98,.994,brass),(.014,.994,1.001,gold)):
        b.tube(m,[(.119,-.324,z),(.119,-.324,t)],r,12,.0007)
    b.tube(brass,[(.168,-.085,.904),(.168,-.085,.973)],.013,16,.0008)
    # Index the payout spindle with the same eight-point compass as the signal.
    for r,a,t,mat in ((.018,-.302,-.312,brass),(.016,-.312,-.314,gold),
                      (.014,-.314,-.315,blue)):
        b.tube(mat,[(x,a,1.113),(x,t,1.113)],r,32,.0004)
    for i in range(8):
        a = i*tau/8
        dx,dz = cos(a),sin(a)
        r = .012 if i%2==0 else .008
        b.shape(gold,[(x+dx*r,-.3153,1.113+dz*r),(x-.0025*dz,-.3153,1.113+.0025*dx),
                      (x+.0025*dz,-.3153,1.113-.0025*dx)],[(0,1,2)])
    b.tube(gold,[(x,-.315,1.113),(x,-.3165,1.113)],.0026,12,.0003)
    # Serrated edges on the hand screw and a slotted fastener through the shoe.
    for j in range(16):
        a = tau*j/16
        b.tube(brass,[(.119+.014*cos(a),-.324+.014*sin(a),h)
                       for h in (.9945,1.0005)],.00125,6)
    b.tube(gold,[(.119,-.339,.933),(.119,-.343,.933)],.007,16,.0008)
    b.box(black,.114,.124,-.3431,-.343,.9322,.9338)
    rng = Random(338)
    for _ in range(46):
        u = rng.uniform(-.082,.099)
        z = .956 + rng.choice((-1,1))*.003
        b.tube(cotton,[(u,-.327,z),(u+.002,-.329,z),
                        (u+rng.uniform(.001,.008),-.328,z+rng.uniform(-.005,.005))],.00016,4)


def layout():
    """Frozen positions and folded sheet axes, independent of the Cycles seed."""
    rng = Random(LAYOUT)
    for i in range(240):
        u, v = rng.uniform(-.037,.146), rng.uniform(-.37,-.129)
        z = rng.triangular(.963,1.099,1.008)
        if u>.091 and v<-.297 and z<1.006:
            continue
        length = .00038 + .0013*rng.random()**1.9
        width = length*rng.uniform(.24,.76)
        a = rng.uniform(0,tau)
        yield ((u,v,z), Vector((cos(a),rng.uniform(-.8,.8),sin(a))).normalized()*length/2,
               Vector((-sin(a),rng.uniform(-.9,.9),cos(a))).normalized()*width/2)


def build(scene, state="field"):
    """Build only the support. Control hides both populations in the same model."""
    if state not in ('field','control'):
        raise ValueError(state)
    b = _Parts()
    wood = _finish("Oak",(.32,.120,.042),.51,0,((.041,.012,.005),(96,96,6),.0014))
    black = _finish("Ebonised lining",(.009,.013,.019),.86)
    brass = _finish("Smoked brass",(.57,.264,.063),.31,.88,((.16,.061,.018),(93,93,93),.00024))
    gold = _finish("Turned edge",(.84,.477,.139),.23,.94)
    blue = _finish("Midnight enamel",(.009,.039,.127),.24,.35)
    cotton = _finish("Worn line",(.74,.579,.353),.79,0,((.21,.121,.054),(630,680,600),.00044))
    _case(b,wood,black,brass,gold,blue)
    _hoist(b,brass,gold,blue,cotton,black)
    b.extrusion(_medium(),[(-.13,-.39),(.13,-.39),(.22,-.336),(.22,-.001),
                           (-.22,-.001),(-.22,-.336)],.907,1.137,name=AIR)
    fibre = _finish("Loose fibre",(.90,.77,.53),.88,transmission=.63)
    count = 0
    for pos,u,v in layout():
        c = Vector(pos)
        b.shape(fibre,[c-u,c+v,c+u,c-.84*v,c+u.cross(v).normalized()*.26*v.length],
                [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],name=MOTES)
        count += 1
    parts = b.link(scene)
    for name in (MOTES,AIR):
        parts[name].hide_render = parts[name].hide_viewport = state == 'control'
    return dict(state=state,mood=scene.get('tideMood','dawn'),motes=count if state=='field' else 0,
                layoutSeed=LAYOUT,scatterPerMetre=SIGMA if state=='field' else 0,
                anisotropy=G,shutter='open',emitters=0,objects=len(b.bins))
