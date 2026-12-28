"""Cross-check a second short-wave clock against the original broad registration."""
from optical import *
from readout import anchors,groups,reg,bins,load,save_plate
import argparse

CLIP = [600,420,1024,576]


def evaluate(src,save=None):
    dest=src/'second'
    base=read(src/'day-quiet.json')
    restored=read(dest/'restore.json')
    assert restored['restored']==base['originalGraph']
    cases=restored['cases']
    clock=restored['shortClock']
    w=Profile(src)
    k=np.hypot(*np.array(w.short).T[1:3])
    corr=np.cos(np.array(clock['times'])[:,None]*np.sqrt(9.81*k))@(w.energy/w.energy.sum())
    assert np.allclose(clock['correlation'],corr)
    assert np.argmin(np.abs(corr))==clock['step']
    r=reg(src,'bound')
    shared=bins(r)
    mask=(r['y']-CLIP[1],r['x']-CLIP[0])
    _,A=load(dest,'day-quiet',CLIP)
    result=dict(clip=CLIP,phase=clock,shots={})
    for case in cases:
        tag='day-'+case
        S,F=load(dest,tag,CLIP)
        U=read(src/(tag+'.json'))
        assert S['shortClock']==clock
        assert S['graph']['sha']!=U['graph']['sha'] and S['change']==U['change']
        assert S['held']==U['held'] and restored['held']==S['held']
        for key in ('source','settings','camera','parts','natural','lights','seed','samples','device'):
            assert S[key]==U[key]
        old,new=np.array(S['phases']).T
        assert np.allclose(old,np.array(w.short)[:,3],atol=2.e-6)
        assert np.allclose(new-old,clock['seconds']*np.sqrt(9.81*k),atol=1.e-5)
        assert np.count_nonzero(F['Buoys'])==0 and not any(S['lights'].values())
        delta=np.abs(A['Position']-F['Position'])
        moved=reg(dest,case)
        assert np.array_equal(moved['x'],r['x']) and np.array_equal(moved['y'],r['y'])
        assert sorted(bins(moved))==sorted(shared)
        q=dict(time=S['timeWithQueue_s'],graph=S['graph'],files=S['files'],inputs=S['inputs'],
            maxPositionShift=delta.max(),maxInWater=delta[mask].max())
        if save is not None:
            save_plate(save,'later-'+case,F['display'])
        for key in ('display','raw','print'):
            display=key=='display'
            Y=luminance(F[key])
            snap=q[key]=dict(fixed=anchors(Y,display,CLIP),broad=groups(Y,r,shared,display,CLIP),
                             aligned=groups(Y,moved,shared,display,CLIP))
            print(case,key,snap['fixed']['six']['above05'],snap['fixed']['slide']['above05'],
                  'seven',snap['broad']['gaps']['relative'],'12 codes',snap['broad']['gaps'].get('counts'),
                  'realigned',snap['aligned']['gaps'].get('counts'),
                  'median gap',round(snap['broad']['gaps']['medianGap'],4))
        result['shots'][case]=q
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=ROOT,type=Path)
    p.add_argument('--save',action='store_true')
    a=p.parse_args()
    dump(a.root/'second.json',evaluate(a.root,HERE if a.save else None))
