"""One-bounce diffuse light map on the horizontal, immersed masonry only.

A diagnostic variant with an explicit replacement, never an extra copy of
the sunlight. Reserve native lighting for the sides and all other objects.
Use direct RGB irradiance from bench/sunbed.py and an ideal diffuse return.
The map is separate from the primary artwork and is not a physical material.
"""
from pathlib import Path
from math import sin,pi,radians
import json
import bpy
import bmesh
import numpy as np
from . import expose
from .focusing import Extend
from .bench import photons as P
from .water import module as water

TOPS=('Limestone','Cobalt rim','Star rule','Dark edge')
MARKS='T0 · Tally marks under the tide'


def encode(grid,name):
    ny,nx,_=grid.shape
    assert np.isfinite(grid).all() and np.min(grid)>=0.
    block=np.ones((ny,nx,4),'f')
    block[:,:,:3]=grid
    tex=bpy.data.images.new('T0 · '+name,width=nx,height=ny,float_buffer=True,alpha=False)
    tex.colorspace_settings.name='Non-Color'
    tex.pixels.foreach_set(block.ravel())
    tex.update()
    tex.pack()
    return tex


def exclusion(light,items):
    """The ordinary sun may still illuminate the rest of the same slab."""
    ref=bpy.data.collections.new('T0 · Exclude the measured tops from direct sunlight')
    assert light.light_linking.receiver_collection is None
    for part in items:
        ref.objects.link(part)
    assert len(ref.collection_objects)==len(items)
    for child in ref.collection_objects:
        child.light_linking.link_state='EXCLUDE'
    light.light_linking.receiver_collection=ref
    return ref


def bind(mat,tex,box,sun, *,level=1.,label='Direct sun'):
    """The explicitly calculated diffuse radiance leaves each outward face.

    Emission closure is the light-map output in Cycles. It contains only
    reflected solar power. No direct emitter sampling of the surface.
    """
    new=mat.copy()
    new.name=mat.name+' · diffuse return'
    new.cycles.emission_sampling='NONE'
    g=Extend(new)
    nodes=g.graph.nodes
    surface,=[n for n in nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output]
    current=surface.inputs['Surface'].links[0].from_node
    diffuse=1.
    if current.type=='BSDF_PRINCIPLED':
        base=current.inputs['Base Color']
        assert current.inputs['Emission Strength'].default_value==0
        assert not current.inputs['Emission Strength'].is_linked
        assert not current.inputs['Metallic'].is_linked
        assert current.inputs['Metallic'].default_value<=.25
        diffuse=1.-current.inputs['Metallic'].default_value
    else:
        assert current.type=='BSDF_DIFFUSE',current.type
        base=current.inputs['Color']
    rho=base.links[0].from_socket if base.is_linked else tuple(base.default_value[:3])
    x,y,w,h=box
    geo=g.add('NewGeometry','Position on receiver',0)
    uv=g.vec('ADD',geo.outputs['Position'],(-x,-y,0.))
    uv=g.vec('MULTIPLY',uv,(1./w,1./h,0.))
    sample=g.add('TexImage',label+' · incident RGB fraction')
    sample.image=tex
    sample.extension='CLIP'
    sample.interpolation='Linear'
    g.link(uv,sample.inputs['Vector'])
    irradiance=g.vec('MULTIPLY',g.place(sample).outputs[0],tuple(sun),label='Direct irradiance')
    flux=g.vec('MULTIPLY',irradiance,rho,label='Albedo × irradiance')
    level*=diffuse
    weight=g.op('MULTIPLY_ADD',geo.outputs['Backfacing'],-level/pi,level/pi,label='Diffuse return to the upper hemisphere')
    exitance=g.add('Emission','Reflected light map · no lamp sampling')
    g.link(flux,exitance.inputs['Color'])
    g.link(weight,exitance.inputs['Strength'])
    add=g.add('AddShader','Indirect and local + precomputed sun')
    g.link(current.outputs[0],add.inputs[0])
    g.link(g.place(exitance).outputs[0],add.inputs[1])
    g.link(g.place(add).outputs[0],surface.inputs['Surface'])
    g.place(surface)
    return new


def horizontal(key):
    return [c*key['energy']*sin(radians(key['elevation'])) for c in key['colour']]


def checked(file,record,parts):
    file=Path(file).resolve()
    rec=json.loads(file.read_text('utf8'))
    assert not rec['empty'] and rec['offset']==.013
    plain=lambda x:json.loads(json.dumps(x))
    for k in ('fit','craft','fittings','natural','version'):
        assert rec[k]==plain(record[k]),k
    for k,h in rec['source'].items():
        if k.startswith('bench/') or k=='expose.py':
            continue
        assert expose.digest(expose.ROOT/k)==h,k
    assert parts['water']['mode']=='turned'
    assert parts['water']['seconds']==0.
    effect=parts['water']
    if 'medium' in rec:
        assert rec['medium']==plain(effect)
    assert rec['coefficients']==[a+b for a,b in zip(effect['absorption_m_inv'],effect['scattering_m_inv'])]
    optics=parts['focusing']
    assert optics['mode']=='ripple' and optics['spectrum']==rec['profile']
    assert rec['harmonics']==plain(list(P.waves(optics['harmonics'])))
    assert rec['pitch']==P.PITCH and rec['bands'][4:]==['red','green','blue']
    assert not rec['air']['ambiguous'] and not rec['water']['ambiguous']
    assert all(not c['disagree'] for c in rec['checks'].values())
    assert rec['maxPowerDifference']<2.e-8
    filename=file.with_suffix('.npy')
    assert rec['map']==expose.digest(filename)
    nx,ny=P.grid()
    maps=np.load(filename,mmap_mode='r',allow_pickle=False)
    assert maps.shape==(4,7,ny,nx) and maps.dtype==np.dtype('<f4')
    assert np.isfinite(maps).all() and np.min(maps)>=0.
    return rec,maps


def split(s,obj,layout):
    """Freeze the bevel result first. Select by plane, normal and footprint."""
    assert not obj.hide_render
    deps=bpy.context.evaluated_depsgraph_get()
    q=bpy.data.meshes.new_from_object(obj.evaluated_get(deps),preserve_all_data_layers=True,depsgraph=deps)
    q.update()
    selected=set()
    area=[0.]*4
    depthError=0.
    for f in q.polygons:
        if f.normal.z<.99999:
            continue
        x,y,z=obj.matrix_world@f.center
        j=min(range(4),key=lambda j:abs(z+layout['stairs'][j][1]))
        start,d=layout['stairs'][j]
        delta=abs(z+d)
        if delta>.0121:
            continue
        a,b=layout['ends'][j]
        u=y-layout['skew']*(x-.9)
        assert a-.00001<=x<=b+.00001 and start-.00001<=u<=layout['back'][j]+.00001
        depthError=max(depthError,abs(z+d-.013))
        selected.add(f.index)
        area[j]+=f.area
    assert min(area)>0 and selected,(obj.name,area)
    def part(top):
        mesh=q.copy()
        mesh.name=obj.name+(' · Tops' if top else ' · Sides')
        old=bmesh.new()
        try:
            old.from_mesh(mesh)
            toss=[f for f in old.faces if (f.index in selected)!=top]
            bmesh.ops.delete(old,geom=toss,context='FACES')
            old.to_mesh(mesh)
        finally:
            old.free()
        mesh.update()
        return mesh
    shape,top=part(False),part(True)
    assert len(top.polygons)==len(selected)
    assert len(top.polygons)+len(shape.polygons)==len(q.polygons)
    total=lambda m:sum(f.area for f in m.polygons)
    difference=total(q)-total(top)-total(shape)
    assert abs(difference)<1.e-5,(obj.name,difference)
    bpy.data.meshes.remove(q)
    obj.modifiers.clear()
    obj.data=shape
    head=bpy.data.objects.new(obj.name+' · Tops',top)
    obj.users_collection[0].objects.link(head)
    head.matrix_world=obj.matrix_world.copy()
    moved=set(p.material_index for p in top.polygons)
    assigned=[head.data.materials[i].name for i in sorted(moved)]
    return head,moved,dict(top=head.name,polygons=len(selected),areas=area,
                           maxVerticalOffset=depthError,areaResidual=difference,materials=assigned)


def build(s,record,parts,file,mode):
    """Hold geometry constant across native, blocked and measured sun."""
    assert mode in ('native','blocked','mapped')
    rec,grid=checked(file,record,parts)
    direct=horizontal(record['natural'])
    key=s.objects[record['natural']['source']]
    original=tuple(o.name for o in s.objects if o.type=='LIGHT')
    layout=parts['water']
    targets,notes=[],[]
    maps=np.zeros((grid.shape[2],grid.shape[3],3),dtype=np.float32)
    # The four footprints are disjoint in plan. Fractional deposits at
    # their seams can overlap inside the final tent filter. Isolate each
    # depth with the receiver mask instead of adding the two planes.
    interior=list(P.masks(layout['stairs'],layout['skew'],
                          layout=dict(ends=layout['ends'],back=layout['back'])))
    assert np.stack(interior).sum(axis=0).max()<=1
    for j,selected in enumerate(interior):
        source=grid[j,4:7].transpose(1,2,0)
        maps[selected]=source[selected]
    tex=encode(maps,'Incident light · '+record['mood'])
    extent=(P.X0,P.Y0,P.WIDTH,P.HEIGHT)
    count=0
    captured={}
    for name in [water.PREFIX+k for k in TOPS]+[MARKS]:
        head,used,entry=split(s,s.objects[name],layout)
        targets.append(head)
        notes.append(entry)
        head.lightgroup='Natural'
        for slot in sorted(used):
            mat=head.data.materials[slot]
            if mat.name not in captured:
                captured[mat.name]=bind(mat,tex,extent,direct,level=1. if mode=='mapped' else 0.)
            head.data.materials[slot]=captured[mat.name]
            count+=1
    if mode!='native':
        exclusion(key,targets)
    bpy.context.view_layer.update()
    assert original==tuple(o.name for o in s.objects if o.type=='LIGHT')
    return dict(mode=mode,receivers=notes,materials=len(captured),slots=count,
                map=tex.name,projection=extent,measureFile=Path(file).name,
                measured=rec['map'],metadata=expose.digest(Path(file)),fractionMax=float(maps.max()),
                sourceHorizontal=direct,source=key.name,excluded=mode!='native',
                newLights=0,model='Direct diffuse return only, first bend, actual sun excluded on tops')
