"""Private host adapter. Use a fresh scratch directory for the passive test."""
from argparse import ArgumentParser
import importlib.util
from pathlib import Path
import sys
import json

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE))
import host

spec=importlib.util.spec_from_file_location('scenes.tide_gate.fluids.depth',HERE/'depth.py')
depth=importlib.util.module_from_spec(spec)
spec.loader.exec_module(depth)


def main():
    parser=ArgumentParser()
    parser.add_argument("dest",type=Path)
    parser.add_argument('shots',nargs='+',choices=host.SHOTS)
    parser.add_argument('--check',action='store_true')
    args=parser.parse_args()
    args.samples=24
    args.dest=args.dest.resolve()
    args.dest.mkdir(exist_ok=True,parents=True)
    # Reuse the locked host code in this process only. Apply the passive
    # optics before the unchanged exterior power/geometry audit.
    first=host.cartridge.retrofit
    def insert(scene):
        result=first(scene)
        result["sleeve"]=depth.fit(scene)
        return result
    host.cartridge.retrofit=insert
    host.SOURCE.update({p.name:host.digest(p) for p in (Path(__file__),HERE/'depth.py')})
    device=None
    for shot in args.shots:
        tag=shot+'-sleeve'
        for ext in ('.png','.exr','.json'):
            if (args.dest/(tag+ext)).exists():
                raise FileExistsError(tag+ext)
        device=host.make(args,shot,'arc',device)
        if args.check:
            continue
        for ext in ('.png','.exr','.json'):
            (args.dest/(shot+'-arc'+ext)).rename(args.dest/(tag+ext))
        path=args.dest/(tag+'.json')
        info=json.loads(path.read_text(encoding="utf8"))
        info['tag']=tag
        path.write_text(json.dumps(info,indent=2)+'\n',encoding="utf8")


if __name__=="__main__":
    main()
