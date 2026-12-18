"""Regenerate the paired panels in Figure 1 after running the analysis."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import FormatStrFormatter
out=Path(__file__).resolve().parent/'Results'
z=pd.read_csv(out/'Country comparisons.csv').set_index('geo')
plt.rcParams.update({'font.size':9.5,'font.family':'DejaVu Sans','axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.spines.bottom':False,'axes.labelcolor':'#22292e','text.color':'#1f3039','xtick.color':'#313c41','ytick.color':'#313c41','axes.unicode_minus':True,'pdf.fonttype':42})
fig,ax=plt.subplots(1,2,figsize=(7.15,2.94))
fig.subplots_adjust(left=.063,right=.987,bottom=.215,top=.83,wspace=.29)
x=10*z.D
for j,(label,dep,limits,ticks,callouts) in enumerate([
    ('A   Change in gap (pp)','deltaG',(-3.1,16.1),[0,5,10,15],{'SE':(-2,7),'FI':(-9,-5),'EL':(11,3),'PT':(-12,0)}),
    ('B   Change in ratio','deltaR',(-.177,.357),[-.1,0,.1,.2,.3],{'EL':(12,-1),'SE':(0,-10),'IE':(12,0),'FI':(-12,0)})]):
    a=ax[j];y=z[dep]
    a.set_title(label,loc='left',pad=10,fontsize=10.5,weight='bold')
    a.set_xlim(34,92);a.set_ylim(*limits);a.set_yticks(ticks);a.set_xticks([40,50,60,70,80,90])
    a.tick_params(length=0,pad=4,labelsize=9.3)
    if j:a.yaxis.set_major_formatter(FormatStrFormatter('%.1f'))
    a.grid(axis='y',lw=.5,color='#dce2e4',zorder=-4)
    a.axhline(0,lw=.9,color='#70828b',zorder=1,ls=(0,(3,2)))
    m,b=np.polyfit(x,y,1);xs=np.array([x.min(),x.max()])
    a.plot(xs,xs*m+b,c='#182d43',lw=1.35,zorder=2)
    a.scatter(x,y,marker='o',s=27,facecolors='#07777b',edgecolors='white',lw=.6,zorder=3)
    for k,off in callouts.items():
        a.annotate(k,(x.loc[k],y.loc[k]),xytext=off,textcoords='offset points',fontsize=8.3,ha='center',va='center',color='#162936')
    a.set_xlabel('Digital readiness in 2022 (%)',labelpad=6,fontsize=9.6)
fig.savefig(out/'Readiness and disparities.png',dpi=450)
fig.savefig(out/'Readiness and disparities.pdf',metadata={'Author':'Andisile Best','Title':'Digital readiness and changes in AI adoption disparities','Creator':'Andisile Best'})
