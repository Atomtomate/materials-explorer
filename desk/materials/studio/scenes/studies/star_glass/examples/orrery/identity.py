"""Identify the selected local builder and match it to the saved exposures.

Read only. The local SHA includes the interiors and the controls. The held
vitreous model and shared Studio dependencies are identified separately.
"""
from argparse import ArgumentParser
import ast
from hashlib import sha256
import json
from pathlib import Path

HERE=Path(__file__).resolve().parent
MODULES=('study','materials','vault','almanac','pointers','receiver','orbit',
         'spark','flute','speculum','rays','folds','shade','eclipse','margin')


def digest(data):
    return sha256(data).hexdigest()


def sources():
    return {f'{name}.py':digest((HERE/f'{name}.py').read_bytes()) for name in MODULES}


def selected():
    tree=ast.parse((HERE/'study.py').read_text(encoding='utf-8'))
    node,=(q for q in tree.body if isinstance(q,ast.Assign) and
           any(isinstance(name,ast.Name) and name.id=='DEFAULTS' for name in q.targets))
    return next(v.value for k,v in zip(node.value.keys,node.value.values)
                if k and k.value=='interior')


def mounted(check_load=False):
    """Match the exact Studio imports in a clean mounted build."""
    studio=HERE.parents[4]
    paths=json.loads((HERE/'mounted.json').read_text(encoding='utf-8'))
    assert all((studio/key).resolve().is_relative_to(studio) for key in paths)
    changed=[key for key,sha in paths.items() if digest((studio/key).read_bytes())!=sha]
    assert not changed,('Mounted inputs differ',changed)
    entry=str(HERE.relative_to(studio).as_posix())+'/'
    assert {key.removeprefix(entry):sha for key,sha in paths.items() if key.startswith(entry)}==sources()
    print('Mounted sources',len(paths),digest(json.dumps(paths,sort_keys=True).encode()))
    if check_load:
        import sys
        import bpy
        from . import study
        from scenes.trial import workshop
        bpy.ops.wm.read_factory_settings(use_empty=True)
        with workshop.section('02 · Star glass'):
            root=study.build(workshop.materials())
        bpy.context.view_layer.update()
        assert {k:root[k] for k in study.DEFAULTS}==study.DEFAULTS
        files=set()
        for name,module in list(sys.modules.items()):
            if name=='__main__' or not getattr(module,'__file__',None):
                continue
            p=Path(module.__file__).resolve()
            if p.suffix!='.py' or not p.is_relative_to(studio):
                continue
            key=p.relative_to(studio).as_posix()
            if not key.startswith('.'):
                files.add(key)
        assert files==set(paths),sorted(files.symmetric_difference(paths))
        children=list(root.children_recursive)
        print('Actual mounted imports and defaults confirmed.',len(children),'children,',
              sum('pieceId' in obj for obj in children),'named parts',study.DEFAULTS)


def report(verify=False,load=False):
    model=selected()
    pins=sources()
    print('Interior',model)
    print('study.py',pins['study.py'])
    print('Local sources',digest(json.dumps(pins,sort_keys=True).encode()))
    print('Held entry',digest((HERE.parent/'vitreous'/'study.py').read_bytes()))
    mounted(load)
    if verify:
        from .archive import read_saved
        selected_frames=[q for q in read_saved()['frames'].values() if q['label']==model]
        assert selected_frames,'No exposures for the current model in the archive'
        mesh,={q['mesh'] for q in selected_frames}
        for q in selected_frames:
            assert q['defaults']['star-glass']==dict(
                interior=model,cut='table',scale='ink',readingDeg=34.6)
            changed=[f for f,h in pins.items() if q['model'].get(f)!=h]
            assert not changed,(q['file'],changed)
        print('Room geometry',mesh)
        print('Matches',len(selected_frames),'selected exposures')


if __name__=='__main__':
    parser=ArgumentParser(description=__doc__)
    parser.add_argument('--verify',action='store_true',help='Require matching saved proofs for the selected builder')
    parser.add_argument('--mount',action='store_true',help='Recheck the imports in a fresh Blender assembly')
    args=parser.parse_args()
    report(args.verify,args.mount)
