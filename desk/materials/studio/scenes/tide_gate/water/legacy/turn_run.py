"""Private re-alignment fixture for the frozen harbour. No invisible helper light."""
import argparse
import json
from pathlib import Path
import sys
import time
from types import SimpleNamespace
import bpy
import assembly as frozen


def fit(scene, turned):
    """Align the original garden and the rod once in this disposable scene only."""
    from scenes.tide_gate import port
    for name in ("Tally marks under the tide","Eelgrass and river stones"):
        mesh=scene.objects['T0 · '+name].data
        stride,rem=divmod(len(mesh.vertices),4)
        assert not rem
        for v in mesh.vertices:
            v.co=turned.remap(v.index//stride,v.co)
        mesh.flip_normals()
        mesh.update()
    post=scene.objects['T0 · Tide staff']
    post.location.x+=turned.STAFF[0]-port.ROD[0]
    post.location.y+=turned.STAFF[1]-port.ROD[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("views",nargs="+",choices=list(frozen.VIEWS))
    parser.add_argument("--dest",type=Path,default=frozen.DEST)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    sys.path.insert(0,str(frozen.DEFAULT))
    from scenes.tide_gate import expose,water
    water.__path__.append(str(frozen.HERE))
    from scenes.tide_gate.water import turned
    assert Path(expose.__file__).resolve().is_relative_to(frozen.DEFAULT)
    assert Path(turned.__file__).resolve().parent==frozen.HERE
    pin=None
    for kind in args.views:
        tag=kind+'-turned'
        original=json.loads((frozen.HERE/'assembly'/'meter.json').read_text(encoding="utf-8"))
        ref=original[kind+'-both']
        spec=SimpleNamespace(view=ref['view'],width=576 if kind=='shelf' else 1024,
            samples=ref['samples'],seed=ref['seed'],bounces=5,ev=0.,lamps=['all'],groups=False,
            without=[],control=[])
        s,rec=expose.assemble(spec,ref['mood'],pin)
        pin=rec['device']
        assert pin==ref['device'] and rec['lights']==ref['lights']
        assert rec['source']==original['day-base']['source']
        assert frozen.hashfile(Path(turned.shoal.__file__))==ref['variantSource']
        before=expose.signatures(s)
        variant=turned.apply(s)
        fit(s,turned)
        assert expose.signatures(s)==before
        bpy.context.view_layer.update()
        for o in s.objects:
            if o.name.startswith('Water · '):
                assert not o.data.validate()
            if o.type=='LIGHT' and ref['mood']=='day':
                assert o.name==rec['natural']['source'] or o.data.energy==0
        left,top,right,bottom=ref['clip']
        r=s.render
        w,h=r.resolution_x,r.resolution_y
        r.use_border=r.use_crop_to_border=True
        r.border_min_x,r.border_max_x=left/w,right/w
        r.border_min_y,r.border_max_y=(h-bottom)/h,(h-top)/h
        r.threads=4
        expose.compositor(s,args.dest,tag,(),False)
        rec.update(tag=tag,variant=variant,clip=ref['clip'],frozen=ref['assembly'],
                   runner=frozen.hashfile(Path(__file__)),
                   variantSource=frozen.hashfile(Path(turned.__file__)))
        print('Geometry',tag,variant,flush=True)
        if args.check:
            continue
        png,raw=(args.dest/(tag+e) for e in ('.png','.exr'))
        r.filepath=str(png)
        start=time.monotonic()
        if 'FINISHED' not in bpy.ops.render.render(write_still=True):
            raise RuntimeError("Render cancelled")
        rec.update(wallIncludingQueue=round(time.monotonic()-start,3),
                   files={p.name:frozen.hashfile(p) for p in (png,raw)})
        (args.dest/(tag+'.json')).write_text(json.dumps(rec,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        print("Printed",tag,rec["wallIncludingQueue"],flush=True)


if __name__=="__main__":
    main()
