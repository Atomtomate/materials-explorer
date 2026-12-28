"""One registered comparison to the smalt/day shot. Use -m cycles_device."""
import argparse
import json
import math
from pathlib import Path
import sys
import time
from types import SimpleNamespace
import bpy
from mathutils import Vector
import assembly
from turn_run import fit
from smalt_run import shape,check_material


def test(s,a,token):
    t=a.t
    deps=bpy.context.evaluated_depsgraph_get()
    for obj,origin in token:
        assert (obj.location-origin-Vector((a.DX,a.DY,0))).length<2.e-6
    slab=s.objects[t.P+'Limestone'].evaluated_get(deps)
    sea=s.objects[t.P+'Open tide']
    bed=s.objects[t.P+'Sounding 11.6 m']
    x0,y0=t.STAFF[0]+a.DX,t.STAFF[1]+a.DY
    margin=10.
    for i in range(128):
        b=math.tau*i/128
        p=Vector((x0+.17*math.sin(b),y0+.17*math.cos(b),.4))
        ok,hit,_,_=slab.ray_cast(slab.matrix_world.inverted()@p,(0,0,-1))
        assert ok and abs(hit.z+.35)<1.e-5
    for j,(q,d) in enumerate(t.STAIRS):
        l,r=t.ENDS[j]
        for i in range(101):
            x=l+(r-l)*(i+.5)/101
            X,Y,_=a.point(j,x,.003)
            ok,p,_,_=bed.ray_cast((X,Y,.5),(0,0,-1))
            assert ok and p.z<-d
            margin=min(margin,-p.z-t.DEPTH_BELOW[j])
    closest=10.
    for obj,origin in token:
        if obj.name=='T0 · Tide staff':
            continue
        for v in obj.data.vertices:
            x,y,z=obj.matrix_world@v.co
            if z<-.115:
                continue
            ok,p,_,_=sea.ray_cast((x,y,.25),(0,0,-1))
            assert ok and p.z>z
            closest=min(closest,p.z-z)
    return dict(dx=a.DX,dy=a.DY,staff=[x0,y0,-.35],bedBeyondReturn_m=margin,
                minClearanceTestedTips_m=closest,objects=[o.name for o,_ in token])


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dest",type=Path,default=assembly.DEST.parent/"approach")
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    sys.path.insert(0,str(assembly.DEFAULT))
    from scenes.tide_gate import expose,water
    water.__path__.append(str(assembly.HERE))
    from scenes.tide_gate.water import turned,smalt,approach
    host=assembly.DEST.parent/'smalt'/'day-smalt.json'
    ref=json.loads(host.read_text(encoding="utf-8"))
    grid=json.loads((assembly.HERE/'assembly'/'aligned'/'approach.json').read_text(encoding="utf-8"))
    assert [approach.DX,approach.DY]==[grid['candidate'][k] for k in ('dx','dy')]
    for file,h in ref['code'].items():
        assert assembly.hashfile(assembly.HERE/file)==h
    spec=SimpleNamespace(view='inlet',width=1024,seed=1827,samples=24,bounces=5,ev=0.,
                         groups=False,control=[],without=[],lamps=['all'])
    s,rec=expose.assemble(spec,'day')
    for key in ('source','device','seed','samples','exposure','lights','camera','natural','size'):
        # JSON normalises tuples returned by the frozen fixture.
        assert json.loads(json.dumps(rec[key]))==ref[key],key
    assert not any(rec['lights'].values())
    variant=turned.apply(s)
    audit=fit(s,turned)
    assert audit==ref['alignment']
    bpy.context.view_layer.update()
    change=check_material(s,smalt,True)
    assert json.loads(json.dumps(change))==ref['change']
    state=expose.signatures(s)
    token=approach.apply(s)
    bpy.context.view_layer.update()
    placement=test(s,approach,token)
    approach.restore(token)
    bpy.context.view_layer.update()
    assert expose.signatures(s)==state
    token=approach.apply(s)
    bpy.context.view_layer.update()
    assert placement==test(s,approach,token)
    assert change['shape']==shape(s.objects[turned.P+'Limestone'].data)
    assert change['tide']==shape(s.objects[turned.P+'Open tide'].data)
    print("Placement",placement,flush=True)
    if args.check:
        return
    tag="day-approach"
    left,top,right,bottom=ref['clip']
    r=s.render
    w,h=r.resolution_x,r.resolution_y
    r.use_border=r.use_crop_to_border=True
    r.border_min_x,r.border_max_x=left/w,right/w
    r.border_min_y,r.border_max_y=(h-bottom)/h,(h-top)/h
    r.threads=4
    assembly.passes(s)
    expose.compositor(s,args.dest,tag,(),False)
    extras=assembly.outputs(s,args.dest,tag)
    png,raw=(args.dest/(tag+e) for e in ('.png','.exr'))
    r.filepath=str(png)
    start=time.monotonic()
    if 'FINISHED' not in bpy.ops.render.render(write_still=True):
        raise RuntimeError("Render cancelled")
    code={n:assembly.hashfile(assembly.HERE/n) for n in ('approach.py','approach_run.py',
          'approach.cjs','approach_search.cjs','approach_probe.py')}
    rec.update(tag=tag,variant=variant,clip=ref['clip'],change=change,code=ref['code'],placement=placement,
               placementSource=code,control=ref['files'],frozen=ref['frozen'],alignment=audit,
               wallIncludingQueue=round(time.monotonic()-start,3),
               files={p.name:assembly.hashfile(p) for p in (png,raw,*extras)})
    (args.dest/(tag+'.json')).write_text(json.dumps(rec,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    print("Printed",tag,rec["wallIncludingQueue"],flush=True)


if __name__=="__main__":
    main()
