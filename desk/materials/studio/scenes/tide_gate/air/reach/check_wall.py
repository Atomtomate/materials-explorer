"""Paired density samples before/after the unit-Jacobian wall warp."""
import json
from hashlib import sha256
from pathlib import Path
import sys
import bpy
import cycles_device
import numpy as np
from scenes.tide_gate.air import wind,wall
from pathcheck import values


def forward(points,bank,roll):
    # Independent forward map. The material itself uses the inverse.
    a,b = roll.scale
    stretch = np.array([a,b,1/(a*b)])
    origin = np.array(bank['centre'])
    floor = origin[2]-bank['radii'][2]
    base = np.array([*roll.xy,floor+bank['radii'][2]/(a*b)])
    world = base+(points-origin)*stretch
    x,y,z = world.T
    h = .5*roll.rise*(1+np.cos(roll.frequency*(x-roll.crest-roll.shear*(y-roll.xy[1]))))
    if roll.start:
        left,right = roll.start
        u = np.clip((x-left)/(right-left),0.,1.)
        h *= u*u*(3-2*u)
    z += h
    return world


def build(which,mood,state='field',enabled=False):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.render.engine = 'CYCLES'
    device = cycles_device.configure(s)
    s['tideMood'] = mood
    for name in ('Star','Pilot','Cabin','Buoys','Beam','Near','Far','Watch'):
        s['tide'+name]=enabled
    s.world = bpy.data.worlds.new('Protected')
    s.camera = bpy.data.objects.new('Protected',bpy.data.cameras.new('Protected'))
    s.collection.objects.link(s.camera)
    def guard():
        return (s.camera,s.world,s.render.engine,s.cycles.device,s.render.resolution_x,
                s.render.resolution_y,s.view_settings.look,s.view_settings.exposure,
                s.cycles.samples,s.cycles.volume_bounces,tuple(s.items()),s.render.filepath)
    witness = guard()
    info = which.build(s,state)
    assert guard()==witness
    assert not bpy.data.lights and not info['emitters']
    assert info['state']==state and info['mood']==mood
    assert len(info['banks'])+1==len(s.objects)
    json.dumps(info,allow_nan=False)
    for bank in info['banks']:
        obj=s.objects['T1 · '+bank['name']]
        assert obj.type=='MESH' and not obj.data.validate()
        assert all(p.normal.dot(p.center)>0 for p in obj.data.polygons)
        for v in obj.data.vertices:
            x,y,z=v.co+obj.location
            assert -66<=x<=66 and 3.5<=y<=104 and .13<=z<=12
        tree = obj.active_material.node_tree
        assert all(link.is_valid for link in tree.links)
        out = next(n for n in tree.nodes if n.type=='OUTPUT_MATERIAL')
        assert not out.inputs['Surface'].is_linked
        total = out.inputs['Volume'].links[0].from_node
        assert total.type=='ADD_SHADER'
        scatter,loss = (a.links[0].from_node for a in total.inputs)
        assert scatter.type=='VOLUME_SCATTER' and loss.type=='VOLUME_ABSORPTION'
        assert scatter.phase=='HENYEY_GREENSTEIN'
        assert abs(scatter.inputs['Anisotropy'].default_value-bank['g'])<1.e-6
        assert tuple(scatter.inputs['Color'].default_value)==tuple(loss.inputs['Color'].default_value)
        assert scatter.inputs['Density'].links[0].from_socket==loss.inputs['Density'].links[0].from_socket
    return s,{b['name']:b for b in info['banks']},device


def check(dest):
    seed,n = 3581,65536
    rng=np.random.default_rng(seed)
    s,base,device=build(wind,'dawn')
    raw={}
    for name in wall.ROLLS:
        b=base[name]
        pts=np.array(b['centre'])+rng.uniform(-1,1,(n,3))*np.array(b['radii'])
        samples=values(s,s.objects['T1 · '+name].active_material,pts)
        raw[name]=(pts,samples)
    s,current,_=build(wall,'dawn',enabled=True)
    assert set(base)==set(current)
    assert {k for k in current if current[k]!=base[k]}==set(wall.ROLLS)
    result={'seed':seed,'pointsEach':n,'device':device,'version':bpy.app.version_string,
            'source':{Path(f).name:sha256(Path(f).read_bytes()).hexdigest()
                      for f in (wind.__file__,wall.__file__,__file__)},'banks':{}}
    for name,roll in wall.ROLLS.items():
        b,c=base[name],current[name]
        obj=s.objects['T1 · '+name]
        mat=obj.active_material
        points,sigma=raw[name]
        position=forward(points,b,roll)
        assert (np.abs(position-c['centre'])<=np.array(c['radii'])+1.e-6).all()
        alternate=values(s,mat,position)
        # Sample each box face, including the transitional region at the edge.
        face_points = []
        for axis in range(3):
            for side in (-1,1):
                q=rng.uniform(-1.,1.,(500,3))
                q[:,axis]=side
                face_points.append(np.array(c['centre'])+np.array(c['radii'])*q)
        edge=values(s,mat,np.concatenate(face_points))
        assert edge.max()<1.e-7
        epsilon=1.e-5
        a=points[:200]
        jacobian=np.stack([(forward(a+e,b,roll)-forward(a-e,b,roll))/(2*epsilon)
                           for e in epsilon*np.eye(3)],axis=-1)
        error=float(abs(np.linalg.det(jacobian)-1).max())
        assert error<1.e-7
        volume=float(8*np.prod(b['radii']))
        previous=volume*float(np.mean(sigma,dtype=np.float64))
        revised=volume*float(np.mean(alternate,dtype=np.float64))
        deviation=float(np.mean(np.abs(sigma-alternate))/np.mean(sigma))
        assert deviation<.001 and abs(revised/previous-1)<.0005
        result['banks'][name]=dict(centre=c['centre'],radii=c['radii'],source=b,
            map=c['roll'],crossSection_m2=[previous,revised],meanRelativeDeviation=deviation,
            largestAbsolutePerM=float(abs(sigma-alternate).max()),determinantError=error,
            edgeMaxPerM=float(edge.max()))
        print(name,'projected sample mismatch',deviation,'integrated cross-section',previous,revised)
    for mood,enabled in (('day',True),('day',False),('night',True),('night',False)):
        assert build(wall,mood,enabled=enabled)[1]==current
    assert build(wall,'day','control',True)[1]==base
    if dest:
        Path(dest).write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print('Wall limits, switches, field invariance and control verified')


if __name__=='__main__':
    check(sys.argv[1] if len(sys.argv)>1 else None)
