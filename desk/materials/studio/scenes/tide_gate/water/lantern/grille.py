"""Front view of the measured grille and the source-to-stair visibility check."""
from pathlib import Path
import argparse
import numpy as np
from survey import HERE,SCRATCH,read
from plan import plt,style,BG,INK,BLUE,WHEAT,GREEN,QUIET,Polygon


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root',default=SCRATCH,type=Path)
    parser.add_argument('--out',default=HERE,type=Path)
    a=parser.parse_args()
    data=read(a.root/'louvres.json')
    clear=read(a.root/'visor'/'day-check.json')['exposed']
    broad=clear['broad']
    actual=clear['grille']
    points=sum(clear['accepted'])
    assert 36*points==clear['retainedRays']
    style()
    fig,(left,right)=plt.subplots(1,2,figsize=(12,5.55),gridspec_kw={'width_ratios':[1.17,1.]})
    fig.subplots_adjust(left=.077,right=.962,top=.76,bottom=.215,wspace=.31)
    fig.text(.028,.915,'How the grille shields the indigo returns',weight='bold',size=17)
    fig.text(.028,.848,f'Direct paths only    /    36 origins × {points} exposed points on four treads and four vertical faces',size=10,color=QUIET)
    l,r,b,t=data['sides']
    xx=np.array([l,r])
    top,slope,centre,k,w=data['accepted']['profile']
    low,high,rise=data['slot']['selected']['profile']
    left.set_title('Flared opening, viewed along the beam',loc='left',size=11,weight='bold',pad=19)
    left.fill_between(xx,b,t,color='#cadfe8')
    left.fill_between(xx,high+rise*xx,t,color=INK)
    left.fill_between(xx,top+slope*xx,low+rise*xx,color=INK)
    left.fill_between(xx,centre+k*xx-w*.5,centre+k*xx+w*.5,color=INK)
    rim=[(l,b),(l,t),(r,t),(r,b)]
    left.add_patch(Polygon(rim,closed=True,facecolor='none',edgecolor=WHEAT,linewidth=3))
    left.text(12.,-10.83,'6 mm opening',fontsize=8.5,color=INK,ha='center',va='center',rotation=np.rad2deg(np.arctan(rise)))
    left.text(12.,-41.8,'14 mm blade',fontsize=9.4,color=BG,ha='center',va='center',rotation=np.rad2deg(np.arctan(k)))
    left.set_xlim(l-8,r+8)
    left.set_ylim(b-10,t+10)
    left.set_aspect('equal')
    left.spines['bottom'].set_visible(False)
    left.spines['left'].set_visible(False)
    left.set_xlabel('Horizontal distance from axis (mm)')
    left.set_ylabel('Height (mm)')
    left.set_xticks([-80,-40,0,40,80])
    left.set_yticks([-60,-40,-20,0])
    left.annotate('200.7 mm across',xy=(.5,1.015),xycoords='axes fraction',ha='center',color=QUIET,fontsize=9.1)
    right.set_title('Paths clear of every mesh (%)',loc='left',size=11,weight='bold',pad=17)
    yy=np.array([8,7,6,5,3.8,2.8,1.8,.8])
    right.set_axisbelow(True)
    right.grid(axis='x',color='#d9dfdd',lw=.7)
    for i,(name,record,col) in enumerate([('Open hood',broad,'#98b7c8'),('Grille',actual,GREEN)]):
        h=np.array(record['clearShare'])*100
        right.barh(yy+(.165 if not i else -.165),h,height=.30,color=col,label=name)
    right.legend(ncol=2,frameon=False,loc='lower right',bbox_to_anchor=(1.,-.24),fontsize=9)
    right.spines['left'].set_visible(False)
    right.text(1.6,yy[0],'0%   •   The cobalt rim stops the open beam',color=QUIET,fontsize=8.7,va='center')
    right.set_yticks(yy,['Tread '+str(k) for k in (1,2,3,4)]+['Face '+str(k) for k in (1,2,3,4)])
    right.tick_params(axis='y',length=0,pad=7)
    right.set_xlim(0,100)
    right.set_ylim(.25,8.5)
    right.set_xticks([0,25,50,75,100])
    fig.text(.028,.052,'The bars count each path equally. The night pair includes the effects of incidence angle, attenuation and scattering.',
             fontsize=9.1,color=QUIET)
    fig.savefig(a.out/'grille.png',dpi=150)
    plt.close(fig)


if __name__=='__main__':
    main()
