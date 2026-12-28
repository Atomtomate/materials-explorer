"""Read the locally saved model settings. An exposure requires --render.

Run from Studio, using the prepared Blender interpreter. With no arguments
this checks each example in the gallery and makes no scene or file.
"""
import argparse
import json
from pathlib import Path
import bpy
from . import archive,render,study


def unique(pairs):
    values=dict(pairs)
    if len(values)!=len(pairs):
        raise ValueError('A setting may only appear once.')
    return values


def load(text):
    settings=json.loads(text,object_pairs_hook=unique)
    if type(settings) is not dict:
        raise ValueError('Save a flat settings object.')
    # The original download contains the three held defaults, with no
    # interior choice. All other downloads explicitly name their interior.
    if settings==study.held.DEFAULTS:
        return 'held',study.base.resolve(settings)
    resolved=study.resolve(settings)
    return resolved['interior'],resolved


def examples():
    gallery=archive.read_saved()
    seen=set()
    for q in gallery['frames'].values():
        saved=q['defaults']['star-glass']
        trial,values=load(json.dumps(saved))
        assert values==saved and trial==q['label']
        seen.add(trial)
    assert load('{}')==(study.DEFAULTS['interior'],study.DEFAULTS)
    for bad in ['null','true','0','[]','{"interior":"held"}','{"readingDeg":NaN}',
                '{"scale":"ink","scale":"brass"}','{"panel":"new"}']:
        try:
            load(bad)
        except ValueError:
            continue
        raise AssertionError(f'Accepted {bad}')
    print('Checked settings for',', '.join(sorted(seen)))


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('file',type=Path,nargs='?')
    parser.add_argument('--frame',choices=render.registered.FRAMES,default='0615-off')
    parser.add_argument('--render',choices=render.GATES,nargs='+')
    args=parser.parse_args()
    if args.file is None:
        if args.render:
            parser.error('Choose the settings file to render.')
        examples()
    else:
        trial,values=load(args.file.read_text(encoding='utf-8-sig'))
        tag='replay-'+trial+'-'+render.digest(values)[:10]
        print(trial,json.dumps(values,sort_keys=True),tag)
        if args.render:
            if len(set(args.render))!=len(args.render):
                parser.error('Choose each view once.')
            render.render(trial,args.frame,args.render,tag=tag,settings=values)
