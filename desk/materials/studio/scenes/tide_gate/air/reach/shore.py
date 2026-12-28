"""One small daylight border on the frozen inlet, using the original camera.

Example: python -B -u -m cycles_device scenes/tide_gate/air/reach/shore.py DIR
"""
from argparse import ArgumentParser
import json
from pathlib import Path
from types import SimpleNamespace
from harbour import CROPS,HERE,LOCK,freeze,print_crop

BANK=(1260,396,1512,594)


def shoot(args):
    # This process owns the runner's additional border, never a host file.
    CROPS['bank']=(1536,BANK)
    host,baseline=freeze(args.root)
    pin=None
    for seed in args.seeds:
        for label in args.cases:
            dest=(args.cache/label).resolve()
            dest.mkdir(exist_ok=True,parents=True)
            source=None if label=='open' else (HERE.parent/'wall.py' if label=='D' else args.drift)
            opts=SimpleNamespace(dest=dest,samples=24,wind=source)
            medium='wind' if source else 'open'
            case=f'day-{medium}-bank-off-{seed}'
            pin=print_crop(opts,host,baseline,case,pin)
            ticket=dest/(case+'-24.json')
            record=json.loads(ticket.read_text(encoding='utf-8'))
            assert not any(record['lights'].values())
            record['shore']={'name':label,'script':host.digest(Path(__file__)),
                             'wall':host.digest(HERE.parent/'wall.py'),
                             'wind':host.digest(HERE.parent/'wind.py')}
            ticket.write_text(json.dumps(record,indent=2)+'\n',encoding='utf-8')
            print('SHORE',label,case,record['variantHash'],flush=True)


if __name__=='__main__':
    p=ArgumentParser(description=__doc__)
    p.add_argument('cache',type=Path)
    p.add_argument('--root',type=Path,default=LOCK)
    p.add_argument('--drift',type=Path,default=HERE.parent/'drift.py')
    p.add_argument('--seeds',type=int,nargs='+',default=[1827])
    p.add_argument('--cases',nargs='+',choices=['D','E','F','G','open'],default=['D','E','open'])
    shoot(p.parse_args())
