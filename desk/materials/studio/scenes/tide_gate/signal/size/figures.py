"""Plot the measured support and print-scale comparison. No lighting or grading."""
from pathlib import Path
import argparse
import json
import os

import numpy as np


def data(p):
    return json.loads(p.read_text(encoding='utf-8'))


def prints(plt,root,dest,r):
    w,h=984,1056
    fig=plt.figure(figsize=(w/120,h/120),dpi=120)
    def label(x,y,t,size=9,bold=False,**props):
        fig.text(x/w,1-y/h,t,fontsize=size,weight='bold' if bold else 'normal',**props)
    label(27,38,'The compass at harbour scale',17,True)
    label(27,67,'The two cuts have the same integrated outward RGB emission. Both are off during the day.',10)
    for x,t in ((27,'Prism  /  1024 px'),(339,'Kite  /  1024 px'),(657,'512 px  /  box average')):
        label(x,104,t,11,True)
    def show(rgb,left,top):
        size=rgb.shape[0]
        a=fig.add_axes([left/w,1-(top+size)/h,size/w,size/h])
        a.imshow(rgb,interpolation='none')
        a.axis('off')
    for j,mood in enumerate(('day','dawn','night')):
        top=117+j*307
        q=[]
        for i,k in enumerate(('prism','kite')):
            tag=mood+'-'+k+('-day-1' if mood=='day' else '-on-1')
            img=plt.imread(root/'frames'/(tag+'.png'))[:,:,:3]
            assert img.shape==(288,288,3)
            show(img,27+312*i,top)
            small=img.reshape(144,2,144,2,3).mean(axis=(1,3))
            show(small,657+155*i,top)
            q.append(r['frames'][tag])
        label(657,top+174,mood.title(),11,True)
        for i,col in enumerate(('Prism','Kite')):
            label(874+76*i,top+174,col,9.3,True,ha='right')
        rows=[
            ('Added pixels, B − R',lambda a:a['print']['added']['blueMinusRed'],1),
            ('Added pixels, luma',lambda a:a['print']['added']['medianY'],1),
            ('Ice and Deep split',lambda a:a['print']['surfaces']['split'],1),
            ('Inner Star blue',lambda a:a['meters']['near']['star'][2],3)]
        for n,(name,get,places) in enumerate(rows):
            pos=top+201+26*n
            label(657,pos,name,8.9)
            for i,row in enumerate(q):
                label(874+76*i,pos,f'{get(row):.{places}f}',9.2,True,ha='right',color='#006685')
    fig.savefig(dest/'native.png')
    plt.close(fig)


def map_fit(plt,root,dest,r):
    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Patch
    fig=plt.figure(figsize=(10.5,4.4))
    fig.text(.038,.917,'Where can the wider star fit?',size=16,weight='bold')
    left,right=126,301
    top,bottom=121,252
    mask=np.zeros((bottom-top,right-left),np.uint8)
    def fill(rows,v):
        for i,j in rows:
            if left<=i<right and top<=j<bottom:
                mask[j-top,i-left]=v
    old,new=(data(root/'geometry'/(k+'.json'))['view'] for k in ('prism','kite'))
    for k in ('hoop','rim','witness'):
        fill(old['masks'][k],1)
    fill(new['masks']['stone'],3)
    fill(old['masks']['stone'],2)
    for m in old['marks'].values():
        fill(m['ids'],4)
    colors=['#081f3b','#eed7a9','#4687db','#63e0d1','#b93e1c']
    ax=fig.add_axes([.036,.19,.404,.636])
    ax.imshow(mask,interpolation='nearest',cmap=ListedColormap(colors),vmin=0,vmax=4,
              extent=(left,right,bottom,top))
    ax.axis('off')
    captions=['Scale and hoop','Prism','Added area','Ivory marks']
    ax.legend(handles=[Patch(color=c,label=t) for c,t in zip(colors[1:],captions)],
              loc='upper center',bbox_to_anchor=(.5,-.015),ncol=2,frameon=False,
              columnspacing=1.6,handlelength=1,fontsize=9)
    ax=fig.add_axes([.529,.29,.426,.514])
    ax.grid(axis='y',color='#d0dbe1',lw=.8)
    sweep=r['audit']['sweep']['horizontal']
    x=np.arange(135,201)
    ax.axvline(149,ls='--',lw=1.4,color='#007b75')
    ax.text(150.2,11,'Kite',color='#007b75',weight='bold')
    for who,label,color in (('ties','End pearl','#b44520'),('stone','Jewel','#194783')):
        y=[sweep[str(a)]['near2'][who] for a in x]
        ax.bar(x,y,width=.86,label=label,color=color)
    ax.set_xlim(134,201)
    ax.set_xticks([135,149,162,174,185,200])
    ax.set_yticks([0,3,6,9,12])
    ax.set_xlabel('Horizontal radius in millimetres')
    ax.set_ylabel('Inner points hidden')
    for edge in ['top','right']:
        ax.spines[edge].set_visible(False)
    ax.legend(loc='upper center',frameon=False,fontsize=9)
    fig.text(.51,.095,'At 162–173 mm the end pearl crosses the inner mark.',size=9.5)
    fig.text(.51,.048,'The stone first masks one of its 153 points at 180 mm.',size=9.5)
    fig.savefig(dest/'fit.png')
    plt.close(fig)


def run():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root',type=Path,default=Path('D:/Constellate-render-cache/TideGate/signal/globe-4'))
    cli.add_argument('--archive',action='store_true')
    args=cli.parse_args()
    root=args.root.resolve()
    os.environ['MPLCONFIGDIR']=str(root/'mpl')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'text.color':'#122e4b',
            'axes.labelcolor':'#29445a','xtick.color':'#29445a','ytick.color':'#29445a',
            'figure.facecolor':'#fcfaf4','savefig.dpi':120})
    dest=Path(__file__).parent if args.archive else root
    r=data(dest/'readings.json')
    map_fit(plt,root,dest,r)
    if all(m+'-'+c+'-on-1' in r['frames'] for m in ('night','dawn') for c in ('prism','kite')):
        prints(plt,root,dest,r)


if __name__=='__main__':
    run()
