"""T6 border tests. Invoke in a new interpreter via -B -u -m cycles_device."""
import argparse
import hashlib
from importlib.util import module_from_spec,spec_from_file_location
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import host

# Import only the chosen local hardware alongside the read-only hatch-3 scene.
package='scenes.tide_gate.fluids'
def load(name):
    key=package+'.'+name
    spec=spec_from_file_location(key,HERE/(name+'.py'))
    obj=module_from_spec(spec)
    sys.modules[key]=obj
    setattr(sys.modules[package],name,obj)
    spec.loader.exec_module(obj)
    host.SOURCE[name+'.py']=host.digest(spec.origin)
    return obj


def seal(scene):
    """Hash the wet interfaces and the fixed light panels at full precision."""
    from array import array
    out={}
    for label,*_ in host.m.COLUMNS:
        for ext,attrib in (('','relativeIOR'),(' arc','pilotWeight')):
            obj=host.bpy.data.objects[host.m.PREFIX+label+ext]
            mesh=obj.data
            h=hashlib.sha256()
            for items,attr,dim,dtype in ((mesh.vertices,'co',3,'f'),(mesh.loops,'vertex_index',1,'i'),
                    (mesh.polygons,'loop_total',1,'i'),(mesh.attributes[attrib].data,'value',1,'f')):
                values=array(dtype,[0])*(dim*len(items))
                items.foreach_get(attr,values)
                h.update(values.tobytes())
            out[label+ext]=h.hexdigest()
    return out


def magnify(scene,view,old):
    """Same eye and field. A guarded 8x border centred on the main gas pocket."""
    sample=old(scene,view)
    x,y={'front':(372,372),'left':(361,368)}[view]
    l,b=sample['origin']
    cx,cy=8*(l+x),8*(b+sample['size'][1]-y)
    r=scene.render
    W,H=r.resolution_x*8,r.resolution_y*8
    w,h=304,224
    l,b=cx-w//2,cy-h//2
    r.resolution_x,r.resolution_y=W,H
    r.border_min_x,r.border_max_x=(l+.01)/W,(l+w+.01)/W
    r.border_min_y,r.border_max_y=(b+.01)/H,(b+h+.01)/H
    sample.update(gate=[W,H],origin=[l,b],size=[w,h],roi={'aim':[x,y],'relativeScale':8})
    return sample


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("dest",type=Path)
    parser.add_argument('variant',help='local fitting module or arc')
    parser.add_argument('shots',nargs='+',choices=host.SHOTS)
    parser.add_argument('--check',action='store_true')
    parser.add_argument('--close',action='store_true')
    args=parser.parse_args()
    args.samples=64 if args.close else 24
    args.dest=args.dest.resolve()
    args.dest.mkdir(exist_ok=True,parents=True)
    tag=args.variant
    assert tag.isidentifier()
    host.SOURCE['vessel_host.py']=host.digest(__file__)
    setattr(sys.modules[package],'candidate',host.cartridge)
    sys.modules[package+'.candidate']=host.cartridge
    load('depth')
    sheet=load('collar')
    optic=None if tag=='arc' else (sheet if tag=='collar' else load(tag))
    first=host.cartridge.retrofit
    def insert(scene):
        result=first(scene)
        fixed=seal(scene)
        if optic:
            result["fitting"]=optic.fit(scene)
        assert fixed==seal(scene)
        result["fixedMeshes"]=fixed
        return result
    host.cartridge.retrofit=insert
    if args.close:
        old=host.look
        host.look=lambda scene,view:magnify(scene,view,old)
    device=None
    for shot in args.shots:
        dest=shot+'-'+tag+('-close' if args.close else '')
        raw=shot+'-arc'
        for ext in ('.png','.exr','.json'):
            for stem in {raw,dest}:
                if (args.dest/(stem+ext)).exists():
                    raise FileExistsError(stem+ext)
        device=host.make(args,shot,'arc',device)
        if args.check:
            continue
        path=args.dest/(raw+'.json')
        info=json.loads(path.read_text(encoding="utf8"))
        info['tag']=dest
        path.write_text(json.dumps(info,indent=2)+'\n',encoding="utf8")
        if raw!=dest:
            for ext in ('.png','.exr','.json'):
                (args.dest/(raw+ext)).rename(args.dest/(dest+ext))
        print('Saved',dest,flush=True)


if __name__=="__main__":
    main()
