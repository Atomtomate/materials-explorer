"""Print the native sensor windows and measured readings without effects."""
import argparse
import json
import os
from pathlib import Path
import numpy as np


class Page:
    def __init__(self,plt,w,h):
        self.plt,self.w,self.h=plt,w,h
        self.fig=plt.figure(figsize=(w/120,h/120),dpi=120)

    def label(self,x,y,t,size=9,bold=False,**attrs):
        self.fig.text(x/self.w,1-y/self.h,t,size=size,weight='bold' if bold else 'normal',**attrs)

    def panel(self,x,y,w,h):
        return self.fig.add_axes([x/self.w,1-(y+h)/self.h,w/self.w,h/self.h])

    def show(self,rgb,x,y,factor=1):
        v,u=rgb.shape[:2]
        ax=self.panel(x,y,u*factor,v*factor)
        ax.imshow(rgb,interpolation='nearest')
        ax.axis('off')

    def finish(self,path):
        self.fig.savefig(path,dpi=120)
        self.plt.close(self.fig)


def decode(root,name):
    return json.loads((root/(name+'.json')).read_text(encoding='utf-8'))


def plate(plt,root,tag):
    a=plt.imread(root/'frames'/(tag+'.png'))[:,:,:3]
    assert a.shape==(162,192,3)
    return a


def night(plt,root,dest,r):
    page=Page(plt,994,965)
    show,label=page.show,page.label
    label(27,39,'Where the star is brightest',18,True)
    label(27,68,'The same outward RGB total and the same reverse table. Only the emission on the front moves.',10)
    keys=('plain','soft','pin')
    names=('Kite cuts, unchanged light','Even centre, 8 mm','White pin, 5 mm')
    cols=('#394f65','#b15320','#006688')
    for i,(tag,title,col) in enumerate(zip(keys,names,cols)):
        x=27+323*i
        name='night-'+tag
        img=plate(plt,root,name)
        f=r['frames'][name]
        label(x,112,title,10.6,True,color=col)
        show(img,x,126)
        show(img.reshape(81,2,96,2,3).mean(axis=(1,3)),x+203,126)
        show(img[:160].reshape(40,4,48,4,3).mean(axis=(1,3)),x+203,224)
        show(img[35:123,53:149],x,308,3)
        label(x,602,'Star Y, central 3 × 3',9.4)
        label(x+285,602,'%.2f'%f['raw']['spot']['heart'],10,True,color=col,ha='right')
        label(x,626,'Star Y, brightest 2 × 2',9.4)
        label(x+285,626,'%.2f'%f['raw']['spot']['block'],10,True,color=col,ha='right')
        label(x,650,'Print luma at 512 px',9.4)
        label(x+285,650,'%.1f'%f['print']['sizes']['512']['centreY'],10,True,color=col,ha='right')
    label(27,692,'A horizontal slice through the apex',11.5,True)
    ax=page.panel(80,716,524,176)
    ax.grid(axis='y',color='#d0dbe1',lw=.8)
    for k,c,style in zip(keys,cols,(':','--','-')):
        line=r['frames']['night-'+k]['raw']['throughTip']
        ax.plot(np.arange(-44,45),line,color=c,lw=1.6,ls=style)
    reference=r['originals']['model-9']['Pilot']['peak']
    ax.axhline(reference,color='#a98122',lw=1,ls='--')
    ax.set_xlim(-44,44)
    ax.set_ylim(bottom=0)
    ax.set_xlabel('Horizontal offset in native pixels')
    ax.set_ylabel('Scene-linear Y')
    ax.spines[['top','right']].set_visible(False)
    label(651,730,'How to read the prints',10.3,True)
    for i,t in enumerate(('Native 1024 px sensor on the left.',
                          '512 and 256 px means on the right.',
                          'The detail below is enlarged 3×.',
                          'No glare is added.')):
        label(651,756+i*22,t,9.3)
    label(651,858,'The dashed gold line marks the',9.3,color='#86641a')
    label(651,880,'work lamp’s peak in the original',9.3,color='#86641a')
    label(651,902,'model-9 frame. It has its own circuit.',9.3,color='#86641a')
    page.finish(dest/'night.png')


def field(plt,root,dest,r,a,edge):
    page=Page(plt,1000,764)
    show,label=page.show,page.label
    label(27,38,'The same stone in the working instrument',17,True)
    label(27,69,'Read across each pair at 0 EV. The first pair has all eight artificial groups off.',10)
    pairs=(('day-kite','day-pin'),('dawn-kite','dawn-pin'),('night-off-pin','night-pin'))
    for i,(left,right) in enumerate(pairs):
        y=114+204*i
        name={'cobalt':'Cobalt','pale':'Pale','base':'Kite'}[r['bevel']]
        label(27,y-10,['Day  /  '+name,'Dawn  /  '+name,'Night  /  Star off'][i],9.8,True)
        label(235,y-10,['Day  /  Pin','Dawn  /  Pin','Night  /  Star on'][i],9.8,True)
        for j,k in enumerate((left,right)):
            if k.endswith('-kite'):
                img=plt.imread(edge/(r['frames'][k]['tag']+'.png'))[:,:,:3]
            else:
                img=plate(plt,root,k)
            show(img,27+208*j,y)
    label(475,105,'Which rays reach the glass?',11.5,True)
    masks=a['sites']['masks']
    key=[('stone','Stone','#528cdf'),('ivory','Scale','#f1dbb2'),('engraving','Inlay','#c4a060'),
         ('gap','Gaps','#50e7d5'),('wall','Outer band','#668294'),('hoop','Meridian','#a66942')]
    image=np.full((162,192,3),[9,28,51],np.uint8)
    from matplotlib.colors import to_rgb
    from matplotlib.patches import Patch
    for name,title,c in key:
        for i,n in masks[name]:
            for p in range(i,i+n):
                image[p//1024-108,p%1024-128]=np.array(to_rgb(c))*255
    for q in a['sites']['marks'].values():
        for i,j in q['native']:
            image[j-108,i-128]=[212,66,29]
    show(image,479,121,2)
    legend=page.panel(454,457,467,44)
    legend.axis('off')
    entries=[Patch(color=c,label=t) for _,t,c in key]+[Patch(color='#d4421d',label='Ivory marks')]
    legend.legend(handles=entries,loc='center',ncol=3,frameon=False,handlelength=1,fontsize=8.5,
                  columnspacing=1.35)
    label(476,554,'Light from the star on the ivory',11.4,True)
    for x,t in ((476,'Native night'),(739,'Inner blue'),(853,'Outer blue')):
        label(x,588,t,9.1,True)
    for j,(k,title) in enumerate((('plain','Kite cuts'),('soft','Even centre'),('pin','White pin'))):
        data=r['frames']['night-'+k]['groups']['Star']
        y=617+28*j
        label(476,y,title,9.1)
        for x,m in ((739,'near'),(853,'far')):
            label(x,y,'%.5f'%data[m][2],9.2,True,color='#006685')
    label(27,730,'Every print is a sensor crop. The coloured diagram shows the sampling areas through the housing.',9.8)
    page.finish(dest/'field.png')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',type=Path,default=Path('D:/Constellate-render-cache/TideGate/signal/lantern-9'))
    parser.add_argument('--edge',type=Path,default=Path('D:/Constellate-render-cache/TideGate/signal/globe-9'))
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
    r,a=decode(dest,'readings'),decode(dest,'audit')
    if all('night-'+k in r['frames'] for k in ('plain','pin','soft')):
        night(plt,root,dest,r)
    if all(k in r['frames'] for k in ('day-kite','dawn-kite','day-pin','dawn-pin','night-off-pin','night-pin')):
        field(plt,root,dest,r,a,args.edge)


if __name__=='__main__':
    main()
