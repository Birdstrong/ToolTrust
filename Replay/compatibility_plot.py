import csv, numpy as np, matplotlib.pyplot as plt
from pathlib import Path
from collections import Counter
Path('output/figures').mkdir(exist_ok=True,parents=True)
d=list(csv.DictReader(open('compatibility.csv')))
assert len(set((r['plan'],r['env']) for r in d))==len(d)==258
v=np.zeros((3,86,3),dtype=int)
for r in d:
 for i,k in enumerate(['unique','raw','C2']):v[i,int(r['plan']),int(r['env'])]=r[k]!=''
assert (np.diff(v,axis=0)>=0).all()
assert list(v.sum((1,2)))==[126,178,254]
gain=v[2]-v[1];assert sum(gain.any(1))==29
n=np.bincount(gain.sum(1),minlength=4)
print('gains by plan',n,'by snapshot',gain.sum(0),'per rule',v.sum(1))
plt.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','Liberation Sans','DejaVu Sans'],'font.size':8,'pdf.fonttype':42,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False})
fig,(a,b)=plt.subplots(1,2,figsize=(6.95,2.45),gridspec_kw={'width_ratios':[1.47,1]})
fig.subplots_adjust(left=.07,right=.98,bottom=.22,top=.72,wspace=.35)
for i,(c,label) in enumerate(zip(['#979697','#4c96c6','#6b68b8'],['Unique profile','Raw agreement','Effect agreement'])):
 bars=a.bar(np.arange(3)+.26*(i-1),v[i].sum(0),width=.24,color=c,label=label)
 a.bar_label(bars,padding=2,fontsize=8)
a.set(xticks=range(3),xticklabels=['A','B','C'],xlabel='Active snapshot',ylim=(0,100),ylabel='Resolved plans (of 86)',yticks=[0,20,40,60,80])
a.set_title('a   Same observations, different criteria',loc='left',fontsize=9,fontweight='bold')
bars=b.bar(range(4),n,color=['#b7b7b7']+['#6b68b8']*3,width=.65)
b.bar_label(bars,padding=2)
b.set(xticks=range(4),xlabel='Additional verdicts per plan',ylabel='Plans',ylim=(0,69),yticks=[0,20,40,60])
b.set_title('b   Effect versus raw agreement',loc='left',fontsize=9,fontweight='bold')
fig.legend(ncol=3,loc='upper center',frameon=False)
for ex in ['pdf','png','svg']:fig.savefig('output/figures/effect_plans.'+ex,dpi=360)

