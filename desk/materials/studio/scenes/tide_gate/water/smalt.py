"""An optional indigo facing on the existing turned returns. No new geometry.

token = smalt.apply(scene)   # after turned.apply, before external lighting maps
smalt.restore(scene, token)  # undo only this treatment
"""
import math
import bpy
from . import turned as t

ATTR = t.P+"Return coordinates"
INDIGO = (.003,.009,.054)
OCHRE = (.72,.414,.095)
BAND = .74
RULE = .012
STAR = (.134,.096)
JOINT = .024


def _shader(original):
    """Reuse the real stone bump normal. Only the coloured band gets a glaze."""
    mat=original.copy()
    mat.name=t.P+"Glazed return"
    g=mat.node_tree
    p=next(n for n in g.nodes if n.type=="BSDF_PRINCIPLED")
    original_rgb=p.inputs["Base Color"].links[0].from_socket
    assert p.inputs["Normal"].is_linked
    def node(kind,x,y):
        n=g.nodes.new("ShaderNode"+kind)
        n.location=(x,y)
        return n
    def feed(socket,value):
        if isinstance(value,bpy.types.NodeSocket):
            g.links.new(value,socket)
        else:
            socket.default_value=value
    def op(name,a,b,x,y):
        n=node("Math",x,y)
        n.operation=name
        feed(n.inputs[0],a)
        if b is not None:
            feed(n.inputs[1],b)
        return n.outputs[0]
    def blend(f,a,b,x,y):
        n=node("MixRGB",x,y)
        for k,arg in enumerate((f,a,b)):
            feed(n.inputs[k],arg)
        return n.outputs[0]

    attr=node("Attribute",-2350,-435)
    attr.attribute_name=ATTR
    split=node("SeparateXYZ",-2150,-435)
    feed(split.inputs[0],attr.outputs["Vector"])
    # X measures tangent distance from this slab's centre in metres.
    # Y measures depth below its lip in metres. Z is the exposed height.
    x=op("ABSOLUTE",split.outputs[0],None,-1930,-420)
    down=split.outputs[1]
    H=split.outputs[2]
    band=op("LESS_THAN",down,op("MULTIPLY",H,BAND,-1920,-720),-1700,-720)
    line=op("MULTIPLY",H,.31,-1920,-920)
    dz=op("ABSOLUTE",op("SUBTRACT",down,line,-1700,-920),None,-1480,-920)
    # A four-cusped inlay with a narrow interrupted linking rule.
    u=op("SQRT",op("DIVIDE",x,STAR[0]/2,-1490,-400),None,-1270,-400)
    v=op("SQRT",op("DIVIDE",dz,STAR[1]/2,-1260,-770),None,-1040,-770)
    point=op("LESS_THAN",op("ADD",u,v,-810,-530),1.,-600,-530)
    stop=node("Attribute",-1080,-1060)
    stop.attribute_name=ATTR+" half"
    length=op("SUBTRACT",stop.outputs["Fac"],JOINT,-860,-1060)
    rule=op("MULTIPLY",op("LESS_THAN",x,length,-640,-1060),
            op("LESS_THAN",dz,RULE/2,-860,-830),-405,-840)
    marks=op("MAXIMUM",point,rule,-180,-600)
    glaze=blend(marks,(*INDIGO,1.),(*OCHRE,1.),30,-580)
    rgb=blend(band,original_rgb,glaze,340,50)
    feed(p.inputs["Base Color"],rgb)
    for i,(name,wet) in enumerate((("Roughness",.46),("IOR",1.14))):
        old=p.inputs[name].default_value
        z=-400-i*220
        feed(p.inputs[name],op("ADD",old,op("MULTIPLY",band,wet-old,300,z),520,z))
    p.location=(785,180)
    next(n for n in g.nodes if n.type=="OUTPUT_MATERIAL").location=(1110,180)
    return mat


def apply(scene):
    """Bind the spare slot on the turned limestone only. Return an undo token."""
    mesh=scene.objects[t.P+"Limestone"].data
    fronts=[f for f in mesh.polygons if f.material_index==4]
    assert len(fronts)==sum(len(c)-1 for c in t.CUTS)
    assert all(f.normal.y<-.69 and abs(f.normal.z)<.001 for f in fronts)
    assert ATTR not in mesh.attributes and ATTR+" half" not in mesh.attributes
    original=mesh.materials[4]
    assert original.name.startswith(t.P+"Shell sand")
    # Verify both the host layout and the actual cut joints before any edits.
    data=[]
    for f in fronts:
        pts=[mesh.vertices[i].co[:] for i in f.vertices]
        z0=max(p[2] for p in pts)
        j=min(range(4),key=lambda j:abs(t.STAIRS[j][1]+z0))
        q,d=t.STAIRS[j]
        assert abs(z0+d)<1.e-5
        a,b=min(p[0] for p in pts),max(p[0] for p in pts)
        assert any(abs(a-l-.004)<1.e-5 and abs(b-r+.004)<1.e-5
                   for l,r in zip(t.CUTS[j],t.CUTS[j][1:]))
        factor=math.hypot(1.,t.SKEW)
        for idx,(x,y,z) in zip(f.loop_indices,pts):
            assert abs(y-t.SKEW*(x-.9)-q-.003)<1.e-5
            data.append((idx,((x-(a+b)*.5)*factor,z0-z,t.DEPTH_BELOW[j]-d),(b-a)*.5*factor))
    mat=_shader(original)
    mesh.attributes.new(ATTR,'FLOAT_VECTOR','CORNER')
    mesh.attributes.new(ATTR+" half",'FLOAT','CORNER')
    coord,length=mesh.attributes[ATTR],mesh.attributes[ATTR+" half"]
    for i,xyz,w in data:
        coord.data[i].vector=xyz
        length.data[i].value=w
    mesh.materials[4]=mat
    mesh.update()
    return mesh,original,mat


def restore(scene,token):
    mesh,original,mat=token
    assert scene.objects[t.P+"Limestone"].data==mesh and mesh.materials[4]==mat
    mesh.materials[4]=original
    for name in (ATTR,ATTR+" half"):
        mesh.attributes.remove(mesh.attributes[name])
    mesh.update()
    if mat.users==0:
        bpy.data.materials.remove(mat)
