"""Fig. 5. New admissions and wrong-destination exposure. Use root reproduce.py first."""
from pathlib import Path
import sys,os
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Study67'))
from figures67 import read,blue,violet,grey,plt,np,out
import matplotlib as mpl
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['DejaVu Sans','Arial'],
                     'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none'})
p=read('60/format_by_model')
cli=read('71/summary')
def pair(pm,arm):
    data=([x for x in p if x['fmt']=='structured' and x['arm']==arm] if pm else
          [x for x in cli if x['scenario']=='model_all' and x['policy']==arm and x['revoked']=='0'])
    return np.array([sum(int(x[k]) for x in data) for k in (('exact' if pm else 'safe'),'wrong','n')])
studies=[np.stack([pair(True,a) for a in ('fixed','minimal')]), np.stack([pair(False,a) for a in ('fixed_open','exact_open')])]
gain=np.array([(b-a)[:2] for a,b in studies])
assert gain.tolist()==[[38,19],[66,42]]
f,axes=plt.subplots(1,3,figsize=(7.12,2.35))
for ax,title in zip(axes,['a   Added writes','b   PaperMind (%)','c   sqlite-utils (%)']):
    ax.set_title(title,loc='left',weight='bold',size=8.7,pad=7)
    ax.tick_params(labelsize=8)
f.subplots_adjust(bottom=.22,top=.72,wspace=.40)
x=np.arange(2)
for i,(col,key) in enumerate([(blue,'Intended'),(violet,'Wrong target')]):
    bars=axes[0].bar(x+(i-.5)*.36,gain[:,i],.33,color=col,label=key)
    axes[0].bar_label(bars,padding=2,fontsize=8.5,weight='bold')
axes[0].set(xticks=x,xticklabels=['PaperMind','sqlite-utils'],xlim=(-.57,1.57),ylim=(0,80),yticks=[0,20,40,60,80])
for i,(ax,data) in enumerate(zip(axes[1:],studies)):
    for j,(color,label) in enumerate([(grey,'Among writes'),(violet,'Per request')]):
        rate=100*data[:,1]/(data[:,2] if j else data[:,:2].sum(1))
        ax.plot(x,rate,marker='o' if j else 's',color=color,lw=1.7,ms=4)
        ax.tick_params(axis='x',labelsize=7.7)
        for xx,y in enumerate(rate):
            ax.text(xx,y+(.95 if not j else -1.15),f'{y:.1f}',ha='center',va='bottom' if not j else 'top',fontsize=8.1)
        ax.text(.5 if not j else .61,39.6 if not j else 15.3,label,ha='center',color='#555555' if not j else violet,size=8.1)
    ax.set(xticks=x,xticklabels=['Fixed order','Targeted'] if i==0 else ['Commit order','Exact plan'],xlim=(-.38,1.35),ylim=(14,42),yticks=[15,20,25,30,35,40])
h,l=axes[0].get_legend_handles_labels()
f.legend(h,l,ncol=2,loc='upper center',frameon=False,fontsize=8.3,bbox_to_anchor=(.505,1.02))
f.canvas.draw()
assert np.ptp([a.get_position().height for a in axes])<1e-6
if os.getenv('TT_ALIGNMENT'):
    from audit_panel_alignment import require_matplotlib_panel_alignment
    require_matplotlib_panel_alignment(f,json_out=os.environ['TT_ALIGNMENT'])
f.savefig(out/'risk72.pdf')
f.savefig(out/'risk72.svg')
f.savefig(out/'risk72.png',dpi=600)
plt.close(f)

