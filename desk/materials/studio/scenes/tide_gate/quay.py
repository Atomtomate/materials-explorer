"""The west landing. Weathered planks, laid hawser, dock plants and a wind-pruned pine."""
from math import cos,sin,pi,tau
from mathutils import Vector
from random import Random
from .paint import material,finish,tint
from .joinery import Hull,X,Y,Z,cubic,collection,torus
from .frame import cast

A = Vector((1.,-.765,0.)).normalized()
B = Z.cross(A)
HEAD = Vector((0.,.252,.805))


def oak(n,rain=False):
    factor = (.731,.96,1.121,.875)[n]
    m,g = material('Slippery red oak '+str(n+1))
    pt = g.add('NewGeometry','Metres',0).outputs['Position']
    coords = g.add('CombineXYZ')
    for axis,entry in zip((A,B,Z),coords.inputs):
        g.link(g.vec('DOT_PRODUCT',pt,axis),entry)
    q = g.place(coords).outputs[0]
    vein = g.noise(g.vec('MULTIPLY',q,(.62,8.7,7.)),4.36,5.7,.532,2.1,'Curved grain')
    pore = g.noise(g.vec('MULTIPLY',q,(1.,13.,8.7)),27.,3.,.58,.34,'Open pores')
    field = g.op('MULTIPLY_ADD',vein,.75,g.op('MULTIPLY',pore,.25))
    colour = g.ramp(field,[(.24,tint((.051,.012,.007),factor)),(.412,tint((.148,.047,.021),factor)),
                          (.511,tint((.265,.096,.047),factor)),(.574,tint((.216,.066,.029),factor)),
                          (.705,tint((.516,.269,.132),factor))],'Cut oak')
    pooled = g.noise(g.vec('MULTIPLY',q,(1.13,3.8,1)),2.22,5.3,.57,.53,'Patches of spray')
    if rain:
        from .rain import coating
        coating(g,q,pooled,field,pore,colour)
        return m
    wet = g.smooth(pooled,.386,.563)
    base = g.mix(wet,colour,g.vec('SCALE',colour,.561),'Darkened by water')
    bump = g.add('Bump','Grain')
    bump.inputs['Strength'].default_value,bump.inputs['Distance'].default_value = .493,.00273
    g.link(field,bump.inputs['Height'])
    coat = g.add('Bump','Droplets')
    coat.inputs['Strength'].default_value,coat.inputs['Distance'].default_value = .43,.00061
    g.link(pooled,coat.inputs['Height'])
    p = g.add('BsdfPrincipled')
    g.link(base,p.inputs['Base Color'])
    g.link(g.place(bump).outputs[0],p.inputs['Normal'])
    g.link(g.place(coat).outputs[0],p.inputs['Coat Normal'])
    g.link(wet,p.inputs['Coat Weight'])
    g.link(g.op('MULTIPLY_ADD',wet,-.25,.331),p.inputs['Coat Roughness'])
    p.inputs['Coat IOR'].default_value = 1.335
    g.link(g.op('MULTIPLY_ADD',wet,-.149,.556),p.inputs['Roughness'])
    g.finish(g.place(p))
    return m


def planks(col,m,rain=False):
    rng = Random(9574)
    for i in range(4):
        m['wet'+str(i)] = oak(i,rain)
    m['pier'] = finish('Pier timbers',(.228,.083,.045),.432,low=(.081,.022,.008),
                       pattern=6.,grain=(9.,8.1,.69),relief=.0032,coat=.225)
    m['plug'] = finish('Dowel ends',(.15,.059,.03),.416,low=(.056,.023,.009),
                       pattern=43,relief=.00041)
    plank = Hull(col,m,'Slippery running boards',HEAD,A,B,Z)
    nail = Hull(col,m,'Dowel plugs and dog spikes',HEAD,A,B,Z)
    if rain:
        from .rain import Splash
        spray = Splash(col,m,HEAD,A,B,Z)
    for i in range(19):
        # Robust clearance for both corner boards. Stagger the short butt joints.
        y = -.097-i*.188
        x = -6
        top = -rng.uniform(.00015,.00094)
        while x<6:
            width = (4.38-(i%3)*1.12 if x==-6 else 3.49)-.0058
            plank.box('wet'+str(rng.randrange(4)),(x+width/2,y,top-.044),(width,.181,.088))
            if rain and i<8:
                spray.scatter(x,width,y,top)
            for u in (x+.036,x+width/2,x+width-.036):
                for v in (y-.049,y+.049):
                    nail.drum('plug',(u,v),top-.01,top+.00028,.011,10)
                    nail.drum('iron',(u,v),top+.00028,top+.0011,.0055,6)
            x += width+.0058
    for i in range(9):
        x = -5.2+i*1.3
        plank.box('pier',(x,-1.821,-.161),(.127,3.578,.152))
        plank.drum('pier',(x,-.3),-2.7,-.093,.138,14)
    plank.box('pier',(0.,-.073,-.147),(12.,.136,.16))
    plank.box('brass',(0.,-.019,-.084),(12.,.043,.012))
    plank.finish(.0036)
    nail.finish()

    post = Hull(col,m,'Fenders')
    for x,y,height in ((-2.32,.972,1.29),(-2.656,1.175,1.078),(-4.27,3.51,1.401)):
        post.pin('pier',(x,y,-1.74),(x,y,height),.151,16,.129)
        for z in (height-.262,height-.083):
            post.drum('iron',(x,y),z,z+.036,.144,20)
            post.drum('gold',(x,y),z+.033,z+.038,.146,20)
        post.drum('brass',(x,y),height-.017,height+.009,.135,18,.092)
        post.sphere('gold',(x,y,height+.014),.018,10,5)
    x,y = -.39,.349
    post.box('iron',(x,y,.821),(.254,.19,.035),A,B)
    post.box('brass',(x,y,.838),(.235,.157,.01),A,B)
    post.drum('iron',(x,y),.839,.912,.052,20)
    post.drum('brass',(x,y),.87,.887,.059,22)
    p = Vector((x,y,.912))
    post.pin('brass',p-.115*A,p+.115*A,.035,16,bevel=.004)
    for sign in (-1,1):
        q = p+sign*.104*A
        post.pin('gold',q,q+.019*sign*A,.038,16,bevel=.003)
        for side in (-1,1):
            q = p+sign*.095*A+side*.051*B
            post.drum('iron',(q.x,q.y),.841,.851,.012,6)
    post.finish()
    return spray.finish() if rain else 0


def hawser(h,pts,r,stride=0.):
    """Three helices share a dark tarred heart. Phase is measured in metres."""
    length,prev,normal = stride,None,None
    paths = [[],[],[]]
    for i,p in enumerate(pts):
        d = (pts[min(len(pts)-1,i+1)]-pts[max(i-1,0)]).normalized()
        if prev is None:
            normal = Z
        else:
            length += (p-prev).length
        other = d.cross(normal).normalized()
        normal = other.cross(d)
        for j in range(3):
            a = tau*(length/(r*5.79)+j/3.)
            paths[j].append(p+r*.51*(normal*cos(a)+other*sin(a)))
        prev = p
    h.wire('tar',pts,.732*r,7)
    for i,path in enumerate(paths):
        h.wire('hemp'+str(i),path,.524*r,7)


def lines(col,m):
    for i,base in enumerate(((.515,.274,.14),(.618,.377,.191),(.469,.241,.124))):
        m['hemp'+str(i)] = finish('Coir '+str(i+1),base,.672,low=tint(base,.247),
                                  grain=(1.,1.,1.7),pattern=156.,relief=.0018)
    m['tar'] = finish('Tarred coir',(.133,.052,.025),.72)
    h = cast(col,m,'Mooring lines')
    # The low turn skirts the brass heel. The face of the locker stays clear.
    for i in range(2):
        pts = [Vector((cos(a)*(.499+i*.052),sin(a)*(.499+i*.052),.832+.0023*sin(7*a)))
               for j in range(494) for a in (.352+tau*j/493,)]
        hawser(h,pts,.025,.117*i)
    pts = cubic((.269,-.478,.837),(.514,-.421,.873),(.586,-.564,.847),(.887,-.963,.836),126)
    hawser(h,pts,.023)
    pts = cubic((-.399,.264,.871),(-.677,-.283,.819),(-1.04,-.178,.836),(-1.478,.042,.821),160)
    hawser(h,pts,.021)
    h.finish()


def thin(name,colour,amount=.258):
    mat,g = material(name)
    p = g.add('BsdfPrincipled')
    p.inputs['Roughness'].default_value = .512
    p.inputs['Base Color'].default_value = (*colour,1)
    t = g.add('BsdfTranslucent')
    t.inputs[0].default_value = (*tint(colour,1.3),1)
    blend = g.add('MixShader')
    blend.inputs[0].default_value = amount
    g.link(g.place(p).outputs[0],blend.inputs[1])
    g.link(g.place(t).outputs[0],blend.inputs[2])
    g.finish(g.place(blend))
    return mat


def blossom(h,rng,place,r):
    n = Vector((rng.uniform(-.38,.38),-rng.uniform(.537,1.),rng.uniform(.364,1.))).normalized()
    u = n.cross(Z).normalized()
    v = n.cross(u)
    count = rng.randint(8,13)
    for i in range(count):
        a = i*tau/count+rng.uniform(-.065,.065)
        d,w = u*cos(a)+v*sin(a),v*cos(a)-u*sin(a)
        end = r*rng.uniform(.77,1.14)
        w *= r*rng.uniform(.155,.223)
        flex = r*rng.uniform(-.135,.268)
        p = place+d*r*.136
        c = place+d*r*.617+n*r*.035
        tip = place+d*end+n*flex
        h.mesh('petal',[p,c-w,c+.05*r*n,c+w,tip-w*.483,tip+w*.483,tip+.055*r*d],
               [(0,1,2),(0,2,3),(1,4,6,2),(2,6,5,3)],True)
    h.sphere('pollen',place+n*.0015,r*.253,10,6)
    for i in range(10):
        a = i*2.39
        d = u*cos(a)+v*sin(a)
        h.sphere('sun',place+r*(d*(.092+.015*i)+n*(.238-.01*i)),r*.052,5,3,soft=False)


def marsh(col,m,rng):
    for i,rgb in enumerate(((.048,.112,.021),(.23,.294,.033),(.455,.446,.09),
                             (.082,.152,.025),(.074,.224,.056),(.558,.33,.068))):
        m['leaf'+str(i)] = thin('Salt grass '+str(i),rgb,.274)
    m['petal'] = thin('Marguerite',(.993,.891,.726),.371)
    m['pollen'] = thin('Old pollen',(.584,.228,.027))
    m['sun'] = thin('Fresh pollen',(.987,.556,.083))
    h = cast(col,m,'Spray garden')
    h.box('pier',(-.571,-.491,.843),(.423,.272,.076))
    h.box('tar',(-.569,-.492,.875),(.402,.251,.049))
    for j in range(13):
        x,y = rng.uniform(-.719,-.382),rng.uniform(-.582,-.391)
        for k in range(13):
            p = Vector((x+rng.uniform(-.04,.04),y+rng.uniform(-.025,.025),.879))
            length = rng.uniform(.116,.358)
            a = rng.uniform(0,tau)
            d = cos(a)*X+sin(a)*Y
            lean = length*rng.uniform(.294,.852)
            side = (sin(a)*X-cos(a)*Y)*rng.uniform(.0037,.0117)
            mid = p+Z*length*.627+d*.281*lean
            end = p+Z*length*rng.uniform(.59,1.01)+d*lean
            h.mesh('leaf'+str(rng.randrange(6)),
                   [p,mid-side,mid+Z*.003,mid+side,end],[(0,1,2),(0,2,3),(1,4,2),(2,4,3)],True)
    for j in range(26):
        x,y = rng.uniform(-.636,-.364),rng.uniform(-.596,-.42)
        p = Vector((x,y,.88))
        tip = p+Vector((rng.uniform(-.099,.062),rng.uniform(-.062,.037),rng.uniform(.113,.338)))
        stem = cubic(p,p+Z*.107,tip+Vector((.025,.006,-.075)),tip,9)
        h.wire('leaf3',stem,.00159,5)
        for side in (-1,1):
            t = stem[3 if side==1 else 5]
            end = t+Vector((side*.041,-.015,.034))
            h.mesh('leaf4',[t,(t+end)*.5-.011*Z,end,(t+end)*.5+.013*Z],[(0,1,2),(0,2,3)])
        if j%5==1:
            h.sphere('sun',tip,.006,8,4,scale=(1.,1.,1.4))
        else:
            blossom(h,rng,tip,rng.uniform(.016,.032))
    h.finish()


def evergreen(col,m,rng):
    m['bark'] = finish('Salt-cracked pine',(.196,.081,.039),.694,low=(.028,.012,.008),
                       pattern=6.9,grain=(6.,4.,.791),relief=.021)
    for i,rgb in enumerate(((.026,.061,.019),(.086,.157,.028),(.175,.275,.035),
                            (.321,.388,.056),(.58,.445,.054),(.031,.102,.069))):
        m['pine'+str(i)] = thin('Windward pine '+str(i),rgb,.314)
    h = Hull(col,m,'Stone pine over the landing')
    path = cubic((-3.83,1.89,-.863),(-3.851,1.89,1.35),(-3.71,2.489,3.319),(-2.87,2.422,3.537),26)
    h.wire('bark',path,[.319-.237*j/26 for j in range(27)],13)
    for i in range(28):
        t = i*tau/28
        trail = []
        for j,p in enumerate(path[:24]):
            a = t+j*.053+.061*sin(j*.409+i)
            trail.append(p+(.31-.237*j/26)*Vector((cos(a),sin(a),0)))
        h.wire('bark',trail,rng.uniform(.007,.03),6)
    leaves = Hull(col,m,'Gilded branch tips')
    ends = [(-3.17,2.853,2.859),(-2.565,2.37,3.223),(-2.311,2.877,3.616),
            (-2.174,2.109,3.364),(-2.951,2.865,3.35),(-2.175,2.361,3.311)]
    for i,end in enumerate(ends):
        b = Vector(end)
        p = path[[15,19,21,23,19,20][i]]
        branch = cubic(p,p.lerp(b,.382)+Z*.167,b-.21*X-.113*Z,b,16)
        h.wire('bark',branch,[.068-.057*j/16 for j in range(17)],9)
        for j in range(7):
            a = branch[4+2*j]
            d = Vector((rng.uniform(-.292,.169),rng.uniform(-.517,.269),rng.uniform(.026,.201)))
            tip = a+d
            h.wire('bark',cubic(a,a+d*.5-Z*.064,tip-.062*Z,tip,8),.013,6)
            for k in range(8):
                tr = Vector((rng.uniform(-.217,.224),rng.uniform(-.182,.232),rng.uniform(-.052,.095)))
                q = tip+tr
                h.pin('bark',tip,q,.0062,5,.0021)
                for l in range(18):
                    t = l*2.404
                    ext = Vector((cos(t),sin(t),rng.uniform(-.214,.754)))
                    axis = Vector((-sin(t),cos(t),rng.uniform(-.352,.252)))
                    size = rng.uniform(.033,.098)
                    start = q+tr*(.035*l-.518)
                    w = size*rng.uniform(.094,.265)
                    middle = start+ext*(size*.612)
                    finish_ = start+ext*size+Z*.008
                    mat = 'pine'+str(rng.choice((0,0,1,1,2,2,5) if l<12 else (1,2,3,3,4)))
                    leaves.mesh(mat,[start,middle+w*axis,finish_,middle-w*axis,middle+Z*w*.77],
                                [(0,1,4),(1,2,4),(2,3,4),(3,0,4)],True)
    h.finish()
    leaves.finish()


def build(s,m,state='field',*,rain=False):
    col = collection(s,'West landing')
    rng = Random(891)
    droplets = planks(col,m,rain)
    lines(col,m)
    if state=='field':
        marsh(col,m,rng)
        evergreen(col,m,rng)
    receipt = dict(state=state,seed=891,top=.805,direction=list(A),plants=state=='field')
    if rain:
        receipt['beads'] = droplets
    return receipt
