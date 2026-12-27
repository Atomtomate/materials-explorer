"""Broad-cut flint, drawn for the distance from the chair.

The table faces the reader. Each polished kite folds a different sliver of
the room into the shoulder of the crystal. The clear sight through the two
parallel planes preserves the distance between the opals.
"""
from math import sin, cos, tau, atan2
from random import Random
from collections import Counter
import bpy
from ..trial.workshop import UP, EYE, RIGHT, V, many, wire
from ..trial.instrument import CENTER
from ..trial.pigment import Binder


def jewel(m):
    shell=bpy.data.objects['SG · globe.shell']
    slots=shell.data.materials
    # Retain the study's coated sight, its reverse-painted sky and its
    # bearing coordinates. The room has a broader, shorter cut and a paler
    # melt. All of its facets share the same absorption in both skins.
    for mat in list(slots):
        for node in mat.node_tree.nodes:
            if node.type=='VOLUME_ABSORPTION':
                node.inputs['Density'].default_value=.0085
                node.inputs['Color'].default_value=(.357,.621,.996,1)
    g=Binder(slots[3])
    g.put('Base Color',g.times(g.source('Base Color'),(1.48,1.12,1.19)))
    g.put('Emission Color',g.mix(.37,(.008,.014,.061,1),g.source('Base Color')))
    # Selective reflection on the broad faces, clear across the sight.
    glass=[]
    for i,(tint,bloom,passage,power) in enumerate((
              ((.633,.753,1.),(.79,.786,1.28),(.946,.961,1.),.051),
              ((.45,.64,.975),(.447,.467,1.29),(.683,.749,1.),.238),
              ((.77,.871,1.),(1.1,1.04,1.33),(.857,.937,1.),.374),
              ((1.,.814,.613),(2.17,1.219,.383),(1.,.867,.74),.426),
              ((.971,.767,.514),(1.65,.876,.47),(.968,.911,.924),.613),
              ((.918,.877,.984),(1.68,1.47,1.79),(.954,.962,1.),.443))):
        mat=slots[0].copy()
        mat.name=('Blue crown','Sapphire','White flint','Amber','Topaz','Silver')[i]+' · lap'
        g=Binder(mat)
        cover=next(n for n in g.tree.nodes if n.type=='BSDF_GLASS')
        cover.inputs['Color'].default_value=(*tint,1)
        film=g.node('BsdfAnisotropic',(*bloom,1),.048).outputs[0]
        clear=g.node('BsdfTransparent',(*passage,1)).outputs[0]
        # An alternating flash over pale lead glass with a lightly frosted
        # inclined return. Part of the incident light is scattered in the lap.
        flash=g.node('Fresnel',1.45).outputs[0]
        body=g.node('MixShader',g.linear(flash,.562,.058,True),clear,cover.outputs[0]).outputs[0]
        facet=g.node('MixShader',g.linear(flash,.618,power*.894,True),body,film).outputs[0]
        soft=g.node('BsdfDiffuse',(*bloom,1),.32).outputs[0]
        g.wire(g.out.inputs['Surface'],g.node('MixShader',(.021,.017,.061,.079,.036,.123)[i],facet,soft).outputs[0])
        glass.append(mat)
    pole=(EYE-CENTER).normalized()
    right=UP.cross(pole).normalized()
    north=pole.cross(right).normalized()
    rng=Random(847)
    facets=21
    rings=[(62.5,86.9,.13),(82.9,68.6,.59),(99.5,43.,.022),(109.6,6,.46),
           (109.6,-2,.46),(103.,-34.,.032),(87.,-63.,.61),(68.,-83.,.81)]
    verts=[]
    for r,z,s in rings:
        for i in range(facets):
            a=tau*(i+s)/facets+.021*sin(14*i)
            # A lightly scalloped transition, especially around the north and south.
            ray=r
            if z==86.9:
                ray+=3.14*sin(8*a+.93)+3.71*cos(2*a)-2.36*sin(4*a)+7.07*max(0,cos(a-.51))**27
                ray=min(ray,68.51)
            verts.append(pole*z+ray*(right*cos(a)+north*sin(a)))
    faces=[(tuple(range(facets)),0),(tuple(range(len(verts)-1,len(verts)-facets-1,-1)),1)]
    for j in range(len(rings)-1):
        for i in range(facets):
            a=facets*j+i
            b=facets*j+(i+1)%facets
            c,d=b+facets,a+facets
            tris=[(a,d,c,b)] if j==3 else [(a,d,b),(d,c,b)] if j in (0,1,4,6) else [(a,d,c),(a,c,b)]
            for tri in tris:
                style=rng.choice([0,0,0,1,1,2,2,2,3,3,4,5,5])
                faces.append((tri,style+2))

    # Grind the lower wall exactly to the leather gasket. Reuse an edge
    # crossing from either direction. On both skins the cap closes the cut.
    rim={}
    floor=-105
    clipped=[]
    for face,material in faces:
        kept=[]
        for a,b in zip(face[-1:]+face[:-1],face):
            u,v=verts[a],verts[b]
            if (u.y<floor)!=(v.y<floor):
                key=tuple(sorted((a,b)))
                if key not in rim:
                    rim[key]=len(verts)
                    p=u.lerp(v,(floor-u.y)/(v.y-u.y))
                    p.y=floor
                    verts.append(p)
                kept.append(rim[key])
            if v.y>=floor:
                kept.append(b)
        if kept:
            clipped.append((kept,material))
    clipped.append((sorted(rim.values(),key=lambda i:atan2(verts[i].z,verts[i].x)),0))
    used=sorted({i for face,_ in clipped for i in face})
    back={j:i for i,j in enumerate(used)}
    points=[CENTER+verts[i]*scale for scale in (1.,.956) for i in used]
    polys=[[back[i]+offset for i in face[::order]] for offset,order in ((0,1),(len(used),-1)) for face,_ in clipped]
    edges=Counter((a,b) for face in polys for a,b in zip(face[-1:]+face[:-1],face))
    assert all(n==1 and edges[b,a]==1 for (a,b),n in edges.items())
    data=bpy.data.meshes.new('The two walls of the cut flint')
    data.from_pydata(points,[],polys)
    for mat in (slots[0],slots[3],*glass):
        data.materials.append(mat)
    for i,poly in enumerate(data.polygons):
        style=clipped[i%len(clipped)][1]
        poly.material_index=style if i<len(clipped) or style<2 else 2
    data.update()
    assert not data.validate()
    # The spindle ends at y=234, 105 mm below the flint centre. The
    # projected bearing at either side begins 111 mm from the centre.
    assert min(p.y for p in points)==234
    assert max((p-CENTER).length for p in points)<111
    old=shell.data
    shell.data=data
    if old.users==0:
        bpy.data.meshes.remove(old)
    shell['wallScale']=.956
    shell['crown']='21 meridians · flat table'
    lines=[]
    for face,slot in clipped:
        if len(face)!=3 or slot<2 or rng.random()>.42:
            continue
        a,b=[CENTER+verts[k]*1.00013 for k in face[:2]]
        lines.append([(*a,.024),(*a.lerp(b,.21),.871),(*a.lerp(b,.54),.056)])
    many('Lapping edge',lines,.104,m['dust'],False,1)


def register(m):
    # The five-degree indices use the same zero as the micrometer.
    from math import radians
    from mathutils import Vector as V
    axis=V((-.26,.903,.365)).normalized()
    front=V((0,0,1))
    zero=(front-axis*front.dot(axis)).normalized()
    east=axis.cross(zero)
    lines=[]
    for i in range(360):
        a=radians(i-26)
        q=CENTER+(zero*cos(a)+east*sin(a))*166.286
        h=-.93 if not i%10 else -2.35 if not i%5 else -4.46
        w=1.121 if not i%5 else .557
        lines.append([(*(q-axis*7.52),w),(*(q+axis*h),w*.94)])
    many('Long graduation',lines,.526,m['black'],False,1)


def glass(m):
    jewel(m)
    register(m)
    # Reserve one dark interval between two points on this length of arc.
    # Preserve the apparent diameter of both large sights.
    rng=Random(87)
    for o in list(bpy.context.scene.objects):
        key=o.get('pieceId','')
        if key.startswith('stars.minute') and int(key[len('stars.minute'):])%2==0:
            bpy.data.objects.remove(o,do_unlink=True)
    dots=[]
    for obj in bpy.context.scene.objects:
        key=obj.get('pieceId','')
        if key in ('stars.binary0','stars.binary1'):
            Binder(obj.data.materials[0]).spark(19.2,(.181,.312,1.0))
        elif key.startswith('stars.minute'):
            # Separate the luminous points optically at room distance.
            dots.append(obj)
            vertices=obj.data.vertices
            c=sum((v.co for v in vertices),V())/len(vertices)
            for v in vertices:
                v.co=c+(v.co-c)*.741
        elif key=='stars.ephemeris':
            obj.data.materials[0]=m['steel']
            obj.data.bevel_depth=.036
    if dots:
        Binder(dots[0].data.materials[0]).spark(2.28,(.261,.449,1.))
    for k in (0,1):
        p=CENTER+V((-27+86*k,-2+31*k,37))
        for axis,r in ((UP,14),(RIGHT,23)):
            wire('Silver diffraction',[(*(p-axis*r),.04),(*p,1.09),(*(p+axis*r),.03)],.206,m['star'])
    mote=[]
    for i in range(387):
        v=V((rng.uniform(-1,1),rng.uniform(-1,1),rng.uniform(-.63,.93)))
        if v.length>1:continue
        p=CENTER+v*93
        mote.append([(*p,rng.uniform(.39,1.23)),(*(p+RIGHT*rng.uniform(.16,.68)),.17)])
    many('Flint specks',mote,.23,m['dust'],False,1)


def reveal(m,first,d):
    back=bpy.data.objects['SG · globe.shell'].data.materials[1]
    Binder(back).put('Emission Strength',.194+.613*d+.227*first)
