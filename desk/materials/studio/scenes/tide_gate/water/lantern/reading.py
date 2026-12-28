"""Read the same central tracks in three native night plates."""
import argparse
from pathlib import Path
import numpy as np
from survey import HERE,SCRATCH,read
from plan import plt,style,BG,INK,BLUE,WHEAT,GREEN,QUIET
from matplotlib.lines import Line2D


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=SCRATCH,type=Path)
    parser.add_argument('--out',default=HERE,type=Path)
    args=parser.parse_args()
    first=read(args.root/'night-lit-meter.json')
    grille=read(args.root/'visor'/'night-lit-meter.json')
    series=[('Unpowered grille',grille['dark']['display'],QUIET),
            ('Open hood',first['lit']['display'],WHEAT),
            ('Powered grille',grille['lit']['display'],GREEN)]
    style()
    fig,(left,right)=plt.subplots(1,2,figsize=(12,5.75),gridspec_kw={'width_ratios':[1.,1.19]})
    fig.subplots_adjust(left=.095,right=.96,top=.749,bottom=.216,wspace=.31)
    fig.text(.028,.913,'The lower steps gain the most light',weight='bold',size=17)
    dots=[Line2D([0],[0],marker='o',label=k,color=col,lw=2,markersize=5) for k,q,col in series]
    fig.legend(handles=dots,loc='upper left',bbox_to_anchor=(.021,.891),frameon=False,ncol=3,fontsize=9.6)
    left.set_title('Mean level on each of four courses',loc='left',size=11,weight='bold',pad=14)
    left.set_axisbelow(True)
    left.grid(axis='x',color='#d9dfdd',lw=.7)
    levels=np.arange(4)[::-1]
    for j,(k,q,c) in enumerate(series):
        a=np.array(q['Y'])
        y=levels+.213*(1-j)
        left.hlines(y,a[:,2],a[:,0],linewidth=2,color=c)
        left.scatter(a[:,2],y,s=28,lw=1.5,edgecolor=c,facecolor=BG,zorder=3)
        left.scatter(a[:,0],y,s=34,lw=.2,color=c,zorder=4)
        if j==2:
            for t,v in zip(a[:,0],y):
                left.text(t+2.7,v,'%.0f'%t,color=GREEN,fontsize=8.5,va='center',weight='bold')
    left.spines['left'].set_visible(False)
    left.set_yticks(levels,('1    Shallow','2','3','4    Deep'))
    left.tick_params(axis='y',length=0,pad=8)
    left.set_xlim(10,100)
    left.set_xticks(np.arange(20,101,20))
    left.set_ylim(-.45,3.45)
    left.set_xlabel('Display luma (0–255)',labelpad=7)
    right.set_title('Weakest gap across the flight',loc='left',size=11,weight='bold',pad=14)
    right.set_axisbelow(True)
    right.grid(axis='y',color='#d9dfdd',lw=.7)
    right.axhline(0,color=INK,lw=.9)
    right.axhline(12,color=QUIET,lw=.7,linestyle=(0,(4,4)))
    x=767+np.arange(10)*18
    right.axvspan(920,938,facecolor='#eee0cb',zorder=-1)
    right.text(928,34,'Buoy',fontsize=8,color='#89521b',ha='center')
    for k,q,c in series:
        right.plot(x,q['absolute']['0']['weakest'],marker='o',color=c,markersize=4.5,
                   markeredgewidth=.4,markeredgecolor=BG,linewidth=1.45)
    right.set_xlim(758,938)
    right.set_ylim(-20,38)
    right.set_xticks(x[1::2])
    right.set_yticks([-20,-10,0,12,20,30])
    right.set_xlabel('Centre of each 18-pixel group (image X)',labelpad=7)
    right.set_ylabel('Tread minus neighbouring face (codes)')
    fig.text(.028,.058,'Open circles mark the vertical faces. Solid dots mark the treads. The dashed line marks a 12-code gap. The right edge crosses the amber reflection.',
             fontsize=9.0,color=QUIET)
    fig.savefig(args.out/'reading.png',dpi=150)
    plt.close(fig)


if __name__=='__main__':
    main()
