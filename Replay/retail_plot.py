"""Rebuild Fig. 3 from the set A table in the paper. Python + matplotlib."""
from pathlib import Path
import re,matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import csv
from collections import Counter
base=Path('output')
(base/'figures').mkdir(exist_ok=True,parents=True)
names=['raw','adapter','rebind','source_bind']
counts=Counter((x['arm'],x['outcome']) for x in csv.DictReader(open('retail_pairs.csv')))
labels=['Proposed','Mechanical','Rebinding','Direct + bind']
N=152
def data(name):
    a,b=counts[name,'exact'],counts[name,'wrong']
    assert 0<=a<=N and 0<=b<=N-a
    return a,b,N-a-b
rows=list(map(data,names))
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','Liberation Sans','DejaVu Sans'],'pdf.fonttype':42,'svg.fonttype':'none','font.size':7,'text.color':'#202831','axes.spines.top':False,'axes.spines.right':False})
fig=plt.figure(figsize=(3.45,1.46))
ax=fig.add_axes([.242,.226,.468,.639])
ax.set(xlim=(0,N),ylim=(-.53,3.53),yticks=[],xticks=[0,38,76,114,152])
ax.spines['left'].set_visible(False)
ax.spines['bottom'].set(color='#808993',linewidth=.55)
ax.tick_params(length=2.1,width=.55,color='#808993',labelsize=6.5,pad=2)
ax.set_xlabel('Orders (n = 152)',labelpad=1.5,fontsize=6.9)
colors=['#276C95','#CA542A','#D8E1E6']
cols=[1.12,1.33,1.53]
for x,t,c in zip(cols,['Exact','Wrong','Other'],colors):
    ax.text(x,3.95,t,ha='center',va='center',transform=ax.get_yaxis_transform(),fontsize=6.5,fontweight='bold')
    ax.add_patch(Rectangle((x-.075,3.62),.15,.072,facecolor=c,transform=ax.get_yaxis_transform(),clip_on=False))
for i,(lab,values) in enumerate(zip(labels,rows)):
    y=3-i
    weight='bold' if i==2 else 'normal'
    ax.text(-.045,y,lab,ha='right',va='center',transform=ax.get_yaxis_transform(),fontweight=weight)
    left=0
    for c,v,x in zip(colors,values,cols):
        if v: ax.barh(y,v,height=.56,left=left,color=c,lw=0)
        ax.text(x,y,str(v),ha='center',va='center',transform=ax.get_yaxis_transform(),fontweight=weight)
        left+=v
fig.canvas.draw()
texts=ax.texts+ax.get_xticklabels()+[ax.xaxis.label]
boxes=[t.get_window_extent() for t in texts]
assert all(fig.bbox.contains(*b.min) and fig.bbox.contains(*b.max) for b in boxes)
assert not any(a.overlaps(b) for i,a in enumerate(boxes) for b in boxes[:i])
for ext in ['pdf','svg','png']:
    fig.savefig(base/'figures'/('retail_binding.'+ext),dpi=400)
