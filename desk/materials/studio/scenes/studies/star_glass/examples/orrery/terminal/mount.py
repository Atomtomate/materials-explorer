"""Confirm the isolated option's exact inputs, settings and mounted parts.

Run in a fresh prepared interpreter. Supply a saved terminal JSON to mount
that specific option. Without an argument the isolated default is tested.
No room, photographs or Blender files are written.
"""
from argparse import ArgumentParser
from hashlib import sha256
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
STUDIO=HERE.parents[5]
PARENT='33b566cb57ef81a0377c8de013d556d5def66ef4e7560f8f2f3694eeb7bb2666'
OPTION='b5e22170051b1c756cc044caf822708c4a1f181a98ccbfc7afe54335476849c8'


def digest(d):
    return sha256(json.dumps(d,sort_keys=True).encode()).hexdigest()


def read_settings(path):
    def single(pairs):
        values=dict(pairs)
        if len(pairs)!=len(values):
            raise ValueError('A setting may only appear once')
        return values
    values=json.loads(path.read_text(encoding='utf-8-sig'),object_pairs_hook=single)
    if type(values) is not dict:
        raise ValueError('A flat dictionary of settings is required')
    return values


def confirm(saved=None):
    import bpy
    from scenes.trial import workshop
    from . import study
    paths=json.loads((HERE.parent/'mounted.json').read_text(encoding='utf-8'))
    assert digest(paths)==PARENT and len(paths)==36
    entry=(HERE/'study.py').relative_to(STUDIO).as_posix()
    paths[entry]=OPTION
    for name,value in paths.items():
        p=(STUDIO/name).resolve()
        assert p.is_relative_to(STUDIO) and sha256(p.read_bytes()).hexdigest()==value,name
    print('Mounted sources',len(paths),digest(paths))
    settings=read_settings(saved) if saved else None
    choice=study.resolve(settings)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    with workshop.section('02 · Star glass'):
        root=study.build(workshop.materials(),settings)
    bpy.context.view_layer.update()
    assert {k:root[k] for k in choice}==choice
    parts=[o['pieceId'] for o in root.children_recursive if 'pieceId' in o]
    assert len(set(parts))==len(parts)==603+int(choice['scale']=='ink') and study.MOVED<=set(parts)
    found=set()
    for name,module in list(sys.modules.items()):
        if name=='__main__' or not getattr(module,'__file__',None):
            continue
        p=Path(module.__file__).resolve()
        if p.suffix=='.py' and p.is_relative_to(STUDIO):
            key=p.relative_to(STUDIO).as_posix()
            if not key.startswith('.'):
                found.add(key)
    assert found==set(paths),sorted(found.symmetric_difference(paths))
    print('Exact Studio imports,',len(parts),'named pieces and settings confirmed',choice)


if __name__=='__main__':
    args=ArgumentParser(description=__doc__)
    args.add_argument('settings',nargs='?',type=Path)
    confirm(args.parse_args().settings)
