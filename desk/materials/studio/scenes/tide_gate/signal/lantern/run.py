"""Meter a concentrated centre in the locked model-9 globe, through its actual wall."""
from argparse import ArgumentParser
import json
from math import hypot
from pathlib import Path
import struct
import time

import bpy
import cycles_device

from .. import kite, module, prism
from ..edge import option as edge, pale
from ..edge import run as field
from ..globe import rig, trace
from ..size import fit
from . import option


MARKS = (294,342,402,414)
ROOT = field.BASE/'signal'/'lantern-9'
CASES = ('plain','pin','soft')


def save(path, record):
    path.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def source():
    libs = (module,kite,prism,field,edge,pale,trace,rig,fit,option)
    parts = [Path(m.__file__).resolve() for m in libs]+[Path(__file__).resolve()]
    return {p.relative_to(parts[0].parent).as_posix():rig.digest(p) for p in parts}


def passive(ob):
    def row(material):
        inp = material.node_tree.nodes.get('Principled BSDF').inputs
        return [list(inp['Base Color'].default_value[:3])]+[inp[k].default_value
                for k in ('Roughness','IOR','Transmission Weight','Metallic')]
    return {m.name.removeprefix(module.PREFIX):row(m) for m in ob.data.materials}


def meshcheck(s, ref):
    rose = s.objects[trace.ROSE]
    h = fit.hardware(s)
    assert h['contacts']==ref['hardware']['contacts']
    assert abs(h['volumeCm3']-ref['hardware']['volumeCm3'])<1e-4
    body = passive(rose)
    for k,v in body.items():
        assert v==ref['passive'][k.split(' ')[0]],k
    assert len(body)==13
    return dict(hardware=h,passive=body)


def power(ob, ref, active):
    data = fit.budget(ob)
    assert data['table']==ref['table']
    assert data['faces']['Table']==ref['faces']['Table']
    for i,channel in enumerate(data['total']):
        assert abs(channel-ref['total'][i])<max(1e-10,ref['total'][i]*1e-6)
    if active:
        assert all(m.cycles.emission_sampling=='FRONT' for m in ob.data.materials)
    else:
        assert all(q['radiance']==0 for q in data['faces'].values())
    return data


def prepare(s, bevel):
    ob = s.objects[trace.ROSE]
    if bevel!='base':
        edge._tint(ob,field.COLOURS[bevel])
    ref = dict(hardware=fit.hardware(s),passive=passive(ob),budget=fit.budget(ob))
    mesh = ob.data
    slots = option._cut(mesh)
    bpy.context.view_layer.update()
    shape = meshcheck(s,ref)
    source = []
    for m in mesh.materials:
        ink,power = option._sockets(m)
        source.append((tuple(ink.default_value),power.default_value))

    def apply(active,pattern):
        for m,(rgb,gain) in zip(mesh.materials,source):
            ink,power = option._sockets(m)
            ink.default_value = rgb
            power.default_value = gain
        result = option._paint(mesh,slots,active,pattern)
        bpy.context.view_layer.update()
        assert passive(ob)==shape['passive']
        return result

    return ref,shape,apply


def rle(ids):
    runs = []
    for i in sorted(ids):
        if runs and i==sum(runs[-1]):
            runs[-1][1]+=1
        else:
            runs.append([i,1])
    return runs


def registration(s,rec,geom):
    # Reuse the registered full-size marks. Only their light values will vary.
    proof = field.aperture(s,rec,geom)
    tree = trace.Tree(s,(*trace.SELECT,rec['parts']['sockets']['object']))
    shell = trace.Tree(s,(trace.SHELL,))
    eye = trace.Sensor(s)
    target = (0.,-.048,0.)
    tip = eye.solve(shell,target)*.5
    bare = eye.project(target)*.5
    marks = trace.marks(eye,tree,shell)
    old = json.loads((geom/'kite.json').read_text(encoding='utf-8'))['view']
    witness = {k:dict(native=old['marks'][k]['ids'],double=q['pixels']) for k,q in marks.items()}
    for k in witness.values():
        for i,j in k['double']:
            assert MARKS[0]<=i<MARKS[2] and MARKS[1]<=j<MARKS[3]

    # Pixel centres on the actual assembled surface. Clear paths cross the near
    # shell first and encounter the rear wall next, without hitting the stone.
    x0,y0,x1,y1 = field.BOX
    facets = ('Pin','Skirt','Ray','Spine','Ice','Deep','Frost','Girdle','Heart')
    hits = {k:[] for k in (*facets,'stone','ivory','engraving','hoop','gap','wall')}
    clear = set()
    for j in range(y0,y1):
        for i in range(x0,x1):
            q = tree.through(eye.o,eye.ray(2*i+1,2*j+1))
            p = 1024*j+i
            h = q.hit
            if h is None:
                continue
            if h.obj==trace.SHELL and q.exit:
                clear.add(p)
            if h.obj==trace.ROSE:
                hits['stone'].append(p)
                k = h.mat.split(' ')[-1]
                if k in hits:
                    hits[k].append(p)
            if h.obj==trace.IVORY:
                hits['ivory'].append(p)
            if h.obj==trace.RIM:
                hits['engraving'].append(p)
            if h.obj==trace.HOOPS and h.p.y<-.31:
                hits['hoop'].append(p)
    # Erode the clear paths by two native pixels before testing the glass.
    for p in sorted(clear):
        i,j = p%1024,p//1024
        if not all(p+1024*y+x in clear for y in range(-2,3) for x in range(-2,3)):
            continue
        r = hypot(i+.5-229,j+.5-187)
        if r<=46:
            hits['gap'].append(p)
        if 50<=r<=75:
            hits['wall'].append(p)
    assert len(hits['stone'])==2068 and all(hits.values())
    assert sorted(p for k in facets for p in hits[k])==hits['stone']
    assert hits['stone']==[y*1024+x for x,y in old['masks']['stone']]
    return dict(proof=proof,tip=list(tip),bare=list(bare),marks=witness,
                count={k:len(v) for k,v in hits.items()},masks={k:rle(v) for k,v in hits.items()})


def validate(device,expected,shape,bevel):
    checks = []
    for mood,switch,state,pattern in (('day',True,'field','pin'),('day',True,'field','soft'),
           ('night',False,'field','pin'),('dawn',True,'control','pin'),
           ('night',True,'control','soft'),('dawn',True,'field','soft'),
           ('dawn',True,'field','pin'),('night',True,'field','pin'),('night',True,'field','plain')):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s = bpy.context.scene
        assert device==cycles_device.configure(s,device['backend'])
        s['tideStar'],s['tideMood'] = switch,mood

        def signature():
            return (s.world,s.camera,s.compositing_node_group,s.render.engine,s.cycles.samples,
                    s.render.resolution_x,s.render.resolution_y,tuple(s.items()))
        before = signature()
        report = option.build(s,state,bevel=bevel,pattern=pattern)
        bpy.context.view_layer.update()
        assert signature()==before and not bpy.data.lights and len(s.objects)==5
        active = mood!='day' and state=='field' and switch
        assert active==report['active']
        ob = s.objects[trace.ROSE]
        assert passive(ob)==shape['passive'] and fit.hardware(s)==shape['hardware']
        output = fit.budget(ob)
        strengths = [v['radiance'] for v in output['faces'].values()]
        if active:
            assert output==expected[pattern]
        else:
            assert not any(strengths) and not any(output['total'])
        for obj in s.objects:
            if obj==ob:
                continue
            for m in obj.data.materials:
                for n in m.node_tree.nodes:
                    assert n.type!='EMISSION'
                    if n.type=='BSDF_PRINCIPLED':
                        assert n.inputs['Emission Strength'].default_value==0
        checks.append(dict(mood=mood,state=state,pattern=pattern,switch=switch,active=active,
                           gains=strengths,output=output['total']))
    return checks


def fullsize(s,r,marks):
    if not marks:
        return
    x0,y0,x1,y1 = MARKS
    opts = s.render
    opts.resolution_x,opts.resolution_y = 2048,1152
    opts.border_min_x,opts.border_max_x = x0/2048,x1/2048
    opts.border_min_y,opts.border_max_y = (1152-y1)/1152,(1152-y0)/1152
    r.update(fullSize=[2048,1152],size=[x1-x0,y1-y0],clip=list(MARKS))


def run():
    cli = ArgumentParser(description=__doc__)
    cli.add_argument('mood',choices=['day','night','dawn'])
    cli.add_argument('cases',nargs='*',help='plain, soft, pin or append 2 for the repeat')
    cli.add_argument('--root',type=Path,default=field.BASE/'joint'/'model-9')
    cli.add_argument('--geom',type=Path,default=field.BASE/'signal'/'globe-4'/'geometry')
    cli.add_argument('--dest',type=Path,default=ROOT)
    cli.add_argument('--audit',action='store_true',help='Audit geometry and switches, no render')
    cli.add_argument('--bevel',choices=list(field.COLOURS),default='base')
    cli.add_argument('--off',action='store_true',help='Disable only Star before assembly')
    cli.add_argument('--marks',action='store_true',help='108 × 72 crop at double the sensor resolution')
    args = cli.parse_args()
    args.dest.mkdir(parents=True,exist_ok=True)
    audit = args.dest/'audit.json'
    folder = args.dest/('marks' if args.marks else 'frames')
    folder.mkdir(exist_ok=True)
    tagbase = args.mood+('-off' if args.off else '')
    if args.audit:
        assert args.mood=='night' and not args.cases and not args.marks and not args.off
        if audit.exists():
            raise FileExistsError(audit)
    else:
        assert args.cases and len(args.cases)==len(set(args.cases))
        test = json.loads(audit.read_text(encoding='utf-8'))
        assert args.bevel==test['bevel'] and test['worker']==source()
        for case in args.cases:
            assert case.removesuffix('2') in CASES
            if (folder/(tagbase+'-'+case+'.json')).exists():
                raise FileExistsError(case)
    expose,rec = field.lock(args.root,args.mood)
    s,r = field.assemble(expose,rec,not args.off)
    active = r['lights']['Star']
    ob = s.objects[trace.ROSE]
    assert ob.lightgroup=='Star'
    ref,shape,apply = prepare(s,args.bevel)
    assert ref['hardware']['contacts']==shape['hardware']['contacts']
    faces = r['faces']+len(ob.data.polygons)-r['parts']['signal']['faces']

    if args.audit:
        sites = registration(s,rec,args.geom)
        print('Tip',sites['tip'],'through glass and',sites['bare'],'bare')
        print('Positions',sites['count'])
        expected,details = {},{}
        for case in CASES:
            details[case] = apply(True,case)
            expected[case] = power(ob,ref['budget'],True)
            print(case,details[case],expected[case]['total'])
        checks = validate(r['device'],expected,shape,args.bevel)
        save(audit,dict(device=r['device'],model=field.LOCK,bevel=args.bevel,worker=source(),
                ref=ref,shape=shape,sites=sites,settings=details,energy=expected,
                guards=checks,faces=faces))
        print('Checks',len(checks),'complete')
        return
    assert shape==test['shape'] and faces==test['faces']
    assert field.aperture(s,rec,args.geom)==test['sites']['proof']
    fullsize(s,r,args.marks)
    for case in args.cases:
        tag = tagbase+'-'+case
        pattern = case.removesuffix('2')
        s.cycles.seed = 7643 if case.endswith('2') else 1827
        treatment = apply(active,pattern)
        area = power(ob,ref['budget'],active)
        if active:
            assert area==test['energy'][pattern]
        keys = ('device','version','size','exposure','volumeBounces','clampIndirect','camera',
                'fullSize','clip','samples','mood','natural','lights','lightgroups','objects','faces')
        meta = {k:r[k] for k in keys}
        meta.update(seed=s.cycles.seed,tag=tag,model=field.LOCK[args.mood],audit=rig.digest(audit),
                    worker=source(),treatment=treatment,active=active,modifiedFaces=faces,
                    outwardRGB=area['total'],bevel=args.bevel)
        print('Ready',tag,'Star',active,'pixel gate',r['size'],'seed',s.cycles.seed)
        expose.compositor(s,folder,tag,r['lightgroups'],False)
        s.render.filepath = str(folder/(tag+'.png'))
        t = time.monotonic()
        if 'FINISHED' not in bpy.ops.render.render(write_still=True):
            raise RuntimeError('Cancelled')
        meta['wallIncludingQueue'] = round(time.monotonic()-t,3)
        with (folder/(tag+'.png')).open('rb') as f:
            assert list(struct.unpack('>II',f.read(24)[16:24]))==r['size']
        files = [tag+'.png',tag+'.exr']+[tag+'-'+x+'.exr' for x in r['lightgroups']]
        meta['files'] = {k:rig.digest(folder/k) for k in files}
        save(folder/(tag+'.json'),meta)
        print('Saved',tag,meta['wallIncludingQueue'])


if __name__=='__main__':
    run()
