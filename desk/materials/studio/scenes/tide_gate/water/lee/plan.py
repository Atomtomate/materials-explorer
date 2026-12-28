"""Plot measured support and phase sensitivity using the same wall coordinates."""
from optical import *
from pathlib import Path
import os
import argparse
os.environ['MPLCONFIGDIR']=str(ROOT/'plots')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon
from matplotlib.colors import LinearSegmentedColormap
from matplotlib.lines import Line2D

INK='#10283d'
DIM='#446071'
BG='#faf8f3'
COPPER='#a3581b'
TEAL='#077e7b'
NAVY='#244e90'
SKY='#d0dde0'
COLORS={'quiet':DIM,'bound':COPPER,'directional':TEAL,'pocket':NAVY}
NAMES={'quiet':'Original','bound':'No local ripples','directional':'By direction','pocket':'Wind pocket'}


def style():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.right':False,
        'axes.spines.top':False,'axes.labelcolor':INK,'xtick.color':DIM,'ytick.color':DIM,
        'text.color':INK,'axes.edgecolor':'#abb9bd','figure.facecolor':BG,'axes.facecolor':BG})


def save(fig,out):
    fig.savefig(out,dpi=144)
    plt.close(fig)


def flight(ax,prof):
    for j in range(4):
        x1,x2=prof.stamp['water']['ends'][j]
        end=prof.stamp['water']['back'][j]
        corners=[(x,q+SKEW*(x-.9)) for x,q in ((x1,Q[j]),(x2,Q[j]),(x2,end),(x1,end))]
        ax.add_patch(Polygon(corners,edgecolor=INK,facecolor='none',lw=1))
        x=x1+.205
        ax.text(x,(Q[j]+end)*.5+SKEW*(x-.9),str(j+1),weight='bold',size=9.4,
            va='center',ha='center',bbox=dict(boxstyle='circle,pad=.15',fc=BG,lw=0))
    def point(a,v):
        x=lee.WEST+.291*v+a
        return x,lee.FRONT+v-lee.SKEW*(x-.9)
    for start,low,high,tint in ((0.,0.,1.9,'#dab480'),(.17,1.9,3.54,'#bd8d5c')):
        shape=[point(t,u) for t,u in ((start,low),(2.94,low),(2.94,high),(start,high))]
        ax.add_patch(Polygon(shape,facecolor=tint,edgecolor=INK,lw=.95))
    X,Y=point(0.,0.)
    ax.annotate('Dry face',xy=(X,Y),xytext=(2.,8.35),size=9.1,weight='bold',color='#854316',
                  arrowprops=dict(arrowstyle='->',color='#854316',lw=1.))
    ax.scatter(4.2,4.614,color=INK,s=32,edgecolor='white',lw=.8,zorder=6)
    u,v=points()
    p=prof.sample(u+.5,v+.5)
    for j in range(4):
        ax.plot(p.x[j,0],p.y[j,0],color='#b4315f',lw=1.4)


def map_figure(src,out):
    style()
    prof=Profile(src)
    cmap=LinearSegmentedColormap.from_list('shelter',['#e8eff3','#acded5','#57b9bb','#268095','#14496f'])
    fig,axes=plt.subplots(1,2,figsize=(11.4,6.6))
    fig.subplots_adjust(left=.063,right=.881,bottom=.20,top=.795,wspace=.16)
    fig.text(.031,.93,'What the stone can shelter',size=18,weight='bold')
    fig.text(.032,.875,'Only the 21 short components change. The long waves, glass and distant water stay in place.',color=DIM,size=10.4)
    y,x=np.mgrid[.01:9.02:.025,-.99:8.02:.025]
    for ax,mode,label in zip(axes,('directional','pocket'),
               ('Follow each incoming wave','Reduce local wind ripples')):
        total=0.
        for (_,kx,ky,_),w in zip(prof.short,prof.energy):
            total+=w*np.square(gain(mode,x,y,kx,ky))
        img=ax.pcolormesh(x,y,100*(1.-np.sqrt(total)/.064),vmin=0,vmax=40,
                           cmap=cmap,shading='auto',rasterized=True)
        flight(ax,prof)
        ax.set_title(label,loc='left',size=11,weight='bold',pad=8)
        ax.set_aspect('equal')
        ax.set(xticks=np.arange(0,9,2),yticks=np.arange(0,9,2),xlabel='X across the inlet (m)',
               xlim=(-.5,7.99),ylim=(.6,8.94))
    axes[0].set_ylabel('Y towards the gate (m)')
    cb=fig.colorbar(img,cax=fig.add_axes((.904,.23,.015,.526)),ticks=[0,10,20,30,40],extend='max')
    cb.set_label('Short-wave RMS slope removed (%)',labelpad=9)
    fig.text(.043,.097,'1–4   Submerged courses      •   Tide staff',size=9.4,weight='bold')
    fig.text(.431,.097,'Rose lines mark the water crossings above the four tread tracks.',color='#98314f',size=9.3)
    fig.text(.043,.042,'World metres. Colour gives the designed slope reduction before wave interference or masking by the dock.',size=9.3,color=DIM)
    save(fig,out/'plan.png')


def phase_figure(src,out):
    style()
    data=read(src/'phases.json')['whole']['modes']
    fig,axes=plt.subplots(1,2,figsize=(11.8,5.55),gridspec_kw={'width_ratios':[1.,1.15]})
    fig.subplots_adjust(left=.074,right=.961,bottom=.24,top=.73,wspace=.26)
    fig.text(.031,.92,'Small details move farthest on the deep stair',size=17.8,weight='bold')
    fig.text(.032,.85,'Twelve ripple phases over the same moving mesh. The simulated rays do not include the sky or lighting.',color=DIM,size=10.25)
    groups=('quiet','directional','pocket')
    for ax in axes:
        ax.grid(axis='y',color=SKY,lw=.7)
        ax.set_axisbelow(True)
    x=np.arange(1,5)
    for i,k in enumerate(groups):
        seq=np.array([v['shift95'] for v in data[k]['byPhase']])*1000
        mu=seq.mean(0)
        err=np.array([mu-seq.min(0),seq.max(0)-mu])
        axes[0].bar(x+.24*(i-1),mu,width=.211,color=COLORS[k],label=NAMES[k],
                    yerr=err,error_kw=dict(ecolor=INK,elinewidth=.9,capsize=1.3,capthick=.9))
        val=np.array([v['byCourse'] for v in data[k]['byPhase']])*100
        seq=val[:,[3,7,11,15]]
        mu=seq.mean(0)
        err=np.array([mu-seq.min(0),seq.max(0)-mu])
        axes[1].bar(x+.24*(i-1),mu,width=.21,color=COLORS[k],
                   yerr=err,error_kw=dict(ecolor=INK,elinewidth=.9,capsize=1.3,capthick=.9))
    axes[0].set_title('95th percentile of displacement along Q',loc='left',size=10.8,weight='bold',pad=10)
    axes[1].set_title('Deepest course still on the same feature',loc='left',size=10.8,weight='bold',pad=10)
    axes[0].set(xticks=x,xticklabels=['1 · shallow','2','3','4 · deep'],ylabel='Millimetres in plan',ylim=(0,213))
    axes[1].set(xticks=x,xticklabels=['Stone','Riser','183 mm lip','71 mm line'],ylabel='Rays retained (%)',ylim=(0,100))
    fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',bbox_to_anchor=(.5,.07),ncol=3,frameon=False)
    fig.text(.042,.035,'Bars show phase means. Whiskers cover the sampled range. Q = Y + 1.02 (X − 0.9) in metres.',color=DIM,size=9.45)
    save(fig,out/'phase.png')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=ROOT,type=Path)
    p.add_argument('--out',default=HERE,type=Path)
    args=p.parse_args()
    map_figure(args.root,args.out)
    phase_figure(args.root,args.out)
