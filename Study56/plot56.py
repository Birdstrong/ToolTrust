"""Reproduce the new vector figure from the three verified summary files."""
import csv
from pathlib import Path as P
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
mpl.rcParams.update({'font.size':8,'pdf.fonttype':42,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65})
root=P(__file__).resolve().parent
def read(name):
 with open(root/(name+'.csv')) as f:return list(csv.DictReader(f))
models=['Qwen','Gemma','Llama']
a={r['model']:r for r in read('models')}
b={(r['model'],r['arm']):r for r in read('strata') if r['branch']=='live'}
c={(r['branch'],r['arm']):r for r in read('summary')}
f,panels=plt.subplots(1,3,figsize=(7.1,2.25),gridspec_kw={'width_ratios':[1,1,1.24]})
f.subplots_adjust(left=.075,right=.99,top=.83,bottom=.20,wspace=.49)
def panel(idx,names,cols,title,unit,top,ticks):
 ax=panels[idx]
 for j,(key,vals) in enumerate(cols):
    bars=ax.bar(np.arange(len(names))+(j-.5)*.395,vals,.378,label=key,color=['#b8b9b9','#6b68b8'][j])
    ax.bar_label(bars,fontsize=7,padding=1)
 ax.set(xticks=range(len(names)),xticklabels=names,ylabel=unit,ylim=(0,top),yticks=ticks)
 ax.tick_params(axis='x',labelsize=7,length=2)
 ax.legend(frameon=False,loc='upper left',fontsize=6.8,handlelength=1.05,handletextpad=.4,borderaxespad=.05,labelspacing=.25)
 ax.set_title(title,weight='bold',fontsize=8.5,pad=7)
 ax.text(-.22,1.06,'abc'[idx],transform=ax.transAxes,fontsize=10,weight='bold')
panel(0,models,[(label,[int(a[m][field]) for m in models]) for label,field in [('Primary','primary'),('All four','all4')]],'Project selection','Correct / 240',265,[0,60,120,180,240])
panel(1,models,[(label,[int(b[m,arm]['exact']) for m in models]) for label,arm in [('Fixed','first'),('Targeted','scoped')]],'Verified imports','Exact / 240',265,[0,60,120,180,240])
panel(2,['Online','Codes\nchanged','Rule\nchanged'],[(label,[int(c[k,arm]['exact']) for k in ['live','interface_off','revised_off']]) for label,arm in [('Whole entry','whole'),('Scoped','scoped')]],'Reuse under change','Exact / 720',282,[0,60,120,180,240])
for ext in ('pdf','svg','png'):
 f.savefig(root.parent/'output'/'figures'/('session56.'+ext),dpi=215,bbox_inches='tight',pad_inches=.035)
