"""Paired physical trials. Build one scene at a time from the isolated lamp study."""
import argparse
from time import monotonic
import subprocess

import bpy
from .render import HERE, SCRATCH, setup
from .study import DEFAULTS

TRIALS = {'a':'coarse','b':'dense','c':'control'}
SURFACES = {v:v for v in ('smooth','fired','cream','amber')}
GATES = {
    # preset, width, fixed samples
    'head': ('shade',1440,32),
    'pivot': ('pivot',1440,32),
    'desk': ('desk',1296,24),
    'hem': ('hem',1320,32),
    'clutch': ('clutch',1320,32),
    'seat': ('seat',1320,32),
    'bolt': ('bolt',1056,24),
    'unlit': ('unlit',1056,16),
    'lit': ('lit',1056,16),
    'profile': ('profile',1152,20),
    'foot': ('foot',1152,24),
    'dawn': ('dawn',1248,16),
    'night': ('night',1248,16),
    'beam': ('beam',960,16),
}


def triangles(scene):
    graph = bpy.context.evaluated_depsgraph_get()
    count = 0
    for o in scene.objects:
        if 'partId' in o:
            part = o.evaluated_get(graph)
            mesh = part.to_mesh()
            mesh.calc_loop_triangles()
            count += len(mesh.loop_triangles)
            part.to_mesh_clear()
    return count


def encode(src, name, review=False):
    out = HERE/'review' if review else HERE/'evidence'/'form'
    out.mkdir(exist_ok=True,parents=True)
    js = """const sharp = require('node:module').createRequire(require.resolve('./composer/package.json'))('sharp');
    sharp(process.argv[1]).removeAlpha().webp({quality:96, effort:6, smartSubsample:true}).toFile(process.argv[2]).catch(e=>{console.error(e);process.exitCode=1;});"""
    subprocess.run(['node','-e',js,str(src),str(out/(name+'.webp'))],check=True)


def run(job,args):
    start = monotonic()
    key,case,*opts = job.split('-')
    preset,w,spp = GATES[key]
    options = dict(DEFAULTS)
    if opts:
        if opts not in (['raised'],['lowered']):
            raise ValueError('unknown angle')
        options['angleDeg'] = -12 if opts==['raised'] else 12
    if args.review:
        if job not in {'hem-smooth','hem-fired','seat-smooth','seat-fired','bolt-c','hem-final',
                       'unlit-cream','lit-cream','unlit-amber','lit-amber'}:
            raise ValueError('Expected a band review, optical study, hem-final or bolt-c')
        if case!='final':
            w,spp = (1056,16) if key in ('unlit','lit') else (804,16)
    elif args.plates and (case not in TRIALS or key not in ('pivot','head','desk','hem','clutch','seat')):
        raise ValueError('Unexpected trial for form gallery')
    scene = setup(preset,(TRIALS|SURFACES|{'final':'production'})[case],options,args.width or w,args.samples or spp,args.threads)
    print(job,triangles(scene),'evaluated triangles ·', scene.render.resolution_x,'px ·',
          scene.cycles.samples,'samples ·',scene.render.threads,'threads',flush=True)
    test = args.width or args.samples
    dst = SCRATCH/'form'
    dst.mkdir(exist_ok=True,parents=True)
    path = dst / ((args.prefix if test else '')+job+'.png')
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
    if args.review:
        encode(path,'bolt' if key=='bolt' else job,True)
    elif args.plates:
        encode(path,job)
    print(job,round(monotonic()-start,1),'sec',flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('jobs',nargs='+',help='head-a, head-b, head-c, desk, pivot, ...')
    parser.add_argument('--threads',type=int,default=2,choices=range(1,5))
    parser.add_argument('--samples',type=int)
    parser.add_argument('--width',type=int)
    parser.add_argument('--prefix',default='pilot-')
    parser.add_argument('--plates',action='store_true')
    parser.add_argument('--review',action='store_true',help='Save surface, bolt, hem-final and optical comparisons to review/.')
    args=parser.parse_args()
    if (args.plates or args.review) and (args.samples or args.width or args.plates and args.review):
        parser.error('Only publish the specified fixed gates.')
    for job in args.jobs:
        if job in GATES:
            for case in TRIALS:
                run(job+'-'+case,args)
        else:
            run(job,args)


if __name__ == '__main__':
    main()
