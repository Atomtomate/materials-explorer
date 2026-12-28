"""Visualize losses in the central gate passage, using measurements only."""
import argparse
import os
from pathlib import Path
import numpy as np
from PIL import Image
from paths import read,HERE,SCRATCH
from measure import luminance,plate
os.environ['MPLCONFIGDIR']=str(SCRATCH/'mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.colors import LinearSegmentedColormap


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=SCRATCH,type=Path)
    parser.add_argument('--out',default=HERE,type=Path)
    a=parser.parse_args()
    src=a.root
    f=read(src/'banks.json')['registered']
    series=f['profile']
    r,b=plate(src,'shadow')
    x,y,X,Y=r['clip']
    base=np.array(Image.open(src/'model-9'/'day.png').convert('RGB')).astype(float)[y:Y,x:X]
    light=luminance(base-b['display'])
    ink='#10283d'
    quiet='#41586c'
    bg='#f8f6f0'
    blue='#116184'
    ochre='#9c4a0f'
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9.5,'axes.spines.right':False,
        'axes.spines.top':False,'axes.labelcolor':ink,'xtick.color':quiet,'ytick.color':quiet,
        'text.color':ink,'axes.edgecolor':'#abb9bd','figure.facecolor':bg,'axes.facecolor':bg})
    fig,(left,right)=plt.subplots(1,2,figsize=(12.6,4.8),gridspec_kw={'width_ratios':[1.45,1.]})
    fig.subplots_adjust(left=.067,right=.966,top=.712,bottom=.274,wspace=.265)
    fig.text(.028,.921,'The strongest band falls across the mist',fontsize=18,weight='bold')
    fig.text(.029,.844,'Under the gate    /    Real daylight, same exposure    /    A positive difference means the airship darkens the scene.',
             fontsize=10,color=quiet)
    left.set_title('Loss in display codes',loc='left',size=11,weight='bold',pad=10)
    ramp=LinearSegmentedColormap.from_list('codes',['#dfa866','#f5f2e7','#aad3d0','#368497','#142d4b'])
    im=left.imshow(light,extent=(x,X,Y,y),origin='upper',aspect='auto',interpolation='nearest',
                   vmin=-8,vmax=24,cmap=ramp)
    left.set(xlim=(650,930),ylim=(340,296),ylabel='Image row')
    left.set_xticks(np.arange(660,921,40))
    left.set_yticks([296,304,312,320,328,336])
    left.add_patch(Rectangle((754,304),60,3,fill=False,lw=1.2,ec=ochre))
    left.add_patch(Rectangle((747,315),60,3,fill=False,lw=1.2,ec=blue))
    left.text(824,304.2,'Mist   16.64',color=ochre,fontsize=9.5,weight='bold',
              bbox=dict(facecolor=bg,edgecolor='none',pad=1.5))
    left.text(817,318.2,'Sea    4.18',color=blue,fontsize=9.5,weight='bold',
              bbox=dict(facecolor=bg,edgecolor='none',pad=1.5))
    box=fig.add_axes((.068,.15,.273,.018))
    col=fig.colorbar(im,cax=box,orientation='horizontal')
    col.set_ticks([-8,0,8,16,24])
    col.ax.tick_params(labelsize=8.5,length=2,pad=3)
    fig.text(.365,.148,'Image columns 650–929',fontsize=8.5,color=quiet)
    right.set_title('Vertical profile, columns 754–813',loc='left',size=11,weight='bold',pad=10)
    right.grid(axis='y',color='#d9dfdd',lw=.7)
    right.set_axisbelow(True)
    rows=series['y']
    for key,label,c,ls in [('rawLoss','Linear loss',blue,'-'),('predicted','Shaded mist',ochre,'--')]:
        v=np.asarray(series[key])
        right.plot(rows,v/v.max(),lw=2.,label=label,color=c,ls=ls)
    right.set(xlim=(296,319),ylim=(-.04,1.05),ylabel='Fraction of own peak',xlabel='Image row')
    right.set_xticks([296,300,304,308,312,316,319])
    right.legend(frameon=False,loc='upper right',fontsize=8.5)
    right.text(310.8,.56,'r = %.2f'%series['rawCorrelation'],fontsize=10,color=ink,weight='bold')
    fig.text(.028,.034,'Each outlined window spans 60 × 3 pixels. The mist estimate uses the smooth bank envelope and excludes the fine folds.',
             fontsize=9.2,color=quiet)
    fig.savefig(a.out/'profile.png',dpi=150)
    plt.close(fig)


if __name__=='__main__':
    main()
