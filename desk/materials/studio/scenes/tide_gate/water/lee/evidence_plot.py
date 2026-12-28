"""Plot measured neighbouring gaps, one number per 18-column block."""
from pathlib import Path
import numpy as np
from plan import plt,style,COLORS,NAMES,DIM,INK,TEAL,COPPER,NAVY,SKY,BG,save
from matplotlib.colors import ListedColormap,BoundaryNorm
from optical import ROOT,HERE,read
import argparse

ORDER=('quiet','directional','pocket','bound')


def gaps(src,out):
    r=read(src/'meter.json')
    d=r['shots']
    style()
    fig,ax=plt.subplots(figsize=(11.8,4.7))
    fig.subplots_adjust(left=.174,right=.93,bottom=.30,top=.712)
    starts=r['staticStarts']
    matrix=np.array([d[k]['display']['broad']['gaps']['minGap'] for k in ORDER])
    assert matrix.shape==(4,13)
    # Twelve display codes is the chosen threshold. Use the same colours
    # throughout the figure, including for a value just above twelve.
    colour=ListedColormap(['#f1ded6','#e1e9ed','#15786f'])
    norm=BoundaryNorm([-300,0.,np.nextafter(12.,np.inf),300],colour.N)
    ax.imshow(matrix,cmap=colour,norm=norm,aspect='auto',interpolation='none')
    for s in ax.spines.values():
        s.set_visible(False)
    ax.set_xticks(np.arange(len(starts)),starts)
    ax.tick_params(length=0,pad=8)
    ax.set_yticks(range(4),[NAMES[k] for k in ORDER])
    ax.set_xticks(np.arange(-.5,len(starts),1.),minor=True)
    ax.set_yticks(np.arange(-.5,4,1.),minor=True)
    ax.tick_params(axis='both',which='minor',length=0)
    ax.grid(which='minor',color=BG,lw=2.3)
    for i,row in enumerate(matrix):
        for j,value in enumerate(row):
            ax.text(j,i,f'{value:.1f}'.replace('-','−'),ha='center',va='center',
                    size=9.8,color='white' if value>12 else '#983819' if value<0 else INK,
                    weight='bold' if value>12 else 'normal')
        ax.text(12.81,i,str(int((row>12.).sum()))+'/13',ha='left',va='center',
                size=10,weight='bold',color=INK,clip_on=False)
    ax.text(12.81,-.87,'Clear',ha='left',va='center',weight='bold',size=9.5,clip_on=False)
    ax.set_xlabel('First image column of each block',labelpad=9)
    fig.text(.029,.905,'Can all four submerged courses stay separate?',size=17.6,weight='bold')
    fig.text(.03,.81,'Each cell gives the weakest of seven signed gaps in display luma, measured on the same broad-wave masks.',color=DIM,size=10.4)
    for x,c,l in ((.034,'#f1ded6','Reversed gap'),(.226,'#e1e9ed','Up to 12 codes'),(.43,'#15786f','Over 12 codes')):
        fig.text(x,.086,'    ',bbox=dict(fc=c,ec='none',pad=2.8),size=9.1)
        fig.text(x+.029,.086,l,size=9.5)
    fig.text(.656,.086,'Classification uses the unrounded values.',color=DIM,size=9.5)
    save(fig,out/'gaps.png')


def routes(src,out):
    r=read(src/'routes.json')
    style()
    fig,axes=plt.subplots(1,2,figsize=(11.7,6.1),sharey=True)
    fig.subplots_adjust(left=.093,right=.971,bottom=.307,top=.743,wspace=.10)
    fig.text(.034,.92,'How surface reflections change the contrast of each edge',size=17.1,weight='bold')
    fig.text(.035,.849,'Each gap is the mean linear luminance of the stone minus the neighbouring return. Negative values reverse the intended edge.',size=9.75,color=DIM)
    x=np.arange(7)
    for j,(k,ax) in enumerate(zip(('quiet','bound'),axes)):
        a=r[k]['parts']
        T,G,V=[np.asarray(a[family]['mean']) for family in ('Transmission','Glossy','total')]
        ax.axhline(0,color=INK,lw=.86)
        ax.axvline(3.5,color=SKY,lw=1.2)
        ax.bar(x-.16,T,width=.31,color=TEAL,label='Transmitted')
        ax.bar(x+.16,G,width=.31,color=COPPER,label='Reflected')
        ax.scatter(x,V,marker='D',s=30,edgecolors='white',linewidth=.75,color=INK,label='Combined',zorder=4)
        loss=r[k]['explanation']['loss']
        ax.set_title(NAMES[k]+'    ·    '+str(loss)+' of 70 reversed',loc='left',size=11,weight='bold',pad=9)
        ax.set_xticks(x,[p.replace('T','').replace('F','') for p in r[k]['order']])
        ax.set_axisbelow(True)
        ax.grid(axis='y',color=SKY,lw=.7)
        for i,n in enumerate(r[k]['explanation']['lossByPair']):
            ax.text(i,-.183,str(n)+'/10',transform=ax.get_xaxis_transform(),
                    ha='center',va='center',size=9.4,color=COPPER if n else DIM,
                    weight='bold' if n else 'normal')
    axes[0].text(-.026,-.074,'Pair',transform=axes[0].transAxes,ha='right',size=9.4,color=DIM)
    axes[0].text(-.026,-.198,'Reversed',transform=axes[0].transAxes,ha='right',size=9.4,color=DIM)
    axes[0].set_ylabel('Scene-linear luminance gap')
    fig.legend(*axes[0].get_legend_handles_labels(),loc='lower center',bbox_to_anchor=(.50,.10),ncol=3,frameon=False)
    fig.text(.035,.071,'Pairs are tread / face. The first four compare each tread with its own face. The last three compare it with the face above.',color=DIM,size=9.4)
    fig.text(.035,.030,'All mean gaps are positive. Counts show how many of the ten measured sections reverse locally after reflection is included.',color=DIM,size=9.4)
    save(fig,out/'routes.png')


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root',default=ROOT,type=Path)
    p.add_argument('--out',default=HERE,type=Path)
    p.add_argument('--paths',action='store_true')
    a=p.parse_args()
    gaps(a.root,a.out)
    if a.paths:
        routes(a.root,a.out)
