"""Plot evidence directly from computed optical paths. No scene image manipulation."""
import os
import argparse
from pathlib import Path
from paths import HERE,SCRATCH,EYE,F,Surface,strips,read,escape
from screen import split,top_slope,hull
os.environ['MPLCONFIGDIR']=str(SCRATCH/'mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Ellipse
from matplotlib.colors import LinearSegmentedColormap,PowerNorm
from matplotlib.ticker import PercentFormatter
import numpy as np


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=SCRATCH,type=Path)
    parser.add_argument('--out',default=HERE,type=Path)
    args=parser.parse_args()
    data=strips(Surface(args.root),8)
    p,r,w=split(data)
    flight=read(args.root/'screen.json')['best'][-1]
    c=flight['hull']['centre']
    size=flight['hull']['radii']
    hi=c[1]
    k=(hi-p[:,1])/r[:,1]
    x=p[:,0]+k*r[:,0]
    z=p[:,2]+k*r[:,2]
    mass,X,Z=np.histogram2d(x,z,bins=(np.arange(20.,100.5,.5),np.arange(-24.,100.5,.5)),
                             weights=w/w.sum()*100.)
    # Smooth over about 1 m for display only. All printed rates use the original rays.
    for _ in range(3):
        for axis in (0,1):
            pads=[(0,0),(0,0)]
            pads[axis]=(1,1)
            q=np.pad(mass,pads)
            s=np.arange(mass.shape[axis])
            mass=.25*(np.take(q,s,axis)+2*np.take(q,s+1,axis)+np.take(q,s+2,axis))
    bg='#f8f6f0'
    ink='#10283d'
    muted='#41586c'
    blue='#116184'
    ochre='#9c4a0f'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.right':False,
        'axes.spines.top':False,'axes.labelcolor':ink,'xtick.color':muted,'ytick.color':muted,
        'text.color':ink,'axes.edgecolor':'#abb9bd','figure.facecolor':bg,'axes.facecolor':bg})
    fig,(a,b)=plt.subplots(1,2,figsize=(12.7,5.48),gridspec_kw={'width_ratios':[1.07,1.]})
    fig.subplots_adjust(left=.071,right=.965,bottom=.19,top=.749,wspace=.25)
    fig.text(.028,.923,'Where the stair reflections go',fontsize=20,weight='bold')
    fig.text(.029,.853,'Dock camera   /   21 quiet ripples over the held swell   /   414,720 sampled directions on four courses',
             fontsize=10,color=muted)
    a.set_title('At the airship, Y = 150 m',loc='left',pad=11,weight='bold',fontsize=12)
    cmap=LinearSegmentedColormap.from_list('inlet',[bg,'#c4e3df','#77c1c2','#2788a2','#164f77','#10283d'])
    a.imshow(mass.T,extent=(20,100,-24,100),origin='lower',aspect='auto',cmap=cmap,
             norm=PowerNorm(.46),interpolation='bilinear')
    clip=EYE[2]+top_slope()*(hi-EYE[1])
    zz=np.array((-15.,85.))
    side=.5625*((hi-EYE[1])+.012*(zz-EYE[2]))/np.sqrt(1+.012**2)
    a.plot([20,100],[clip,clip],lw=1,ls=(0,(5,3)),color=ink)
    a.plot(side,zz,lw=1,ls=(0,(5,3)),color=ink)
    a.text(22,clip+2.6,'Frame top',size=9)
    a.text(89.7,11,'Right edge',rotation=90,size=9)
    a.add_patch(Ellipse((c[0],c[2]),2*size[0],2*size[2],edgecolor=ochre,lw=1.6,
                        facecolor='#eba96631'))
    a.text(c[0],c[2]+10.1,'48 m envelope',color=ochre,ha='center',size=9,weight='bold')
    a.axhline(0,color='#98a6a7',lw=.8)
    a.set(ylim=(-12.,83.),xlim=(20,100),xlabel='Cross-harbour position X (m)',ylabel='Height Z (m)')
    a.set_xticks([20,40,60,80,100])
    a.set_yticks([0,20,40,60,80])
    a.tick_params(length=3,pad=5)
    b.set_title('How much can leave the frame?',loc='left',pad=11,weight='bold',fontsize=12)
    side,up=escape(p,r)
    depths=np.linspace(7.5,240,400)
    def cdf(exit_,values):
        i=exit_.argsort()
        n=np.searchsorted(exit_[i],depths)
        return np.r_[0.,np.cumsum(values[i])][n]/values.sum()
    b.grid(axis='y',color='#d9dfdd',lw=.7)
    b.set_axisbelow(True)
    b.plot(depths,cdf(up,np.ones_like(w)),color='#6a8091',lw=1.5,ls='--')
    b.plot(depths,cdf(up,w),color=blue,lw=2.3)
    b.plot(depths,cdf(side,w),color=ink,lw=1.7)
    b.set(xlim=(0,240),ylim=(-.011,.32),xlabel='Distance along the inlet Y (m)')
    b.set_xticks([0,40,80,120,160,200,240])
    b.set_yticks(np.arange(0,.31,.05))
    b.yaxis.set_major_formatter(PercentFormatter(1.,0))
    b.text(154,.285,'Over top, ray count',color=muted,fontsize=9)
    b.text(99,.177,'Over top, Fresnel weighted',color=blue,weight='bold',fontsize=9)
    b.text(55,.009,'Right only, weighted  <0.01%',color=ink,fontsize=9)
    pct=flight['geometry']['weight']
    b.scatter([hi],[pct],color=ochre,zorder=4,s=52)
    b.text(hi+6,pct,'Finite hull\n%.1f%% weighted'%(100*pct),color=ochre,va='center',weight='bold',fontsize=9)
    b.tick_params(length=3,pad=5)
    fig.text(.029,.048,'Darker blue marks greater reflected weight. These are geometric estimates before occlusion or sky brightness.',
             fontsize=9.5,color=muted)
    fig.savefig(args.out/'directions.png',dpi=150)
    plt.close(fig)


if __name__=="__main__":
    main()
