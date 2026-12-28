"""Spatial audit of ray access and the measured glossy pass. No edited scene imagery."""
import os
import argparse
from pathlib import Path
from paths import SCRATCH,HERE,read
os.environ['MPLCONFIGDIR']=str(SCRATCH/'mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.colors import LinearSegmentedColormap,ListedColormap
from matplotlib.patches import Patch
from matplotlib.ticker import PercentFormatter
import numpy as np


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=SCRATCH,type=Path)
    parser.add_argument('--out',default=HERE,type=Path)
    args=parser.parse_args()
    m=np.load(args.root/'masks.npz')
    r=read(args.root/'open.json')
    x,y,X,Y=r['clip']
    assert [Y-y,X-x]==m['shape'].tolist()
    fill='#e9e9df'
    fg='#10283d'
    quiet='#41586c'
    bg='#f8f6f0'
    lines='#a2b3b8'
    levels=['#aedbd4','#72b2b8','#347b9b','#183c65']
    lamp=LinearSegmentedColormap.from_list('access',['#142a3e','#185f7e','#25b6bb','#f7e3a8'])
    colors=ListedColormap(['#d0d6d3']+levels)
    delta=LinearSegmentedColormap.from_list('loss',['#9f4d15','#f1e0c3','#f9f8f2','#a5d6da','#065376'])
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'axes.spines.right':False,
        'axes.spines.top':False,'axes.labelcolor':fg,'xtick.color':quiet,'ytick.color':quiet,
        'text.color':fg,'axes.edgecolor':lines,'figure.facecolor':bg,'axes.facecolor':fill})
    fig,ax=plt.subplots(3,2,figsize=(12,9.97))
    fig.subplots_adjust(left=.055,right=.963,bottom=.14,top=.862,hspace=.705,wspace=.131)
    fig.text(.028,.953,'Which ripples see the airship?',fontsize=19,weight='bold')
    fig.text(.029,.911,'Dock view   /   1024 × 576 pixels   /   Each panel uses the same lower-right part of the frame.',
             fontsize=10,color=quiet)

    def panel(a,title,values,cmap,limits,include):
        t=np.full(m['shape'],np.nan)
        t[m['iy'][include],m['ix'][include]]=values[include]
        a.set_title(title,loc='left',pad=8,weight='bold',size=11)
        im=a.imshow(t,extent=(x,X,Y,y),interpolation='nearest',aspect='auto',origin='upper',
                    cmap=cmap,vmin=limits[0],vmax=limits[1])
        a.set_xticks([600,700,800,900,1000])
        a.set_yticks([425,475,525,575])
        a.set_ylim(576,417)
        a.set_xlim(596,1024)
        a.tick_params(length=3,pad=4,labelsize=8)
        return im

    def bar(a,im,text,perc=False):
        bounds=a.get_position()
        box=fig.add_axes((bounds.x0+.002,bounds.y0-.049,bounds.width*.36,.009))
        scale=fig.colorbar(im,cax=box,orientation='horizontal')
        scale.set_ticks([im.norm.vmin,(im.norm.vmin+im.norm.vmax)/2,im.norm.vmax])
        if perc:
            scale.ax.xaxis.set_major_formatter(PercentFormatter(1.,0))
        scale.ax.tick_params(labelsize=8,length=2,pad=2)
        fig.text(bounds.x0+bounds.width*.419,bounds.y0-.049,text,color=quiet,fontsize=8.5)

    use=m['flight']
    role=m['dominant']
    actual=np.where((role>4)&m['clear'],role-4,0)
    panel(ax[0,0],'Refracted view of the four returns',actual,colors,(-.5,4.5),use)
    legend=[Patch(facecolor=c,label=str(k+1)) for k,c in enumerate(levels)]
    legend.append(Patch(facecolor='#d0d6d3',label='Tread or mixed'))
    ax[0,0].legend(handles=legend,ncol=5,frameon=False,bbox_to_anchor=(0.,-.19),loc='upper left',
                   borderaxespad=0,handlelength=1.,handletextpad=.45,columnspacing=1.04,fontsize=8.5)
    im=panel(ax[0,1],'Beyond the right edge by Y = 40 m',m['side'],lamp,(0.,1.),use)
    bar(ax[0,1],im,'Reflected weight beyond the edge',True)
    im=panel(ax[1,0],'Paths to the 48 m envelope',m['prop'],lamp,(0.,1.),use)
    bar(ax[1,0],im,'Reflected weight meeting the hull',True)
    im=panel(ax[1,1],'Loss of direct glossy light',m['direct'],delta,(-.03,.03),use)
    bar(ax[1,1],im,'Control − airship, linear luminance')
    im=panel(ax[2,0],'Loss of indirect glossy light',m['indirect'],delta,(-.03,.03),use)
    bar(ax[2,0],im,'Control − airship, linear luminance')
    im=panel(ax[2,1],'Change in the displayed picture',m['displayDifference'],delta,(-8.,8.),use)
    bar(ax[2,1],im,'Control − airship, display codes')
    fig.text(.029,.028,'A return needs 12 of 16 paths to agree. In the three difference maps blue marks a decrease and orange an increase.',
              fontsize=9.5,color=quiet)
    fig.savefig(args.out/'footprints.png',dpi=150)
    plt.close(fig)


if __name__=='__main__':
    main()
