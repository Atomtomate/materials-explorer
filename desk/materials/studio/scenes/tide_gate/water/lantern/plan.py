"""Reproducible plan view and reach chart of the pre-render optical survey."""
import argparse
from pathlib import Path
import os
from survey import *
os.environ['MPLCONFIGDIR']=str(SCRATCH/'mpl')
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Polygon,Circle
from matplotlib.ticker import FormatStrFormatter

BG='#f8f6f0'
INK='#10283d'
QUIET='#41586c'
WHEAT='#b06417'
BLUE='#116184'
GREEN='#168279'


def style():
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.right':False,
        'axes.spines.top':False,'axes.labelcolor':INK,'xtick.color':QUIET,'ytick.color':QUIET,
        'text.color':INK,'axes.edgecolor':'#abb9bd','figure.facecolor':BG,'axes.facecolor':BG})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=SCRATCH,type=Path)
    parser.add_argument('--out',default=HERE,type=Path)
    a=parser.parse_args()
    refined=read(a.root/'refine.json')
    extra=read(a.root/'challenge.json')
    positions=extra['atEqualBudget']
    pick=refined['selected']
    style()
    fig,(left,right)=plt.subplots(1,2,figsize=(12.2,6),
                         gridspec_kw={'width_ratios':[.87,1.13]})
    fig.subplots_adjust(left=.067,right=.961,top=.771,bottom=.195,wspace=.239)
    fig.text(.028,.923,'How a small lamp can reach the lower treads',fontsize=18,weight='bold')
    fig.text(.029,.855,'Before rendering    /    12 positions, 1,440 trials, then 405 refinements on the west side',size=10,color=QUIET)
    left.set_title('Submerged landing, seen from above',loc='left',size=11,weight='bold',pad=10)
    for j in range(4):
        x1,x2=XSPAN[j]
        uv=[(x,q+SKEW*(x-.9)) for x,q in ((x1,Q[j]),(x2,Q[j]),(x2,BACK[j]),(x1,BACK[j]))]
        color=['#cde9e4','#95d2c9','#62aabd','#2b7494'][j]
        left.add_patch(Polygon(uv,facecolor=color,edgecolor=INK,lw=.9))
        x=x1+.19
        left.text(x,(Q[j]+BACK[j])/2+SKEW*(x-.9),str(j+1),ha='center',va='center',weight='bold',
                  color=INK if j<3 else 'white')
    sx,sy,sz=pick['origin']
    for angle in (45,120):
        angle=np.radians(angle)
        left.plot([sx,sx+7*np.sin(angle)],[sy,sy+7*np.cos(angle)],lw=.85,
                    ls=(0,(4,4)),color=WHEAT)
    yaw=np.radians(pick['beam'][0])
    left.annotate('',xy=(sx+1.5*np.sin(yaw),sy+1.5*np.cos(yaw)),xytext=(sx,sy),
                  arrowprops={'arrowstyle':'-|>','color':WHEAT,'lw':1.4})
    left.scatter([sx],[sy],s=56,color=WHEAT,edgecolors=BG,zorder=4)
    left.annotate('Selected',xy=(sx,sy),xytext=(.0,4.23),color=WHEAT,size=9.5,weight='bold')
    for name,label,offset in [('staff','Staff',(.2,-.18)),('eastOut','East end',(.18,-.1))]:
        x,y,_=positions[name]['origin']
        left.scatter([x],[y],s=48,edgecolors=BG,color=INK,zorder=4)
        left.text(x+offset[0],y+offset[1],label,size=9.2)
    left.set_xticks(range(6))
    left.set_yticks(range(2,9))
    left.set(xlim=(-.28,5.75),ylim=(.95,8.05),xlabel='X across the inlet (m)',ylabel='Y towards the gate (m)')
    left.set_aspect('equal',adjustable='datalim')
    right.set_title('Added direct luminance at the eye',loc='left',size=11,weight='bold',pad=10)
    right.grid(axis='y',color='#d9dfdd',lw=.7)
    right.set_axisbelow(True)
    labels=np.arange(1,5)
    items=[('Staff',positions['staff'],QUIET),('Wooden pier',positions['pile0'],'#92b9c9'),
           ('East end',positions['eastOut'],GREEN),('West end',positions['westSelected'],WHEAT)]
    for i,(name,q,colour) in enumerate(items):
        h=np.array(q['linear'][:4])
        right.bar(labels+.17*(i-1.5),h,width=.15,color=colour,label=name)
    right.set_xticks(labels,('1    Shallow','2','3','4    Deep'))
    right.set_yticks([0.,.01,.02,.03,.04])
    right.yaxis.set_major_formatter(FormatStrFormatter('%.2f'))
    right.set_ylim((0,.047))
    right.legend(ncol=2,frameon=False,loc='upper left',fontsize=9)
    right.set_ylabel('Estimated scene-linear luminance')
    right.tick_params(pad=6)
    fig.text(.029,.042,'Same peak output for every beam. Direct diffuse light only. The dashed lines mark the side limits through the hood centre.',
             color=QUIET,size=9.3)
    fig.savefig(a.out/'plan.png',dpi=150)
    plt.close(fig)


if __name__=='__main__':
    main()
