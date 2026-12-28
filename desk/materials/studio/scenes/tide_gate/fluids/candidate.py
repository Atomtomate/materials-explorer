"""Opt-in T6 cartridge. Never installed by module.build.

Use candidate.build(scene) instead of module.build(scene), once. Or call
retrofit(scene) immediately after the standard assembly in a fresh scene.
"""
from math import cos, exp, radians, sin, pi
import bpy
from . import module as m

INDEX_STRENGTH = .22
HALF_ANGLE = radians(51.)
MIX = (1., .71, .43)
WEIGHT = 'pilotWeight'


def _obj(name):
    return bpy.data.objects[m.PREFIX+name]


def _remove(obj):
    # Only used on freshly built parts in this collection.
    assert obj.name.startswith(m.PREFIX)
    mesh = obj.data
    bpy.data.objects.remove(obj, do_unlink=True)
    if not mesh.users:
        bpy.data.meshes.remove(mesh)


def _clip(poly, x, sign):
    result=[]
    for a,b in zip(poly,poly[1:]+poly[:1]):
        p,q=sign*(a.x-x),sign*(b.x-x)
        if p>=0:
            result.append(a)
        if p*q<0:
            result.append(a.lerp(b,p/(p-q)))
    return result


def _ease_integral(p, q, r, f):
    # Degree-three triangle quadrature. Each segment of the EASE ramp is cubic.
    c=(p.x+q.x+r.x)/3
    return .5*(q-p).cross(r-p).length * (
        25*sum(f(.6*c+.4*x) for x in (p.x,q.x,r.x))-27*f(c))/48


def original_power(obj):
    """Integral of the reference rail's red radiance over exterior area."""
    data=obj.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
    ramp=next(n.color_ramp for n in obj.data.materials[0].node_tree.nodes if n.type=='VALTORGB')
    assert ramp.interpolation=='EASE'
    strength=next(n for n in obj.data.materials[0].node_tree.nodes if n.type=='BSDF_PRINCIPLED').inputs['Emission Strength'].default_value
    xlo,xhi=min(v.co.x for v in obj.data.vertices),max(v.co.x for v in obj.data.vertices)
    knots=[(xlo+el.position*(xhi-xlo),el.color[0]) for el in ramp.elements]
    data.calc_loop_triangles()
    integral=0
    for tri in data.loop_triangles:
        verts=[data.vertices[i].co for i in tri.vertices]
        for (x0,y0),(x1,y1) in zip(knots,knots[1:]):
            if x1<min(p.x for p in verts) or x0>max(p.x for p in verts):
                continue
            # The two short end faces are constant at the outermost knots.
            poly=_clip(verts,x0,1) if x0!=xlo else verts
            poly=_clip(poly,x1,-1) if x1!=xhi else poly
            def f(x):
                t=max(0,min(1,(x-x0)/(x1-x0)))
                return y0+(y1-y0)*t*t*(3-2*t)
            for i in range(2,len(poly)):
                integral+=_ease_integral(poly[0],poly[i-1],poly[i],f)
    return strength*integral


def _surface(obj):
    ev=obj.evaluated_get(bpy.context.evaluated_depsgraph_get())
    return sum(p.area for p in ev.data.polygons)


def _hood(parts, spec, mat, brass):
    label,x,v,R,_,lo,hi,*_=spec
    radius=R+3.5
    nu,nz=48,20
    vertices, weights, faces=[],[],[]
    # A thin, closed opal ceramic panel. Back and edge surfaces also enter
    # the power account, just as on the original bevelled ceramic block.
    def idx(side,i,j):
        return (side*(nu+1)+i)*(nz+1)+j
    for side in range(2):
        for i in range(nu+1):
            t=2*i/nu-1
            a=t*HALF_ANGLE
            for j in range(nz+1):
                h=j/nz
                rr=radius+1.6*side
                vertices.append((x+rr*sin(a),v+rr*cos(a),lo+2+h*(hi-lo-4)))
                # Soft end-fed strips. No dependence on liquid level or eye.
                wave=.085*sin(2*pi*h+.5)
                ribbon=exp(-((t-.18-wave)/.26)**2)
                weight=(.62+.49*ribbon+.18*cos(pi*t))*(.36+1.1*(1-h)**2+.24*sin(pi*h))
                weights.append(weight)
    for i in range(nu):
        for j in range(nz):
            for side in (0,1):
                a,b=idx(side,i,j),idx(side,i+1,j)
                faces.append((a,b,b+1,a+1)[::1-2*side])
        for j in (0,nz):
            a,b,c,d=idx(0,i,j),idx(1,i,j),idx(1,i+1,j),idx(0,i+1,j)
            faces.append((a,b,c,d) if j==0 else (d,c,b,a))
    for j in range(nz):
        for i in (0,nu):
            a,b=idx(0,i,j),idx(1,i,j)
            faces.append((a,a+1,b+1,b) if i==0 else (b,b+1,a+1,a))
    obj=parts.mesh(label+" arc",vertices,faces,mat,True)
    data=obj.data
    data.set_sharp_from_angle(angle=.75)
    data.attributes.new(WEIGHT,'FLOAT','POINT').data.foreach_set('value',weights)
    data.calc_loop_triangles()
    integral=sum(tri.area * sum(weights[i] for i in tri.vertices)/3 for tri in data.loop_triangles)
    # A brass spine links the panel to the bed. The end beads shield the edge.
    mid=(hi+lo)/2
    back=v+radius+1.6
    parts.plaque(label+" spine",(x,(back-234)/2,mid),(14,-234-back+.9,hi-lo-5),brass,1,3)
    for side in (-1,1):
        parts.turn(label+" edge",(x+side*(radius+1)*sin(HALF_ANGLE),v+(radius+1)*cos(HALF_ANGLE),0),
                   [(1.25,lo+.6),(1.25,hi-.6)],brass,n=16)
    return integral


def retrofit(scene):
    """Change only the T6 backlight panels and rule, preserving the power budget."""
    on=scene.get('tideMood','dawn') in ('dawn','night') and bool(scene.get('tidePilot',True))
    parts=m._Parts(scene,"Arc cartridge")
    bpy.context.view_layer.update()
    rule=_obj("Rule")
    source={c[0]:original_power(_obj(c[0]+" pilot strip")) if on else 0. for c in m.COLUMNS}
    rule_area=_surface(rule)
    scale_budget=rule_area*INDEX_STRENGTH if on else 0.
    total=sum(source.values())
    assert total>=scale_budget
    rule.data.materials[0]=m._finish("Opal index",(.88,.77,.50),.32,light=INDEX_STRENGTH if on else 0.)
    ink=m._finish("Index ink",(.005,.009,.021),.65)
    ink.node_tree.nodes.get('Principled BSDF').inputs['Specular IOR Level'].default_value=.06
    for obj in list(rule.users_collection[0].objects):
        if obj.name.startswith(m.PREFIX+'Graduations'):
            _remove(obj)
    for j in range(21):
        width=(12.7,7,9,7,9)[j%5]
        parts.plaque("Division",(204.5-width/2,-292.64,1278+10*j),
                     (width,.54,2.65 if j%5==0 else 2.15),ink)
    brass=bpy.data.materials[m.PREFIX+'Turned brass']
    audit={}
    for spec in m.COLUMNS:
        label=spec[0]
        for suffix in (' reflector',' pilot strip',' witness'):
            _remove(_obj(label+suffix))
        mat=m._finish(label+" diffuser",(.88,.92,.91),.45)
        area_weight=_hood(parts,spec,mat,brass)
        target=source[label]*(1-scale_budget/total) if on else 0.
        strength=target/area_weight
        if on:
            tree=mat.node_tree
            attr=tree.nodes.new('ShaderNodeAttribute')
            attr.attribute_name=WEIGHT
            attr.location.x=-360
            bs=tree.nodes.get('Principled BSDF')
            bs.inputs['Emission Color'].default_value=(*MIX,1)
            mul=tree.nodes.new('ShaderNodeMath')
            mul.operation='MULTIPLY'
            mul.location.x=-170
            mul.inputs[1].default_value=strength
            tree.links.new(attr.outputs['Fac'],mul.inputs[0])
            tree.links.new(mul.outputs[0],bs.inputs['Emission Strength'])
        audit[label]=dict(old=source[label],new=area_weight*strength,gain=strength)
    return dict(name="Arc cartridge",active=on,redAreaRadiance=audit,scale=scale_budget,
                oldTotal=total,newTotal=scale_budget+sum(x['new'] for x in audit.values()))


def build(scene, state="field"):
    rec=m.build(scene,state)
    before=len(scene.objects)-rec['objects']
    rec['variant']=retrofit(scene)
    rec['objects']=len(scene.objects)-before
    return rec
