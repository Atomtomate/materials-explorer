"""Make anonymous one-to-one copies in the private study cache for blind reading."""
import argparse
from pathlib import Path
import random
from shutil import copyfile
from optical import ROOT,read,dump,digest

KEY = 14990


def prepare(src,mood,cases,round_id):
    deck=src/round_id
    deck.mkdir(exist_ok=True)
    records=[]
    rng=random.Random(KEY)
    for n in (1,2):
        names=list(cases)
        rng.shuffle(names)
        for k,case in enumerate(names):
            name=str(n)+'-'+chr(65+k)+'.png'
            key=mood+'-'+case
            record=read(src/(key+'.json'))
            photo=src/(key+'.png')
            signature=digest(photo)
            assert record['files'][key+'.png']==signature
            if not (deck/name).exists():
                copyfile(photo,deck/name)
            assert digest(deck/name)==signature
            records.append(dict(name=name,render=key,sha=signature))
    dump(src/(round_id+'.json'),records)
    print('Made',len(records),'verified, anonymous copies')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=ROOT,type=Path)
    p.add_argument('--cases',nargs='+',default=['quiet','bound','directional','pocket'])
    p.add_argument('--mood',default='day')
    p.add_argument('--deck',default='cards')
    args=p.parse_args()
    prepare(args.root,args.mood,args.cases,args.deck)
