"""Opt-in T3 study. The public baseline and its constants stay untouched.

Use apply(scene, 'finish'|'layout'|'both') once after the ordinary field build.
For future garden placement, import STAIRS and SKEW here for the layout modes.
"""
import math
import random

import bpy

from . import module as base

STAIRS = ((3.18,.14), (4.35,.35), (5.48,.61), (6.75,.93))
SKEW = .18
ABSORB = (.76,.145,.081)
SCATTER = (.025,.064,.10)
STONE = ((.40,.53,.44), (.34,.45,.355), (.47,.58,.46), (.38,.51,.42))
BLUE = ((.003,.009,.054), (.004,.024,.115), (.006,.053,.138), (.31,.18,.054))
P = base.PREFIX


def offset(j, x):
    return STAIRS[j][0]-base.STAIRS[j][0] + (SKEW-base.SKEW)*(x-.9)


def _finish(scene):
    # Rough stone and smalt are submerged. Approximate their IOR relative to water.
    for i, tint in enumerate(STONE):
        mat = bpy.data.materials[P+"Calcite "+str(i)]
        for node in mat.node_tree.nodes:
            if node.type=="VALTORGB":
                lo,hi = node.color_ramp.elements
                lo.color,hi.color = (.079,.157,.129,1),(*tint,1)
            if node.type=="BSDF_PRINCIPLED":
                node.inputs["IOR"].default_value = 1.16
    for i,tint in enumerate(BLUE):
        mat = bpy.data.materials[P+"Tessera "+str(i)]
        p = next(n for n in mat.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
        p.inputs["Base Color"].default_value = (*tint,1)
        p.inputs['IOR'].default_value = 1.14
        p.inputs['Roughness'].default_value = .46
    for key,tint in (("Marl",(.045,.109,.13)),("Shell sand",(.143,.225,.175))):
        for node in bpy.data.materials[P+key].node_tree.nodes:
            if node.type=="VALTORGB":
                lo,hi = node.color_ramp.elements
                lo.color,hi.color = (.017,.038,.057,1),(*tint,1)
    mat = scene.objects[P+'Open tide'].data.materials[0]
    tree = mat.node_tree
    bulk = next(n for n in tree.nodes if n.bl_idname=="ShaderNodeVolumeCoefficients")
    bulk.inputs["Absorption Coefficients"].default_value = ABSORB
    bulk.inputs["Scatter Coefficients"].default_value = SCATTER
    # Short wind chop dies down behind the shoal. Mesh and contact lines unchanged.
    pos = next(n for n in tree.nodes if n.type=="NEW_GEOMETRY")
    bump = next(n for n in tree.nodes if n.type=="BUMP")
    radius = tree.nodes.new("ShaderNodeVectorMath")
    radius.operation, radius.location = "DISTANCE",(-870,-190)
    radius.inputs[1].default_value = (2.65,4.88,0.)
    tree.links.new(pos.outputs["Position"],radius.inputs[0])
    damp = tree.nodes.new("ShaderNodeMapRange")
    damp.location = (-615,-160)
    damp.interpolation_type = "SMOOTHSTEP"
    for k,v in (("From Min",2.72),("From Max",5.2),("To Min",.005),("To Max",.024)):
        damp.inputs[k].default_value = v
    tree.links.new(radius.outputs["Value"],damp.inputs["Value"])
    tree.links.new(damp.outputs[0],bump.inputs["Distance"])


def _flight(scene):
    # Map the corners of each slab, not whole objects. Preserves bevels, stone
    # joints, front stop at Y=2.45 and the vertical seat of the sounding rod.
    for key in ("Stair core","Limestone"):
        mesh=scene.objects[P+key].data
        for start in range(0,len(mesh.vertices),8):
            top = -mesh.vertices[start+4].co.z
            j = min(range(4),key=lambda k:abs(top-STAIRS[k][1]))
            for k in range(8):
                pt = mesh.vertices[start+k].co
                far = (k%4)>=2
                if far or j:
                    pt.y += offset(j if far else j-1,pt.x)
        mesh.update()
    for key in ("Cobalt rim","Star rule"):
        mesh=scene.objects[P+key].data
        for v in mesh.vertices:
            j = min(range(4),key=lambda k:abs(v.co.z+STAIRS[k][1]))
            v.co.y += offset(j,v.co.x)
        mesh.update()
    for key in ("Shingle","Kelp"):
        mesh=scene.objects[P+key].data
        # The seven original clumps have identical topology within each batch.
        step,remainder = divmod(len(mesh.vertices),7)
        assert not remainder, key
        for v in mesh.vertices:
            pocket=v.index//step
            j=(0,0,0,1,1,2,3)[pocket]
            if j:
                v.co.y += offset(j-1,v.co.x)
        mesh.update()
    col=scene.objects[P+'Limestone'].users_collection[0]
    rim = base._Masonry()
    for j,(q,d) in enumerate(STAIRS):
        for k in range(32):
            x=.9+k*4.1/32
            rim.block(x+.002,x+.125,q-.408,q-.337,-d-.017,-d+.005)
    rim.verts=[(x,y+(SKEW-base.SKEW)*(x-.9),z) for x,y,z in rim.verts]
    rim.finish(col,'Dark edge',[bpy.data.materials[P+'Tessera 0']],.002)
    _ribbons(col)


def _ribbons(col):
    rng=random.Random(6108)
    leaves=base._Masonry()
    # Long leaves stream along the seams, below the lowest possible trough.
    for j,x0,length in ((0,1.02,1.48),(1,1.12,.64),(1,2.52,1.45),(2,1.7,1.73),(3,2.96,1.52)):
        q,d=STAIRS[j]
        for k in range(7):
            x=x0+rng.uniform(-.041,.09)
            reach=length*rng.uniform(.53,1.08)
            h=rng.uniform(.038,.062) if not j else rng.uniform(.071,.174)
            phase=rng.uniform(0,math.tau)
            shift=rng.uniform(-.094,.083)
            for i in range(20):
                f=i/19
                xx=x+f*reach
                yy=q-(.554 if j==0 else .681)+SKEW*(xx-.9)+shift+.075*math.sin(8*f+phase)
                zz=-d-.01+h*(math.sin(2.94*f)+.095*math.sin(14*f))
                roll=math.cos(f*8+phase)
                w=.031*math.sqrt(1-.992*f)
                for side in (-1,1):
                    leaves.verts.append((xx,yy+side*w*math.cos(roll),
                                         zz+side*w*.68*math.sin(roll)))
                if i:
                    t=len(leaves.verts)
                    leaves.faces.append((t-4,t-2,t-1,t-3))
                    leaves.slots.append(k%3)
    mats=[bpy.data.materials[P+"Kelp "+str(i)] for i in range(3)]
    obj=leaves.finish(col,'Long eelgrass',mats,0)
    obj.data.polygons.foreach_set('use_smooth',[True]*len(leaves.faces))


def apply(scene, mode="both"):
    if mode not in ('finish','layout','both'):
        raise ValueError(mode)
    layout=mode in ('layout','both')
    finish=mode in ('finish','both')
    if finish:
        _finish(scene)
    if layout:
        _flight(scene)
    return dict(mode=mode, changedLayout=layout, changedFinish=finish,
                stairs=STAIRS if layout else base.STAIRS, skew=SKEW if layout else base.SKEW,
                absorption_m_inv=ABSORB if finish else base.INLET_A,
                scattering_m_inv=SCATTER if finish else base.INLET_B)


def build(scene, state="field"):
    """Alternate builder. Do not also invoke water.module.build in the same scene."""
    result = base.build(scene,state)
    if state=="field":
        result.update(apply(scene))
    return result
