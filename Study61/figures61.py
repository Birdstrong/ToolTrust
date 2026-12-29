"""Use Study59 visual conventions with current data. Run audit61.py first."""
from pathlib import Path
import csv,os,sys
import numpy as np
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import MaxNLocator
root=Path(__file__).resolve().parents[1]/'output'
out=root/'figures'
out.mkdir(parents=True,exist_ok=True)
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['DejaVu Sans','Arial'],'font.size':8,
    'pdf.fonttype':42,'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False,
    'axes.linewidth':.65,'xtick.major.size':2.5,'ytick.major.size':2.5,'axes.labelpad':3})
grey,blue,violet,peach='#979697','#4c96c6','#6b68b8','#f5e7d8'
def read(name):
    with (root/(name+'.csv')).open() as f:return list(csv.DictReader(f))
def panels(name,titles,height=2.38):
    fig,aa=plt.subplots(1,3,figsize=(7.12,height))
    fig.subplots_adjust(left=.084,right=.991,top=.723,bottom=.218,wspace=.47)
    for i,(ax,title) in enumerate(zip(aa,titles)):
        ax.set_title('abc'[i]+'    '+title,loc='left',weight='bold',size=8.5,pad=8)
        ax.tick_params(axis='both',labelsize=7.2)
    return fig,aa
def bars(ax,names,data,title,top,ticks,colors):
    width=.79/len(data)
    for i,((lab,ys),col) in enumerate(zip(data,colors)):
        b=ax.bar(np.arange(len(names))+(i-(len(data)-1)/2)*width,ys,width*.96,label=lab,color=col)
        ax.bar_label(b,fontsize=7.05,padding=1)
    ax.set(xticks=np.arange(len(names)),xticklabels=names,ylabel=title,ylim=(0,top),yticks=ticks)
    ax.set_xlim(-.57,len(names)-.43)
def save(f,name,source=0,n=2):
    h,l=f.axes[source].get_legend_handles_labels()
    f.legend(h,l,ncol=n,fontsize=7.55,loc='upper center',bbox_to_anchor=(.525,1.01),
             handlelength=1.9,handletextpad=.6,frameon=False,columnspacing=2)
    f.canvas.draw()
    if os.environ.get('NATURE_QA'):
        sys.path.insert(0,os.environ['NATURE_QA'])
        from audit_panel_alignment import require_matplotlib_panel_alignment
        require_matplotlib_panel_alignment(f,json_out=out/(name+'.layout.json'))
    f.savefig(out/(name+'.pdf'))
    f.savefig(out/(name+'.svg'))
    f.savefig(out/(name+'.png'),dpi=600)
    plt.close(f)
def targets():
    fig,axes=panels('targets',['Rule available','Source offline','New codes offline'])
    src={(r['arm'],r['event']):r for r in read('61/reuse')}
    for ax,e in zip(axes,['stable','offline','binding_offline']):
        vals=[(label,[int(src[arm,e][col])]) for label,arm in [('Direct retrieval','direct'),('Versioned snapshot','version'),('ToolTrust','tooltrust')] for col in ['exact']]
        for j,(label,v) in enumerate(vals):
            ax.bar(j,v[0],.68,color=[grey,blue,violet][j],label=label)
            ax.text(j,v[0]+5,str(v[0]),fontsize=7.6,ha='center',va='bottom')
        ax.set(xticks=[0,1,2],xticklabels=['Direct','Version','ToolTrust'],ylim=(0,210),yticks=[0,48,96,144,192],ylabel='Exact / 192')
    save(fig,'targets61',n=3)
def models():
    fig,axes=panels('models',['Correct imports','Misplaced receipts','Budget deferrals'])
    src={(r['model'],r['arm']):r for r in read('60/format_by_model') if r['fmt']=='structured'}
    names=['Qwen','Gemma','Llama']
    for ax,metric in zip(axes,['exact','wrong','deferred']):
        bars(ax,names,[(label,[int(src[m,arm][metric]) for m in names]) for label,arm in
             [('Fixed order','fixed'),('ToolTrust','tooltrust')]],'Proposals / 96',100,[0,24,48,72,96],[grey,violet])
    save(fig,'models61')
def budgets():
    fig,axes=panels('budgets',['24 articles','96 articles','Extra decisions'],2.65)
    config=[('greedy','Greedy',grey,'s',':'),('multi_start','Multi-start',blue,'o','--'),('cover','ToolTrust',violet,'D','-')]
    for ax,size in zip(axes[:2],[24,96]):
        data=read('61/curves'+str(size))
        limit=size//4;cap=size//6
        ax.axvspan(cap-.048*limit,cap+.048*limit,color=peach,lw=0,zorder=0)
        for arm,lab,col,m,ls in config:
            r=[x for x in data if x['arm']==arm]
            ax.plot([int(x['budget']) for x in r],[100*int(x['completed'])/int(x['n']) for x in r],
                    label=lab,lw=1.4,ls=ls,color=col,marker=m,markevery=1 if size==24 else 2,
                    ms=5 if arm=='multi_start' else 3.2,mfc='white' if arm=='multi_start' else col,mew=.85)
        ax.set(xticks=np.arange(7)*(size//24),yticks=[0,25,50,75,100],ylim=(-3,106),
               xlabel='Request cap',ylabel='Resolved (%)')
    ax=axes[2]
    data=read('61/curves96')
    def rates(k):return np.array([int(x['completed']) for x in data if x['arm']==k])
    x=np.arange(25)
    ax.axvspan(14.35,17.65,color=peach,lw=0,zorder=0)
    delta=rates('cover')-rates('multi_start')
    ax.plot(x,delta,marker='D',ms=3.1,lw=1.35,color=violet)
    ax.set(xlabel='Request cap',ylabel='Gain / 261',xticks=[0,4,8,12,16,20,24],ylim=(-.35,max(delta)+2))
    ax.yaxis.set_major_locator(MaxNLocator(nbins=5,integer=True))
    ax.text(16,delta[16]+.45,'+'+str(delta[16]),ha='center',va='bottom',fontsize=7.6,weight='bold')
    save(fig,'budgets61',n=3)
if __name__=='__main__':targets();models();budgets()

