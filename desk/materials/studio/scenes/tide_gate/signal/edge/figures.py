"""Print the live pixel crops and overlay no shading on the jewel."""
import argparse
import json
import os
from pathlib import Path

import numpy as np


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path('D:/Constellate-render-cache/TideGate/signal/globe-9'))
    parser.add_argument('--archive',action='store_true')
    args=parser.parse_args()
    root=args.root.resolve()
    os.environ['MPLCONFIGDIR']=str(root/'mpl')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'text.color':'#122e4b',
            'axes.labelcolor':'#29445a','xtick.color':'#29445a','ytick.color':'#29445a',
            'figure.facecolor':'#fcfaf4','savefig.dpi':120})
    dest=Path(__file__).parent if args.archive else root
    frames=json.loads((dest/'readings.json').read_text(encoding='utf-8'))['frames']
    active=all(m+'-'+c in frames for m in ['dawn','night'] for c in ['base','pale','cobalt'])
    w,h=1032,976 if active else 470
    fig=plt.figure(figsize=(w/120,h/120),dpi=120)
    def label(x,y,t,size=9,bold=False,**kw):
        fig.text(x/w,1-y/h,t,size=size,weight='bold' if bold else 'normal',**kw)
    def panel(x,y,u,v):
        return fig.add_axes([x/w,1-(y+v)/h,u/w,v/h])
    def show(rgb,x,y):
        v,u,_=rgb.shape
        a=panel(x,y,u,v)
        a.imshow(rgb,interpolation='none')
        a.axis('off')
    def plate(tag):
        img=plt.imread(root/(tag+'.png'))[:,:,:3]
        assert img.shape==(162,192,3)
        return img
    label(26,38,'A passive edge for the daylight star',17,True)
    label(26,68,'Only the bevel’s base colour changes within each row. Daylight leaves all artificial light off.',10)
    ax=panel(710,149,287,194)
    ax.grid(axis='y',color='#d0dbe1',lw=.8)
    for i,(tag,title,col) in enumerate([('base','Standard Kite','#536574'),
                                         ('pale','Pale bevel','#b2592b'),('cobalt','Cobalt bevel','#0065aa')]):
        x=26+211*i
        key='day-'+tag
        label(x,109,title,10,True,color=col)
        img=plate(key)
        show(img,x,120)
        show(img.reshape(81,2,96,2,3).mean(axis=(1,3)),x,294)
        show(img[:160].reshape(40,4,48,4,3).mean(axis=(1,3)),x+119,294)
        stats=frames[key]['display']['1024']
        label(x,403,'Median    %.1f'%stats['edge']['median'],9.5,True,color=col)
        label(x,427,'Below 15    %d / %d'%(stats['edge']['weak'][1],stats['edge']['n']),9)
        ax.plot(np.arange(8),[s['median'] for s in stats['segments']],color=col,
                marker=['o','s','D'][i],ms=4,lw=1.5)
    label(700,106,'Daylight by direction, seed 1827',10,True)
    ax.set_xticks(np.arange(8),['E','NE','N','NW','W','SW','S','SE'],size=7.6)
    ax.set_xlim(-.35,7.35)
    ax.set_ylim(bottom=0)
    ax.set_ylabel('Median RGB distance')
    ax.spines[['top','right']].set_visible(False)
    label(688,394,'Native 1024 px print above.',9.2)
    label(688,417,'512 and 256 px estimates below.',9.2)
    if active:
        for row,mood in enumerate(('dawn','night')):
            y=485+224*row
            label(26,y,mood.title(),12,True)
            label(685,y,'Inner and outer Star blue',10.2,True)
            label(817,y+42,'Inner',9,True)
            label(911,y+42,'Outer',9,True)
            for i,(tag,title,col) in enumerate([('base','Kite','#536574'),
                                               ('pale','Pale','#b2592b'),('cobalt','Cobalt','#0065aa')]):
                key=mood+'-'+tag
                show(plate(key),26+i*211,y+14)
                power=frames[key]['groups']['Star']
                hrow=y+77+32*i
                label(685,hrow,title,9.5,True,color=col)
                for x,k in ((817,'near'),(911,'far')):
                    label(x,hrow,'%.5f'%power[k][2],9.5,True,color=col)
        label(26,944,'Active rows follow the same column order. All prints use 0 EV. The ivory readings use raw scene-linear blue.',9.2)
    fig.savefig(dest/'edges.png',dpi=120)
    plt.close(fig)


if __name__=='__main__':
    main()
