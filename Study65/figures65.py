"""Two-view feasibility and destination controls. Retain the original figure styling."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Study61'))
from figures61 import *
def budgets65():
    f,axes=panels('caps',['Original (261)','Fresh (360)','Additional imports'],2.64)
    src=read('65/caps')
    for ax,cohort,marker,col,ls in zip(axes,['dev','fresh'],['s','D'],[grey,violet],['--','-']):
        ds=[r for r in src if r['set']==cohort]
        def vals(a):return np.array([int(r[a]) for r in ds])
        x=vals('budget')
        for a,lab,c,m,style in [('greedy','Greedy',grey,'s',':'),('multi_start','Multi-start',blue,'o','--'),('fast','ToolTrust',violet,'D','-')]:
            ax.plot(x,vals(a)*100/vals('n'),color=c,label=lab,marker=m,ls=style,markevery=2,lw=1.38,ms=5 if m=='o' else 3.3,mfc='white' if m=='o' else c,mew=.85)
        ax.set(xticks=[0,4,8,12,16,20,24],yticks=[0,25,50,75,100],ylim=(-3,106),xlabel='Page budget',ylabel='Feasible (%)')
        delta=vals('fast')-vals('multi_start')
        axes[2].plot(x,delta,color=col,marker=marker,ls=ls,lw=1.2,ms=4.2 if marker=='s' else 2.9,mfc='white' if marker=='s' else col,label='Original' if cohort=='dev' else 'Fresh')
    ax=axes[2]
    ax.set(xlim=(9.6,23.4),xticks=[10,13,16,19,22],ylim=(-.35,10.4),yticks=[0,2,4,6,8],ylabel='Gain over multi-start',xlabel='Page budget')
    ax.legend(fontsize=7,frameon=False,loc='upper left',handlelength=1.55,borderpad=0,labelspacing=.25)
    ax.text(16.25,8.65,'+8',weight='bold',fontsize=7.8)
    for ax in axes:ax.axvspan(15.55,16.45,color=peach,lw=0,zorder=0)
    save(f,'budgets65',n=3)
def models65():
    f,axes=panels('intent',['Correct imports','Misplaced receipts','Card reversal'],2.58)
    models=['Qwen','Gemma','Llama']
    src={(r['model'],r['arm']):r for r in read('60/format_by_model') if r['fmt']=='structured'}
    for ax,metric in zip(axes,['exact','wrong']):
        bars(ax,models,[(label,[int(src[m,arm][metric]) for m in models]) for label,arm in [('Fixed order','fixed'),('ToolTrust','tooltrust')]],'Proposals / 96',100,[0,24,48,72,96],[grey,violet])
    src={r['model']:r for r in read('64/position')}
    bars(axes[2],[m+'\n(n = '+src[m]['both']+')' for m in models],[(label,[int(src[m][a]) for m in models]) for label,a in [('First twice','first_twice'),('Same project','stable')]],'Paired choices',100,[0,24,48,72,96],[blue,peach])
    for ax,x in [(axes[0],.38),(axes[2],.857)]:
        f.legend(*ax.get_legend_handles_labels(),ncol=2,loc='upper center',bbox_to_anchor=(x,1.0),handlelength=1.2,handletextpad=.45,columnspacing=1.25,fontsize=7.55,frameon=False)
    for art in axes[0].containers:art.set_label('_nolegend_')
    save(f,'models65')
if __name__=='__main__':budgets65();models65()
