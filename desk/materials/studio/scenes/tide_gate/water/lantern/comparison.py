"""How much of a change could be achieved by uniformly reducing the first beam?"""
from pathlib import Path
import numpy as np
from survey import HERE,SCRATCH,luminance,read,dump
from meter import load,views,same,BORDER,separation,masked
import argparse


def verify(src):
    broad=src
    narrow=src/'visor'
    a0,A=load(broad,'night-dark')
    a1,B=load(broad,'night-lit')
    b0,C=load(narrow,'night-dark')
    b1,D=load(narrow,'night-lit')
    same(a0,a1)
    same(b0,b1)
    for k in ('camera','seed','device','samples','parts','held','source'):
        assert a0[k]==b0[k]
    mask=views(a0,A)
    flight=mask['flight']
    drift=np.abs(A['Position'][flight]-C['Position'][flight])
    assert drift.max()<1.e-5
    use=['flight','tread1','tread2','tread3','tread4','front1','front2','front3','front4']
    def analyse(black,delta):
        dy=luminance(delta)
        Y=luminance(black)+dy
        step=masked(Y,BORDER).mean((2,3))
        sep=separation(Y,BORDER)
        added=[dy[mask[name]].mean() for name in use]
        t=np.mean(added[3:5])
        f=np.mean(added[5:8])
        return dict(added=added,lowerOverFront=t/f if f>0 else None,treads=step[:,0],
               faces=step[:,2],weakest=sep['median'],relative=sep['above05'],borderPairs=sep['pairs'])
    first=B['Buoys']-A['Buoys']
    second=D['Buoys']-C['Buoys']
    ratio=np.array(b1['lamp']['colour'])/a1['lamp']['colour']
    flux=read(src/'louvres.json')['flux'][-1]
    incoming=np.array(flux['finalRGBRelative'])
    # Hold the observed mean Buoys increment over the same projected area.
    # This first-order counterfactual assumes linear, channel-wise addition.
    # It cannot reproduce a new light tree, denoising or indirect clamping.
    target=luminance(second)[flight].mean()
    uniform=target/luminance(first)[flight].mean()
    blue=target/luminance(first*ratio)[flight].mean()
    assert uniform>0 and blue>0
    cases={
        'broadDark':analyse(A['raw'],np.zeros_like(first)),
        'broadActual':analyse(A['raw'],B['raw']-A['raw']),
        'grilleDark':analyse(C['raw'],np.zeros_like(first)),
        'grilleActual':analyse(C['raw'],D['raw']-C['raw']),
        'broadGroupOnly':analyse(A['raw'],first),
        'grilleGroupOnly':analyse(C['raw'],second),
        'tintOnlyEstimate':analyse(A['raw'],first*ratio),
        'equalExitEnergyEstimate':analyse(A['raw'],first*incoming),
        'sameLiftNeutralEstimate':analyse(A['raw'],first*uniform),
        'sameLiftBlueEstimate':analyse(A['raw'],first*ratio*blue)}
    sensitivity=[]
    for k in (.5,.75,1.,1.25,1.5,2.):
        trial=analyse(C['raw'],second*k)
        sensitivity.append(dict(scale=k,relative=trial['relative'],weakest=trial['weakest'],
                offGlintP95=np.percentile(luminance(C['raw']+k*second)[mask['offGlint']],95)))
    mount=luminance(C['display'][flight]-A['display'][flight])
    lift={}
    for k in ('display','raw','print','Buoys'):
        values=masked(luminance(D[k]-C[k]),BORDER)[:,0].reshape(4,10,18,3).mean((-1,-2))
        lift[k]=dict(treadGains=values,increasing=(values>0).sum(1),
                     median=np.median(values,axis=1),low=values.min(1),high=values.max(1))
    return dict(order=use,commonPixels=int(flight.sum()),positionDrift=drift.max(),
         darkDifference=dict(mean=mount.mean(),meanAbsolute=np.abs(mount).mean()),
         grilleSensitivity=sensitivity,grilleLift=lift,
         relativeColor=ratio,estimatedExitRGB=incoming,matchedScale=uniform,
         matchedBlueScale=blue,matchedMean=target,cases=cases)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=SCRATCH,type=Path)
    src=parser.parse_args().root
    outcome=verify(src)
    dump(src/'comparison.json',outcome)
    for k,v in outcome['cases'].items():
        print(k,'sections',v['relative'],'weak',round(v['weakest'],3),
              'lower / faces',round(v['lowerOverFront'] or 0,3),'Δ',np.round(v['added'],4))
