"""Calibrated lamp windows. All other furniture and the original room rig stay fixed."""
import argparse
import re
import subprocess
import json
from time import monotonic

import bpy
from mathutils import Vector as V

from scenes.edition.inspection.render import register
from scenes.trial import lighting, workshop as w
from .render import setup, SCRATCH, HERE

GATES = {'whole':(2,[1234,222,430,570]), 'part':(6,[1336,266,268,190]),
         'macro':(18,[1378,356,88,66])}
WORK = SCRATCH/'finish'


def surfaces(scene):
    shade = scene.objects['Spun shade']
    slots = [slot.material for slot in shade.material_slots]
    def named(label):
        material, = [mat for mat in slots if label in mat.name]
        return material
    return named('Kiln blue · shade'),named('Bell · radial brush')


def rougher(scene):
    """Raise only base and coat roughness. Preserve the existing spatial variations."""
    for material in surfaces(scene):
        graph=material.node_tree
        bs=graph.nodes['Principled BSDF']
        for field in ('Roughness','Coat Roughness'):
            sock=bs.inputs[field]
            add=graph.nodes.new('ShaderNodeMath')
            add.operation='ADD'
            add.use_clamp=True
            add.inputs[1].default_value=.095
            graph.links.new(sock.links[0].from_socket,add.inputs[0])
            graph.links.new(add.outputs[0],sock)


def strip(scene):
    """Fixed diagnostic light. Find its position once from the straight control."""
    # Registered ray through enamel between stars. Reflection across the
    # turned cone's normal gives the direction from the surface to a card.
    x,y = 1378+584/18,356+660/18
    eye=V(w.EYE)
    ray=V((x*w.WIDTH/1664-w.WIDTH/2,w.HORIZON-y*w.WIDTH/1664,-w.FOCAL)).normalized()
    g=bpy.context.evaluated_depsgraph_get()
    hit,p,n,index,obj,_=scene.ray_cast(g,eye,ray)
    assert hit and obj.name=='Spun shade', (p,n,obj)
    print('Card probe',list(p),list(n),obj.data.materials[obj.data.polygons[index].material_index].name,flush=True)
    # Calibrated once on the current die. Preserve the exact emitter pose
    # even when a new row near the band changes the local face normal.
    return [408.974823,243.467453,-31.374279],[233.822311,501.574829,40.055531]


def light_test(scene,points):
    p,eye=points
    lighting.panel('Finish inspection strip',eye,p,(15,265),20600,(1,.94,.87))


def store_image(path,report,key,publish):
    # Crop only the denoiser guard. Preserve native image samples.
    w,h=report['width'],report['height']
    left,top,right,bottom=report['registration']['paddingLTRB']
    out=(HERE/'evidence'/'finish' if publish else WORK)
    out.mkdir(exist_ok=True,parents=True)
    sharp="""const sharp=require('node:module').createRequire(require.resolve('./composer/package.json'))('sharp');
    const [src,png,out,w,h,left,top]=process.argv.slice(1);
    const image=sharp(src).extract({left:+left,top:+top,width:+w,height:+h});
    (async()=>{await image.clone().png().toFile(png);
    await image.webp({quality:96,effort:6,smartSubsample:true}).toFile(out)})().catch(err=>{console.error(err);process.exitCode=1;});"""
    subprocess.run(['node','-e',sharp,str(path),str(WORK/(key+'.png')),str(out/(key+'.webp')),
                    str(w),str(h),str(left),str(top)],check=True)


def run(job,args):
    start=monotonic()
    light,finish=job.split('-')
    scene=setup('dawn','control' if finish in ('current','rough') else finish,None,
                1664,args.samples,args.threads)
    points=strip(scene)
    if finish=='rough':
        rougher(scene)
    elif finish not in ('current','formed','rails','glaze','pooled','coined','production'):
        raise ValueError(finish)
    if light=='rake':
        # All variants use the fixed physical strip coordinates.
        light_test(scene,points)
    elif light!='dawn':
        raise ValueError(light)
    scene.cycles.use_denoising=not args.noisy
    bpy.context.view_layer.update()
    factor,rect=GATES[args.view]
    factor=args.factor or factor
    view=dict(rect=rect, factor=factor)
    report=dict(width=rect[2]*factor,height=rect[3]*factor,
                samples=args.samples,denoise=not args.noisy,card=points,
                registration=register(scene,view))
    key = args.prefix+(args.view+'-' if args.view!='macro' else '')+job
    path = WORK/(key+'-padded.png')
    (WORK/(key+'.json')).write_text(json.dumps(report,indent=2))
    print(key,'max registration error',report['registration']['maxErrorPx'],flush=True)
    if args.check:
        return
    scene.render.filepath=str(path)
    bpy.ops.render.render(write_still=True)
    store_image(path,report,key,args.plates)
    print(key,args.samples,'spp',round(monotonic()-start,1),'s',flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('jobs',nargs='+')
    parser.add_argument('--threads',type=int,default=2,choices=range(1,5))
    parser.add_argument('--samples',type=int,default=12)
    parser.add_argument('--view',choices=list(GATES),default='macro')
    parser.add_argument('--factor',type=int)
    parser.add_argument('--prefix',default='')
    parser.add_argument('--plates',action='store_true')
    parser.add_argument('--noisy',action='store_true')
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    if not re.fullmatch('[a-z0-9-]*',args.prefix) or (args.factor is not None and args.factor<1) or args.samples<1:
        parser.error('Use a lowercase trial prefix and positive sampling values')
    if not args.prefix and not args.plates and (args.noisy or args.factor or args.samples!=12):
        parser.error('Add --prefix to keep unmatched diagnostic PNGs separate')
    if args.plates and (args.noisy or args.prefix or args.samples!=12 or args.factor):
        parser.error('Only publish matched full-size trials')
    WORK.mkdir(exist_ok=True,parents=True)
    for job in args.jobs:
        run(job,args)


if __name__=='__main__':
    main()
