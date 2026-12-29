"""Study67 builds the three quantitative figures from reproducible CSV files."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Study61'))
from figures61 import *
def make(titles,h=2.24):
 f,axes=plt.subplots(1,3,figsize=(7.12,h))
 f.subplots_adjust(left=.071,right=.985,bottom=.232,top=.716,wspace=.39)
 for i,ax in enumerate(axes):
    ax.set_title('abc'[i]+'   '+titles[i],loc='left',weight='bold',size=8.7,pad=7)
    ax.tick_params(labelsize=8)
 return f,axes
def finish(f,title):
 h,l=f.axes[0].get_legend_handles_labels()
 f.legend(h,l,ncol=len(l),loc='upper center',frameon=False,fontsize=8.3,bbox_to_anchor=(.505,1.02))
 f.savefig(out/(title+'.pdf'));f.savefig(out/(title+'.svg'));f.savefig(out/(title+'.png'),dpi=300)
 plt.close(f)
def reuse():
 f,ax=make(['Source online','Source offline','Offline + new codes'],2.04)
 r={(x['arm'],x['event']):int(x['exact']) for x in read('61/reuse')}
 for j,e in enumerate(['stable','offline','binding_offline']):
    a=ax[j]
    for i,(key,lab,c) in enumerate(zip(['direct','version','tooltrust'],['Direct lookup','Whole entry','ToolTrust / field cache'],[grey,blue,violet])):
        n=r[key,e]
        a.bar(i,n,color=c,width=.6,label=lab)
        a.text(i,n+6,str(n),ha='center',fontsize=8.4)
    a.set(xticks=[0,1,2],xticklabels=['Direct','Whole','Scoped'],ylim=(0,220),yticks=[0,96,192],xlim=(-.55,2.55))
 ax[0].set_ylabel('Exact imports')
 finish(f,'reuse67')
def budget():
 f,axes=make(['Original (261)','Fresh (360)','Gain over multi-start'],2.5)
 for j,key in enumerate(['dev','fresh']):
    ds=[r for r in read('65/caps') if r['set']==key]
    def val(name):return np.array([int(r[name]) for r in ds])
    x=val('budget');a=axes[j];b=axes[2]
    assert (val('fast')==val('leaf')).all()
    for arm,name,c,m,ls in [('greedy','Greedy',grey,'s',':'),('multi_start','Multi-start',blue,'o','--')]:
        y=val('fast')-val(arm)
        a.plot(x,y,color=c,marker=m,ls=ls,lw=1.45,ms=3.1,label=name)
    a.plot(x,val('fast')-val('leaf'),lw=1.6,color=violet,label='Leaf')
    a.set(yticks=[0,10,20,30,40,50],ylim=(-2,53))
    b.plot(x,val('fast')-val('multi_start'),lw=1.4,ls=['--','-'][j],color=[grey,violet][j],marker=['s','D'][j],ms=[4.6,2.7][j],mfc=['white',violet][j],label=['Original','Fresh'][j])
 for a in axes:
    a.axvspan(15.6,16.4,color=peach,zorder=-2)
    a.set(xticks=[0,6,12,16,20,24],xlabel='Page budget',xlim=(-.5,24.5))
 b.set(ylim=(-.6,11),yticks=[0,4,8]);b.legend(loc='upper right',ncol=2,columnspacing=.6,handlelength=1.1,fontsize=7.9,frameon=False,borderaxespad=.1)
 axes[0].set_ylabel('Additional decisions')
 finish(f,'budget67')
def risk():
 f,axes=make(['New receipts','By model','Misplaced (%)'],2.37)
 d={(r['model'],r['arm']):r for r in read('60/format_by_model') if r['fmt']=='structured'}
 def values(arm,col):return np.array([int(d[m,arm][col]) for m in ['Qwen','Gemma','Llama']])
 good,bad=[values('minimal',k)-values('fixed',k) for k in ('exact','wrong')]
 assert good.sum()==38 and bad.sum()==19 and sum(values('minimal','empty_wrong')-values('fixed','empty_wrong'))==6
 for a,xx,yy,lab in [(axes[0],[sum(good)],[sum(bad)],['All models']),(axes[1],good,bad,['Qwen','Gemma','Llama'])]:
    x=np.arange(len(xx))
    for i,(ys,c,label) in enumerate([(xx,blue,'Intended project'),(yy,violet,'Wrong project')]):
        bar=a.bar(x+i*.35-.175,ys,.325,color=c,label=label)
        a.bar_label(bar,padding=2,fontsize=8.6,weight='bold')
    a.set(xticks=x,xticklabels=lab,ylim=(0,46 if len(xx)==1 else 24),yticks=[0,20,40] if len(xx)==1 else [0,10,20],xlim=(-.64,len(xx)-.36))
 a=axes[2]
 for j,(color,lab) in enumerate([(violet,'All proposals'),(grey,'Receipts')]):
    ys=[]
    for arm in ['fixed','minimal']:
        n=sum(values(arm,'wrong'));ys.append(100*n/(288 if not j else n+sum(values(arm,'exact'))))
    a.plot([0,1],ys,marker=['o','s'][j],color=color,lw=1.6)
    for x,y in enumerate(ys):a.text(x,y+(1.1 if j else -2.8),f'{y:.1f}',ha='center',fontsize=8)
    a.text(.5,38.2 if j else 20.3,lab,ha='center',fontsize=8.2,color=color if not j else '#555555')
 a.set(xticks=[0,1],xticklabels=['Fixed','Targeted'],xlim=(-.26,1.26),ylim=(18.6,41.6),yticks=[20,30,40])
 finish(f,'risk67')
if __name__=='__main__':reuse();budget();risk()

