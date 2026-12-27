import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
import numpy as np,csv,json
from pathlib import Path as P
mpl.rcParams.update({'font.size':8,'pdf.fonttype':42,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65})
f,ax=plt.subplots(1,3,figsize=(7.05,2.15),gridspec_kw={'width_ratios':[1.2,1,1.28]})
f.subplots_adjust(wspace=.41)
rows=list(csv.DictReader(open(P(__file__).with_name('plot_arms.csv'))))
for a,j,labels,keys in [(ax[0],0,['Brotli','Zstd','LZ4'],['brotli','zstd','lz4']),(ax[2],2,['Qwen','Gemma','Phi','Llama'],['Qwen','Gemma','Phi','Llama'])]:
 for k,rule in enumerate(('fixed','target')):
  v=[sum(r['policy']==rule and r['status']=='exact' and (r['model']=='Host' and r['tool']==key if j==0 else r['model']==key) for r in rows) for key in keys]
  bars=a.bar(np.arange(len(v))+(k-.5)*.38,v,.37,label=['Fixed first','Targeted'][k],color=['#b8b9b9','#6b68b8'][k])
  a.bar_label(bars,fontsize=7,padding=1)
 a.set(xticks=range(len(v)),xticklabels=labels,ylim=(0,88 if j==0 else 132),yticks=[0,20,40,60] if j==0 else [0,30,60,90],ylabel='Correct / '+('60' if j==0 else '180'))
 a.tick_params(axis='x',labelsize=7)
 a.legend(frameon=False,fontsize=6.8,loc='upper left',handlelength=1.1,borderaxespad=.1)
a=ax[1]
from itertools import product
costs=[0,0,0]
for x in json.loads(P(__file__).with_name("placement.json").read_bytes()):
    costs[0]+=2
    for k in (1,2):
        pool=list(product(*x["mat"]))
        steps=0
        while True:
            votes={tuple(3*v<=s for v,s in zip(r,x["sizes"])) for r in pool}
            if len(votes)==1: break
            j=steps if k==1 else next(j for j in range(2) if len({r[j] for r in votes})>1)
            steps+=1
            pool=[r for r in pool if r[j]==x["obs"][j]]
            costs[k]+=1
assert costs==[360,150,110],costs
bars=a.bar([0,1,2],costs,.62,color=['#f3f3f3','#b8b9b9','#6b68b8'],edgecolor='#555555',linewidth=.45);a.bar_label(bars,padding=1,fontsize=8)
a.set(xticks=[0,1,2],xticklabels=['Full','Fixed','Targeted'],ylim=(0,420),yticks=[0,120,240,360],ylabel='Size observations')
a.tick_params(axis='x',labelsize=7)
for a,title,letter in zip(ax,['Host only','All 180 correct','Model proposals'],'abc'):
 a.set_title(title,weight='bold',fontsize=8.7,pad=8)
 a.text(-.17,1.07,letter,transform=a.transAxes,fontsize=10,weight='bold')
out=P(__file__).resolve().parent/'output'
out.mkdir(exist_ok=True)
for ext in ['pdf','svg','png']:f.savefig(out/('placement2.'+ext),bbox_inches='tight',dpi=300)
