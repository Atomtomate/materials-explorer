"""Private paired dock and shelf crops for the optional passive return."""
import argparse
from array import array
import hashlib
import json
from pathlib import Path
import sys
import time
from types import SimpleNamespace
import bpy
import assembly
from turn_run import fit

OUT=assembly.DEST.parent/"smalt"
CASES={
    'day-smalt':('day',True,1827),
    'shelf-smalt':('shelf',True,1827),
    'repeat-stone':('day',False,2899),
    'repeat-smalt':('day',True,2899)
}


def shape(mesh):
    h=hashlib.sha256()
    for data,prop,n,code in ((mesh.vertices,'co',3,'f'),(mesh.vertices,'normal',3,'f'),
                             (mesh.loops,'vertex_index',1,'i'),(mesh.polygons,'material_index',1,'i')):
        a=array(code,[0])*(n*len(data))
        data.foreach_get(prop,a)
        h.update(a.tobytes())
    return h.hexdigest()


def check_material(s,smalt,active):
    """Prove we can get back to the same material, face normals and geometry."""
    name=smalt.t.P
    limestone=s.objects[name+'Limestone'].data
    bed=s.objects[name+'Sounding 11.6 m'].data
    old=limestone.materials[4]
    before=[m.name for m in bed.materials]
    attrs=[a.name for a in limestone.attributes]
    before_shape=shape(limestone)
    sky=s.objects[name+'Open tide'].data
    wave=shape(sky)
    count=len(bpy.data.materials)
    token=smalt.apply(s)
    assert shape(limestone)==before_shape and shape(sky)==wave
    assert limestone.materials[4]!=old and [m.name for m in bed.materials]==before
    assert len(bpy.data.materials)==count+1
    n=next(n for n in token[2].node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    assert n.inputs['Normal'].links[0].from_node.type=='BUMP'
    assert not n.inputs['Emission Strength'].is_linked and n.inputs['Emission Strength'].default_value==0
    assert len([r for r in limestone.attributes[smalt.ATTR+' half'].data if r.value>0])==72
    smalt.restore(s,token)
    assert [a.name for a in limestone.attributes]==attrs
    assert limestone.materials[4]==old and len(bpy.data.materials)==count
    assert shape(limestone)==before_shape
    if active:
        smalt.apply(s)
    return dict(fronts=18,shape=before_shape,tide=wave,bed=before,active=active,
                materialsAdded=int(active),indigo=smalt.INDIGO,ochre=smalt.OCHRE,
                fraction=smalt.BAND,rule_m=smalt.RULE,star_m=smalt.STAR,stop_m=smalt.JOINT)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cases",nargs="+",choices=list(CASES))
    parser.add_argument("--dest",type=Path,default=OUT)
    parser.add_argument("--check",action="store_true")
    args=parser.parse_args()
    args.dest.mkdir(exist_ok=True,parents=True)
    sys.path.insert(0,str(assembly.DEFAULT))
    from scenes.tide_gate import expose,water
    water.__path__.append(str(assembly.HERE))
    from scenes.tide_gate.water import turned,smalt
    assert Path(expose.__file__).resolve().is_relative_to(assembly.DEFAULT)
    assert Path(smalt.__file__).resolve().parent==assembly.HERE
    pin=None
    ledger=assembly.HERE/'assembly'
    source=json.loads((ledger/'meter.json').read_text(encoding="utf-8"))['day-base']['source']
    refset=json.loads((ledger/'aligned'/'turned.json').read_text(encoding="utf-8"))
    proof=json.loads((ledger/'aligned'/'sightlines.json').read_text(encoding="utf-8"))
    for tag in args.cases:
        view,active,seed=CASES[tag]
        ref=refset[view]
        spec=SimpleNamespace(view=assembly.VIEWS[view],width=576 if view=='shelf' else 1024,
            samples=24,seed=seed,bounces=5,ev=0.,lamps=['all'],groups=False,control=[],without=[])
        s,rec=expose.assemble(spec,'day',pin)
        pin=rec['device']
        assert pin==ref['device'] and rec['lights']==ref['lamps'] and rec['source']==source
        assert assembly.hashfile(Path(turned.__file__))==ref['variantSource']
        assert assembly.hashfile(assembly.HERE/'turn_run.py')==ref['runner']
        assert assembly.hashfile(assembly.HERE/'alignment.py')==ref['alignmentSource']
        before=expose.signatures(s)
        variant=turned.apply(s)
        audit=fit(s,turned)
        assert audit==proof['alignment']
        bpy.context.view_layer.update()
        change=check_material(s,smalt,active)
        bpy.context.view_layer.update()
        assert expose.signatures(s)==before
        assert not any(rec['lights'].values())
        for o in s.objects:
            if o.type=='LIGHT':
                assert o.name==rec['natural']['source'] or o.data.energy==0
        rect=[744,428,952,576] if seed!=1827 else ref['clip']
        left,top,right,bottom=rect
        r=s.render
        w,h=r.resolution_x,r.resolution_y
        r.use_border=r.use_crop_to_border=True
        r.border_min_x,r.border_max_x=left/w,right/w
        r.border_min_y,r.border_max_y=(h-bottom)/h,(h-top)/h
        r.threads=4
        split=view=='day'
        if split:
            assembly.passes(s)
        expose.compositor(s,args.dest,tag,(),False)
        extra=assembly.outputs(s,args.dest,tag) if split else []
        code={f:assembly.hashfile(assembly.HERE/f) for f in ('smalt.py','smalt_run.py','assembly.py',
            'alignment.py','turn_run.py','turned.py','shoal.py')}
        rec.update(tag=tag,variant=variant,clip=rect,change=change,code=code,
                   control=ref['files'],frozen=str(assembly.DEFAULT),alignment=audit)
        print("Checked",tag,change,flush=True)
        if args.check:
            continue
        png,raw=(args.dest/(tag+e) for e in ('.png','.exr'))
        r.filepath=str(png)
        start=time.monotonic()
        if 'FINISHED' not in bpy.ops.render.render(write_still=True):
            raise RuntimeError("Render cancelled")
        rec.update(wallIncludingQueue=round(time.monotonic()-start,3),
                   files={p.name:assembly.hashfile(p) for p in (png,raw,*extra)})
        (args.dest/(tag+'.json')).write_text(json.dumps(rec,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        print("Printed",tag,rec["wallIncludingQueue"],flush=True)


if __name__=="__main__":
    main()
