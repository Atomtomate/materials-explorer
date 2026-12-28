"""Paired shelf controls. A process per series keeps one pinned render device."""
from argparse import ArgumentParser,Namespace
import json
from pathlib import Path
from .. import expose, focusing


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument('dest',type=Path)
    parser.add_argument('mood',choices=expose.vault.KEY)
    parser.add_argument('--width',type=int,default=896)
    parser.add_argument('--samples',type=int,default=48)
    parser.add_argument('--sub',type=int,default=4)
    parser.add_argument('--view',choices=expose.VIEWS,default='shelf')
    parser.add_argument('--save',action='store_true')
    parser.add_argument('--cases',nargs='+',choices=['base','broad','ripple','focus','repeat','repeat-ripple','short','chord','repeat-short','repeat-chord'],
                        default=['ripple','focus','base'])
    focusing.P.spectrum(parser)
    expose.fitting.arguments(parser)
    a = parser.parse_args()
    pinned,held = None,None
    for name in a.cases:
        mode = {'base':None,'repeat':'focus','repeat-ripple':'ripple',
                'repeat-chord':'chord','repeat-short':'short'}.get(name,name)
        retry = name.startswith('repeat')
        args = Namespace(view=a.view,width=a.width,samples=a.samples,seed=948 if retry else 1827,
                         bounces=5,lamps=['all'],groups=False,layers=False,without=[],control=[],
                         dest=a.dest,suffix=name,replace=False,save=a.save and name in ('focus','chord'),
                         fit=a.fit,fittings=a.fittings,craft=a.craft,check=False,ev=0.,focus=mode,sub=a.sub,spectrum=a.spectrum,
                         flux_seed=907 if retry else 609)
        print('Concentration',a.view,a.mood,name,flush=True)
        pinned = expose.run(args,a.mood,pinned)
        path = a.dest/(a.mood+'-'+name+'.json')
        info = json.loads(path.read_text(encoding='utf8'))
        assert info['device']==pinned
        shared = {k:v for k,v in info.items() if k not in ('files','wallIncludingQueue','seed','parts')}
        parts = info['parts']
        shared['parts'] = {k:v for k,v in parts.items() if k!='focusing'}
        if held:
            assert held==shared,([k for k in shared if shared[k]!=held[k]])
        held = shared


if __name__=='__main__':
    main()
