"""Figure 6. Secondary budget analysis using the archived candidate rows."""
from pathlib import Path
import json, csv
import matplotlib as mpl
mpl.use('Agg')
import matplotlib.pyplot as plt
from replay import evaluate, shared, hand

root = Path(__file__).resolve().parent
out = root/'output'
out.mkdir(exist_ok=True)
tasks = json.loads((root/'tasks.json').read_text())
cream, blue, sand, clay, grey = '#f5e7d8','#c5c9ea','#e7cba9','#c6aa96','#949697'
styles = [('fixed','Fixed',grey,'s',':'),('target','First disputed',clay,'^','--'),
          ('edge','Greedy',blue,'o','-'),('look','Two-step',sand,'D','-.')]
data = {}
with (out/'budget.csv').open('w',newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['policy','cap','included','excluded','reads','unresolved'])
    for m,*_ in styles:
        data[m] = []
        for cap in range(7):
            yes = no = reads = 0
            for h,t,y,gold in tasks:
                if gold is None:
                    continue
                if m == 'look':
                    z,n = shared(list(map(tuple,h)),t,lambda r:hand(r,y),m,cap)
                else:
                    z,q = evaluate(h,t,y,m,cap)
                    n = len(q)
                assert z is None or z == gold
                yes += int(z is True)
                no += int(z is False)
                reads += n
            writer.writerow([m,cap,yes,no,reads,900-yes-no])
            data[m].append((yes,no,reads))
        print(m,data[m])
assert [v[2] for v in data.values()] == [(1,710,463),(33,733,442),(96,757,381),(97,757,380)]
mpl.rcParams.update({"font.family": "sans-serif", "font.sans-serif": ["DejaVu Sans"],'font.size':13.5,'pdf.fonttype':42,
                     'svg.fonttype':'none','axes.spines.top':False,'axes.spines.right':False})
fig,axs=plt.subplots(3,1,figsize=(6.85,8.53))
fig.subplots_adjust(left=.147,right=.94,top=.872,bottom=.087,hspace=.61)
for i,(ax,title) in enumerate(zip(axs,['Eligible papers selected / 142','Ineligible papers still unresolved / 758','Total field reads across 900 requests'])):
    ax.axvspan(1.82,2.18,color=cream,lw=0)
    for m,label,color,marker,ls in styles:
        ax.plot(range(7),[758-v[i] if i==1 else v[i] for v in data[m]],color=color,lw=2.9,ls=ls,marker=marker,
                markeredgecolor='black',markeredgewidth=.85,ms=6 if m=='look' else 9,label=label)
    ax.set_xlim(-.16,6.16)
    ax.set_xticks(range(7))
    ax.set_title(title,loc='left',fontsize=14.4,weight='bold',pad=9)
    ax.text(-.15,1.06,'abc'[i],transform=ax.transAxes,fontweight='bold',fontsize=18)
    ax.grid(axis='y',color=grey,alpha=.28,lw=.7)
    ax.set_axisbelow(True)
    ax.tick_params(length=3,pad=5)
    if i==0:ax.set_yticks([0,35,70,105,142])
    if i==1:
        ax.set_yticks([0,35,70,105])
        ax.set_ylim(-5,111)
    if i==0:
        ax.text(.02,.78,'97 vs 96 at 2 reads',transform=ax.transAxes,fontsize=12,weight='bold')
    if i in (1,2):
        ax.text(.97,.85 if i==1 else .13,'Two-step vs greedy at 2 reads:  '+('0 difference' if i==1 else '380 vs 381'),transform=ax.transAxes,ha='right',va='center',fontsize=11.6,weight='bold',color='#383838')
    if i==2:ax.set_xlabel('Maximum field reads per active request')
fig.legend(*axs[0].get_legend_handles_labels(),loc='upper center',frameon=False,ncol=4,
           fontsize=12.3,columnspacing=.9,handletextpad=.35,handlelength=1.7)
import os,sys
if os.getenv('NATURE_QA'):
    sys.path.insert(0,os.environ['NATURE_QA'])
    from audit_panel_alignment import require_matplotlib_panel_alignment
    fig.canvas.draw()
    require_matplotlib_panel_alignment(fig,json_out=root/'output'/'figure.layout.json')
fig.savefig(out/'pmresult.svg')
fig.savefig(out/'pmresult.pdf')
fig.savefig(out/'pmresult.png',dpi=400)

