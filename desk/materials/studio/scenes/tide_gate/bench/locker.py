"""Direct and scattered dawn light in the hoist locker, with the entire harbour built."""
from argparse import ArgumentParser, Namespace
import json
from math import sin, cos, tan, radians
from pathlib import Path
import bpy
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector
from .. import expose
from ..dust import module as locker
from .paths import visible_shells, trace, axis
from .solar import sample

# Pair each shutter state with the same lint, fine suspension alone and clean air.
# A second matched pair uses a different path tracing seed, preserving fibre geometry.
CASES = ('field','closed','air','closed-air','control','closed-clear','repeat','repeat-air')


def write(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


def project(s,point):
    x,y,z = world_to_camera_view(s,s.camera,Vector(locker.world(point)))
    assert z>0
    return (x*s.render.resolution_x,(1-y)*s.render.resolution_y)


def survey(args):
    s,record = expose.assemble(args,'dawn')
    key = record['natural']
    bank = list(visible_shells(s,bpy.context.evaluated_depsgraph_get()))
    def rays(a):
        return sample(s,bank,a,key['elevation'],key['angle'],197)
    morning = rays(key['azimuth'])
    reference = rays(25)
    reach = {v['index']:v['clear'] for v in morning['byFleck']}
    eye = s.camera.location.copy()
    d = axis(key['azimuth'],key['elevation'])
    def visible(p):
        return trace(bank,p,(eye-p).normalized(),(eye-p).length)[0] is None
    specs = []
    for i,(point,u,v) in enumerate(locker.layout()):
        c,p = Vector(point),Vector(locker.world(point))
        vertices = [project(s,c+t) for t in (-u,v,u,-.84*v)]
        area = abs(sum(x*q-y*r for (x,y),(r,q) in zip(vertices,vertices[1:]+vertices[:1])))/2
        specs.append(dict(id=i,xy=project(s,c),lengthMM=2*u.length*1000,
                          widthMM=1.84*v.length*1000,areaPx=area,
                          visible=visible(p),sun=trace(bank,p,d)[0] is None,rim=reach.get(i,0)))
    # Centreline of the lower slot, projected without hand-picking bright pixels.
    # This is the component method translated to the new sun direction.
    a = radians(key['azimuth'])+locker.PHI
    anchor = (.42742,.17003,1.077)
    strip,targets = [],[]
    for u in (-.023,.085):
        horizontal = (anchor[0]-u)/sin(a)
        v,z = anchor[1]-horizontal*cos(a),anchor[2]-horizontal*tan(radians(key['elevation']))
        p = Vector(locker.world((u,v,z)))
        assert visible(p),('Strip outside view',p)
        assert not trace(bank,p,d)[0],('Strip in shadow',p)
        targets.append(p)
        strip.append(project(s,(u,v,z)))
    s.objects[locker.PREFIX+locker.BLIND].location.z += .064
    bpy.context.view_layer.update()
    bank = list(visible_shells(s,bpy.context.evaluated_depsgraph_get()))
    shut = rays(key['azimuth'])
    assert shut['sunlit']==0
    assert all(trace(bank,p,d)[0] for p in targets)
    result = dict(width=args.width,height=s.render.resolution_y,camera=record['camera'],
                  device=record['device'],fit=args.fit,fittings=args.fittings,craft=args.craft,source=record['source'],strip=strip,clumps=specs,
                  dawn=morning,shut=shut,priorAngle=reference)
    print('Hatch',len(specs),'at',strip,'open',morning['sunlit'],'closed',shut['sunlit'],
          'facing camera and centre',sum(p['sun'] and p['visible'] for p in specs),flush=True)
    write(args.dest/'survey.json',result)
    return result


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('--width',type=int,default=1440)
    parser.add_argument('--samples',type=int,default=112)
    parser.add_argument('--cases',nargs='+',choices=CASES,default=CASES)
    parser.add_argument('--survey',action='store_true')
    expose.fitting.arguments(parser)
    ns = parser.parse_args()
    path = ns.dest/'survey.json'
    ns.dest.mkdir(exist_ok=True,parents=True)
    args = Namespace(view='hatch',width=ns.width,samples=ns.samples,seed=1827,bounces=5,
                     lamps=['all'],groups=False,layers=False,without=[],control=[],
                     shut=False,hide_fibres=False,dest=ns.dest,suffix='',replace=False,
                     save=False,check=False,ev=1.75,fit=ns.fit,fittings=ns.fittings,craft=ns.craft)
    if not path.is_file():
        info = survey(args)
    else:
        info = json.loads(path.read_text(encoding='utf8'))
        assert info['craft']==args.craft
        assert info['width']==args.width and info['fit']==args.fit and info['fittings']==args.fittings
    for name,expected in info['source'].items():
        assert expose.digest(expose.ROOT/name)==expected,name
    if ns.survey:
        return
    for case in ns.cases:
        args.suffix = case
        args.seed = 948 if case.startswith('repeat') else 1827
        args.control = ['dust'] if case in ('control','closed-clear') else []
        args.shut = case.startswith('closed')
        args.hide_fibres = case.endswith('air')
        print('Integrated hatch',case,flush=True)
        expose.run(args,'dawn',info['device'])
        result = json.loads((ns.dest/('dawn-'+case+'.json')).read_text(encoding='utf8'))
        assert result['source']==info['source'] and result['camera']==info['camera']


if __name__=='__main__':
    main()
