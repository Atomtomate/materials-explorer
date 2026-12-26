"""Shadow and contact study. Run from the studio directory."""
import sys,json,copy
from pathlib import Path
import bpy
import numpy as np
from PIL import Image
import hashlib
from reflections import render as r
from alloy import Graph
from hardware import Casting
s=r.s
here=r.root
work=Path('.work/joins').resolve()
work.mkdir(exist_ok=True,parents=True)
rules=json.loads((here/'junctions.json').read_text())
for name,spec in rules['lighting'].items():
    rig=copy.deepcopy(r.rigs['alcove'])
    rig['name']=name
    if name in ('low','lamp'):rig['cards']=rig['cards'][1:]
    rig['lights']+=spec
    r.rigs[name]=rig
def meter(name):
    if name in r.meter:return r.meter[name]
    file=work/(name+'-grey.json')
    if file.exists():
        card=json.loads(file.read_text())
        if card['config']==r.rigs[name]:return card
    initial=r.measure(name,1)
    result=r.measure(name,r.meter['control']['Y']/initial['Y'])
    new=dict(result,rawY=initial['Y'],config=r.rigs[name])
    file.write_text(json.dumps(new,indent=2))
    print(name,new)
    return new

def footprints(obj,z):
    """The casting's planar underside is the template for both halves of a joint."""
    m=obj.matrix_world
    for p in obj.data.polygons:
        if len(p.vertices)<12 or p.normal.z>-.999:continue
        pts=np.array([tuple(m @ obj.data.vertices[i].co) for i in reversed(p.vertices)])
        if abs(pts[:,2].max()-pts[:,2].min())>1e-4 or pts[0,2]>=z:continue
        yield pts[:,:2]

def profile(path,section):
    e=np.roll(path,-1,axis=0)-path
    n=np.stack((e[:,1],-e[:,0]),1)/np.linalg.norm(e,axis=1)[:,None]
    avg=n+np.roll(n,1,axis=0)
    miter=avg/np.maximum(np.sum(n*avg,axis=1,keepdims=True),.55)
    return [[(x,y,z) for x,y in path+offset*miter] for offset,z in section]

def finish_map(paths):
    """Local broken shellac at fixed contact edges, packed as dirt, rub, compression."""
    digest=hashlib.sha256(np.concatenate(paths).tobytes()+Path(__file__).read_bytes()).hexdigest()[:14]
    key='seats-'+digest
    filename=work/(key+'.png')
    if filename.exists():return key
    scale=4
    w,h=1200*scale,200*scale
    dist=np.full((h,w),7.,dtype=np.float32)
    for path in paths:
        for (x,y),(xx,yy) in zip(path,np.roll(path,-1,axis=0)):
            left,right=int((min(x,xx)-7)*scale),int((max(x,xx)+7)*scale)
            lo,hi=int((min(y,yy)-7)*scale),int((max(y,yy)+7)*scale)
            a,b=np.ogrid[lo:hi,left:right]
            ax=(b+.5)/scale-x
            ay=(a+.5)/scale-y
            dx,dy=xx-x,yy-y
            u=np.clip((ax*dx+ay*dy)/(dx*dx+dy*dy),0.,1.)
            d=np.hypot(ax-dx*u,ay-dy*u)
            tile=dist[lo:hi,left:right]
            np.minimum(tile,d,out=tile)
    rng=np.random.default_rng(108)
    def field(sx,sy):
        tile=rng.random((int(h/sy),int(w/sx)),dtype=np.float32)
        return np.asarray(Image.fromarray(tile).resize((w,h),Image.Resampling.BICUBIC))
    broad=field(46,27)
    streaks=field(13,2.4)
    grain=field(2,1.4)
    broken=1.5*(streaks-.5)+1.4*(broad-.5)+.6*(grain-.5)
    inner=np.exp(-np.maximum(dist-.4,0)/1.92)
    edge=np.clip(1.-dist/5.6,0,1)
    # Keep exposed fibres in short, disconnected flecks. The underlying wood controls hue.
    grime=inner*np.clip(.78-broken,0,1)
    rub=edge*np.clip(2.2*(broken-.24),0,1)
    compressed=np.clip(1.-dist/2.5,0,1)
    packed=np.stack((grime,rub,compressed),axis=2)
    Image.fromarray((packed[::-1]*255+.5).astype('uint8')).save(filename)
    return key

def scuff(drawer,paths,strength):
    wood=drawer.data.materials[0].copy()
    drawer.data.materials[0]=wood
    g=Graph(wood)
    source=lambda name:g.bs.inputs[name].links[0].from_socket
    uv=g.pos2((1/1200,0,0),(0,1/200,0))
    grime,rub,weight=g.rgb(g.tex('joins/'+finish_map(paths),uv))
    dark=g.mix(g.lin(grime,strength,0),source('Base Color'),(.23,.18,.12,1),'MULTIPLY')
    g.put('Base Color',g.mix(g.lin(rub,strength,0),dark,(2.25,1.88,1.57,1),'MULTIPLY'))
    for name in ('Roughness','Coat Roughness'):
        g.put(name,g.math('MINIMUM',g.math('ADD',source(name),g.lin(grime,.42*strength,0)),1))
    weight=g.math('MAXIMUM',weight,rub)
    g.put('Coat Weight',g.math('MULTIPLY',source('Coat Weight'),g.lin(weight,-strength,1)))

def install(m,objects):
    bpy.context.view_layer.update()
    face=rules['receiver']
    drawer=bpy.data.objects[face['name']]
    parts=[]
    cavities=Casting(0)
    seats=Casting(0)
    bits=Casting(0)
    holes=[]
    paths=[]
    for kind,joint in rules['joints'].items():
        for index in joint['objects']:
            obj=objects[index]
            if 'cut' in joint:
                pads=list(footprints(obj,face['faceZ']))
                if len(pads)!=joint['pads']:raise ValueError((obj.name,len(pads)))
                for path in pads:
                    cavities.loft(profile(path,joint['cut']),'wood')
                    seats.loft(profile(path,rules['step']),rules['surfaces'])
                    paths.append(path)
                for offset,y,radius,end in rules['fixings'][kind]:
                    pos=(obj.location.x+offset,y,0.)
                    holes.append(pos)
                    bits.turn(pos,[(radius,end),(radius,-2.62),(radius+.28,-2.34),(radius+1.23,-1.64),(radius+1.4,1)],'wood')
                    seats.turn(pos,[(radius-.5,end+.35),(radius-.2,end+.88),(radius-.2,-1.46)],'bronze')
            obj.location.z+=joint['standOff']
            obj.location.y-=joint.get('settle',0)
    for form,title in ((cavities,'Seat template'),(bits,'Post bores and pilots')):
        cutter=form.finish(m,title)
        cutter.hide_render=True
        cutter.display_type='WIRE'
        boolean=drawer.modifiers.new(title,'BOOLEAN')
        boolean.operation='DIFFERENCE'
        boolean.object=cutter
        boolean.solver='EXACT'
    parts.append(seats.finish(m,'Brass shoulders'))
    if face['wear']:scuff(drawer,paths,face['wear'])
    bpy.context.view_layer.update()
    dep=bpy.context.evaluated_depsgraph_get()
    fitted=drawer.evaluated_get(dep)
    inverse=drawer.matrix_world.inverted()
    for path in paths:
        x,y=path.mean(axis=0)
        hit,pt,_,_=fitted.ray_cast(inverse @ r.Vector((x+10,y,3)),(0,0,-1))
        if not hit or abs((drawer.matrix_world @ pt).z-rules['step'][0][1])>.001:
            raise ValueError('Check recess',x,y)
    for x,y,z in holes:
        hit,pt,_,_=fitted.ray_cast(inverse @ r.Vector((x,y,3)),(0,0,-1))
        if hit and (drawer.matrix_world @ pt).z>-10:raise ValueError('Check bore',x,y)
    print('Fitted',list(map(len,paths)),len(holes),'pins',len(fitted.data.vertices))
    return parts

def capture(name,test,width,samples,tag):
    card=meter(name)
    m=s.start('touch')
    r.cabinet.cabinet(m,'blend')
    args=test.split('-')
    view=args[0]
    lifted='up' in args
    objects=r.hardware.build(m,52 if lifted else 0)
    if 'set' in args:objects.extend(install(m,objects))
    if 'open' in args or 'bare' in args or 'mask' in args:
        for obj in objects:
            obj.visible_camera=False
            if 'bare' in args:obj.hide_render=True
            if 'mask' in args:obj.visible_shadow=False
    r.chasing.build(m)
    r.dial.build(m)
    cam={'case':((600,360,0),(1200,720),(0,0)),
         'pull':((232,101,0),(360,216),(0,0)),
         'foot':((130,123,7),(136,81.6),(-1.22,-.43)),
         'plate':((434,98,4),(138,82.8),(-1.15,-.34))}[view]
    r.draw(name,card['gain'],work/f'{tag}{name}-{test}.png',width,samples,*cam)

if __name__=='__main__':
    args=sys.argv[1:]
    for name in args[0].split(','):
        for test in args[1].split(','):
            capture(name,test,int(args[2]),int(args[3]),args[4] if len(args)>4 else '')
