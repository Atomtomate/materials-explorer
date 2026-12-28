"""Plot measured response and transport data. No rendering, retouching or grading."""
import argparse
import json
import math
import os
from pathlib import Path

import numpy as np


def data(path):
    return json.loads(path.read_text(encoding='utf-8'))


def placement(root,dest):
    """Reconstruct both opaque edges from beam-plane coordinates.

    Interpolate only the fixed, tilted edge far below the equator. Splitting
    boundary cells estimates sensitivity to placement on the 288-square grid.
    """
    records={}
    for variant in ('old','prism'):
        source=root/'rays'/variant
        rows=data(root/'rays'/(variant+'-uv.json'))
        records[variant]={}
        for label in ('normal','tilt'):
            ray=rows[label][-1]
            row=ray['response']['design']
            n,p=ray['bundle'],ray['pitchMm']
            weights,fixed,moved=np.load(source/(label+'.npy')).astype('float64')
            assert weights.shape==(n,n)
            assert abs(weights.sum()*p*p-row['topAreaMM2']-row['baseAreaMM2'])<.001
            angle=math.radians(6 if label=='tilt' else 0)
            c,s=math.cos(angle),math.sin(angle)
            y=p*(n/2-.5-np.arange(n))[:,None]
            def projected(offset):
                return -520*s+offset*c
            assert np.array_equal(fixed,weights*(y>=projected(0)))
            assert np.array_equal(moved,weights*(y>=projected(ray['edgeCorrectionMm'])))
            recorded=row['bladeTopAreaMM2']+row['bladeBaseAreaMM2']
            assert abs(recorded-fixed.sum()*p*p)<.001
            raised=row['alignedTop']*row['topAreaMM2']+row['alignedBase']*row['baseAreaMM2']
            assert abs(raised-moved.sum()*p*p)<.001
            out=dict(pitchMm=p,edgeYmm=projected(0),upperAndLowerMM2=recorded,
                     alignedMM2=raised)
            if label=='tilt':
                # The narrow height sweep stays well inside the lower image.
                # The recorded binary edge removes zero upper hits.
                assert row['fractionTop']==1 and projected(1)<-50
                out['sweep']=[]
                for dz in (-1,0,1):
                    mask=np.clip(.5+(projected(dz)-y)/p,0,1)
                    blocked=float((mask*weights).sum()*p*p)
                    out['sweep'].append(dict(upMm=dz,blockedMM2=blocked,
                        totalFraction=1-blocked/(row['topAreaMM2']+row['baseAreaMM2']),
                        lowerIfNoUpperBlocked=1-blocked/row['baseAreaMM2']))
            records[variant][label]=out
    (dest/'placement.json').write_text(json.dumps(records,indent=2)+'\n',encoding='utf-8')


def aperture(plt,root,dest,tag):
    from matplotlib.patches import Circle
    labels={'near':'Inner','far':'Outer'}
    logs=data(root/'rays'/'old.json')['receivers']
    full=np.asarray(data(root/(tag+'-map.json')))
    m=data(root/'readings.json')['diagnostics'][tag]
    fig=plt.figure(figsize=(10.5,3.8))
    ax=fig.add_axes([.035,.13,.54,.73])
    ax.imshow(full,interpolation='nearest',extent=(304,378,398,362),vmin=0,vmax=1,cmap='magma')
    for k,item in logs.items():
        x,y=item['pixel']
        ax.add_patch(Circle((x,y),8.64*2048*32/(576*140),edgecolor='white',lw=1.2,fill=False))
        ax.text(x,y-9.3,labels[k],ha='center',color='white',size=11,weight='bold')
        x1,y1=m[k]['observed']
        ax.plot(x1,y1,marker='+',ms=10,mew=1.5,color='#06385b')
    ax.tick_params(length=0,pad=4)
    ax.set_xticks([310,325,340,355,370])
    ax.set_yticks([370,380,390])
    ax.set_xlabel('Horizontal position in the 2048 px parent view')
    fig.text(.598,.80,'Where the ink lands',weight='bold',size=15)
    fig.text(.598,.69,'Pale pixels lost light when the two\nblack discs covered the ivory.',size=11,linespacing=1.35,va='top')
    fig.text(.598,.47,'White circles trace the two apertures.\nCrosses mark the measured centres.',size=11,linespacing=1.35,va='top')
    fig.text(.598,.22,'Centre error',size=10,weight='bold')
    fig.text(.598,.135,'Outer  %.2f px       Inner  %.2f px'%
             (m['far']['centroidErrorPx'],m['near']['centroidErrorPx']),size=12,color='#005f84')
    fig.savefig(dest/'registration.png')
    plt.close(fig)


def transfer(plt,root,dest,variant):
    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Patch
    result=data(root/'rays'/(variant+'-uv.json'))
    fig=plt.figure(figsize=(13,4.7))
    fig.text(.032,.908,'Can a straight mask keep the lower half dark?',size=17,weight='bold')
    fig.text(.032,.838,'365 nm probe   /   first arrival at the jewel   /   blade 520 mm in front of centre',size=11)
    for i,(name,step,title) in enumerate([('normal',0,'Open, level beam'),
                                         ('normal',1,'Masked, level beam'),
                                         ('tilt',1,'Source raised 6°'),
                                         ('tilt',2,'6°, blade up 54.7 mm')]):
        a=np.load(root/'rays'/variant/(name+'.npy'))
        row=result[name][-1]['response']['design']
        status=np.where(a[step]>0,2,np.where(a[0]>0,1,0))
        left=.026+i*.241
        ax=fig.add_axes([left,.224,.223,.521])
        ax.imshow(status,cmap=ListedColormap(['#081f3b','#455878','#77dbf3']),
                  vmin=0,vmax=2,interpolation='nearest')
        ax.axis('off')
        ax.set_title(title,size=11,weight='bold',pad=5)
        fraction=[1.,row['fractionBase'],row['alignedBase']][step]
        ax.text(.5,-.108,'Lower half    %.1f%% of open beam'%(100*fraction),
                ha='center',transform=ax.transAxes,size=9.8)
    legend=[Patch(color=c,label=t) for c,t in
            [('#77dbf3','Reaches the stone'),('#455878','Blocked by the blade'),
             ('#081f3b','Misses or intercepted by hardware')]]
    fig.legend(handles=legend,loc='lower center',bbox_to_anchor=(.5,.008),ncol=3,frameon=False,
               handlelength=1,handleheight=1,columnspacing=2.1,fontsize=10)
    fig.savefig(dest/'blade.png')
    plt.close(fig)


def compare(plt,root,dest):
    """Matched 336 x 276 sensor fragments. Each print pixel stays one pixel."""
    datafile=data(root/'readings.json')
    panels=[
        ('Day', [('day-old-day-1','Original cut'), ('day-paint-day-1','Front material only'),
                 ('day-prism-day-1','Wider blue crown')]),
        ('Night', [('night-old-on-1','Original cut'), ('night-dim-on-1','All emission × 0.33'),
                   ('night-prism-on-1','Wider blue crown')])]
    if not all(name in datafile['frames'] for _,row in panels for name,_ in row):
        return
    width,height=1112,844
    fig=plt.figure(figsize=(width/125,height/125),dpi=125)
    def label(x,y,t,size=9,bold=False,**props):
        fig.text(x/width,1-y/height,t,fontsize=size,weight='bold' if bold else 'normal',**props)
    label(26,35,'Blue facets and light on the ivory',16,True)
    label(26,64,'Darker blue at the front can leave more light on the ivory than dimming the entire stone.',10)
    for r,(time,items) in enumerate(panels):
        top=108+r*367
        for j,(tag,name) in enumerate(items):
            left=26+j*362
            row=datafile['frames'][tag]
            assert row['box']==[168,88,576,576]
            shot=plt.imread(root/'frames'/(tag+'.png'))[150:426,94:430,:3]
            ax=fig.add_axes([left/width,1-(top+276)/height,336/width,276/height])
            ax.imshow(shot,interpolation='none')
            ax.axis('off')
            label(left,top-9,time+'  /  '+name,10,True)
            delta=row['colour']['common']['blueMinusRed']
            value=row['regions']['near']['star'][2]
            reading='B − R  %.0f     ·     Inner mark  %.3f'%(delta,value)
            label(left,top+22+276,reading,9,color='#005f84')
    label(26,826,'B − R uses 8-bit display codes. The inner mark reads scene-linear blue from the Star light group.',9)
    fig.savefig(dest/'cuts.png',dpi=125)
    plt.close(fig)


def lamps(plt,root,dest):
    """Native crops, with two measuring circles in the first one only."""
    from matplotlib.patches import Circle
    book=json.loads((root/'readings.json').read_text(encoding='utf-8'))
    tags=[('dark','night-old-off-1','Natural light'),
          ('alone','night-old-on-1','Natural + Star'),
          ('','night-old-on-1','All eight circuits'),
          ('slate','night-old-on-1','All eight, black ivory')]
    if len(book['circuits'])<4:
        return
    w,h=1254,601
    fig=plt.figure(figsize=(w/125,h/125),dpi=125)
    def label(x,y,t,size=9,bold=False,**props):
        fig.text(x/w,1-y/h,t,fontsize=size,weight='bold' if bold else 'normal',**props)
    label(26,38,'Which lamp reaches the ivory?',16,True)
    label(26,67,'The circles mark the two measuring sites. The diamond locates the warm patch below them.',10)
    for i,(mode,tag,heading) in enumerate(tags):
        if mode:
            row=book['circuits'][tag+'-'+mode]
            path=root/'circuits'/mode/(tag+'.png')
        else:
            row=book['frames'][tag]
            path=root/'frames'/(tag+'.png')
        data=row['regions']
        left=26+305*i
        label(left,108,heading,10.5,True)
        im=plt.imread(path)[135:447,85:373,:3]
        ax=fig.add_axes([left/w,1-(120+312)/h,288/w,312/h])
        ax.imshow(im,interpolation='none')
        if i==0:
            for x,y in ((355.909,380.025),(326.020,379.016)):
                ax.add_patch(Circle((x-168-85-.5,y-88-135-.5),7.05,
                    edgecolor='#f4edb8',fill=False,linewidth=.85))
            ax.plot(395-168-85-.5,508-88-135-.5,'D',ms=7,fillstyle='none',
                    markeredgewidth=.95,markeredgecolor='#f4edb8')
        ax.axis('off')
        a,b=data['near'],data['far']
        label(left,463,'Inner blue   %.3f'%a['combined'][2],10,True)
        label(left,490,'From Star   %.3f'%a['star'][2],9.5,color='#006685')
        label(left,519,'Outer blue   %.3f'%b['combined'][2],9.5)
        label(left,546,'Warm patch red   %.3f'%data['warm']['combined'][0],9.5,color='#8b4926')
    label(26,584,'Scene-linear channel means before denoising. The prints all use the same camera, moon and exposure.',9)
    fig.savefig(dest/'lamps.png',dpi=125)
    plt.close(fig)


def mirror(plt,dest):
    """Compare measured red with independently traced first-return masks."""
    from matplotlib.colors import ListedColormap
    from matplotlib.patches import Circle,Patch
    path=dest/'mirror.json'
    if not path.exists():
        return
    grids=json.loads(path.read_text(encoding='utf-8'))['grids']
    fig=plt.figure(figsize=(10.2,4.92),dpi=125)
    fig.text(.028,.926,'Why a warm spot survives on black ivory',size=16,weight='bold')
    fig.text(.028,.877,'All three panels cover the same part of the window. The circle marks the red measuring area.',size=10)
    colors=['#142943','#8175b7','#26a0a9','#f7c46d']
    for i,(width,title) in enumerate(((2048,'Reflected ray reaches the lamp'),
            (2048,'Black ivory, Combined red'),(1024,'Full view, Pilot red'))):
        factor=2048//width
        rows=np.array(grids[str(width)]['rows'])
        image=(rows[:,3]+2*rows[:,4] if not i else rows[:,5]).reshape(44//factor,42//factor)
        ax=fig.add_axes([.03+i*.305,.21,.272,.59])
        cmap='inferno' if i else ListedColormap(colors)
        shown=ax.imshow(image,cmap=cmap,interpolation='nearest',vmin=0,vmax=1.1 if i else 3,
                        extent=(374,416,530,486))
        ax.add_patch(Circle((395,508),6,fill=False,lw=1.1,edgecolor='#ffffff'))
        ax.set_title(title,size=10,weight='bold')
        ax.axis('off')
    bar=fig.colorbar(shown,cax=fig.add_axes([.919,.225,.014,.56]),extend='max')
    bar.set_label('Scene-linear red')
    labels=('Neither face','Outer only','Inner only','Both faces')
    fig.legend(handles=[Patch(color=c,label=t) for c,t in zip(colors,labels)],loc='lower left',
               bbox_to_anchor=(.026,.018),ncol=2,frameon=False,fontsize=9)
    fig.text(.35,.113,'Left and middle use the 2048 px parent. Right uses the 1024 px preview.',size=9.4)
    fig.text(.35,.060,'The traced masks predict possible paths. The two measured maps share a scale.',size=9.4)
    fig.savefig(dest/'mirror.png',dpi=125)
    plt.close(fig)


def run():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--root',type=Path,default=Path('D:/Constellate-render-cache/TideGate/signal/globe-3'))
    cli.add_argument('--archive',action='store_true')
    cli.add_argument('--mask',default='night-old-on-1-ink')
    cli.add_argument('--variant',default='prism')
    args=cli.parse_args()
    root=args.root.resolve()
    os.environ['MPLCONFIGDIR']=str(root/'mpl')
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':9,'text.color':'#122e4b',
            'axes.labelcolor':'#29445a','xtick.color':'#29445a','ytick.color':'#29445a',
            'figure.facecolor':'#fcfaf4','savefig.dpi':125})
    dest=Path(__file__).parent if args.archive else root
    placement(root,dest)
    transfer(plt,root,dest,args.variant)
    compare(plt,root,dest)
    lamps(plt,root,dest)
    mirror(plt,dest)
    if (root/(args.mask+'-map.json')).exists():
        aperture(plt,root,dest,args.mask)


if __name__=='__main__':
    run()
