"""Figure 6. Shared rows, two distinct matched comparisons. Python and Matplotlib."""
import csv,os,sys
from pathlib import Path
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle
from matplotlib.lines import Line2D
base=Path(__file__).resolve().parent
def read(path,keep=lambda r: True):
    with path.open(encoding='utf-8-sig',newline='') as f:
        return {(x['model'],x['format'],int(x['k'])):x for x in csv.DictReader(f) if keep(x)}
data=read(base/'out/pairs.csv')
rename=read(base.parent/'Study87/out/rename.csv',lambda r:r['subset']=='all')
assert data.keys()==rename.keys() and len(data)==18
ink='#202025';cream,coral,gray,purple,amber='#fcead6','#d98476','#b8b9b9','#8c2cb7','#f9ac62'
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','Liberation Sans','DejaVu Sans'],'font.size':8.3,
 'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'tt88',
 'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,
 'axes.linewidth':.6,'xtick.major.size':2.5,'xtick.major.width':.6,'xtick.major.pad':2.2,'axes.labelpad':2.3,
 'legend.frameon':False,'text.color':ink,'xtick.color':ink,'axes.labelcolor':ink})
fig,(a,b,c)=plt.subplots(1,3,figsize=(7.08,2.22),gridspec_kw={'width_ratios':[1,1,1]})
fig.subplots_adjust(left=.194,right=.988,top=.758,bottom=.207,wspace=.17)
rows=[(name,f) for name in ('qwen4','qwen8','gemma12') for f in ['text','call']]
models={'qwen4':'Qwen3-4B','qwen8':'Qwen3-8B','gemma12':'Gemma 3-12B'}
for i,(ax,title) in enumerate(zip((a,b,c),['Additional writes','Added risk','New names, 8 queues'])):
    ax.set_ylim(5.5,-.5)
    ax.set_yticks([])
    ax.text(-.035,1.31,'abc'[i],fontsize=10.4,fontweight='bold',transform=ax.transAxes,ha='right',va='center')
    ax.text(.5,1.31,title,fontsize=9.1,fontweight='bold',transform=ax.transAxes,ha='center',va='center')
    if ax!=a:
        for y in (1.5,3.5):ax.axhline(y,color=gray,alpha=.6,lw=.56,zorder=0)
a.set_xlim(-.5,5.68)
a.spines['bottom'].set_visible(False)
a.set_xticks([0,1,2,3.18,4.18,5.18],['2','4','8']*2)
a.tick_params(length=0,pad=5)
a.set_xlabel('Queues per menu')
for x,col,title in [(1,purple,'Correct'),(4.18,amber,'Wrong')]:
    a.text(x,1.135,title,transform=a.get_xaxis_transform(),ha='center',va='center',weight='bold',size=8.1)
    a.plot([x-1.41,x+1.41],[1.035]*2,transform=a.get_xaxis_transform(),color=col,lw=1.9,clip_on=False)
for j,(m,t) in enumerate(rows):
    if j%2==0:
        a.text(-.264,j+.5,models[m],transform=a.get_yaxis_transform(),weight='bold',ha='right',va='center',size=8)
    a.text(-.037,j,'Letter' if t=='text' else 'JSON',transform=a.get_yaxis_transform(),ha='right',va='center',size=7.9)
    for h,k in enumerate((2,4,8)):
        r=data[m,t,k]
        for x,field,col in [(h,'added_ok',purple),(h+3.18,'added_wrong',amber)]:
            y=int(r[field])
            a.add_patch(Rectangle((x-.477,j-.46),.954,.92,facecolor=col,alpha=.06+.53*y/90,lw=0))
            a.text(x,j,str(y),ha='center',va='center',size=8)
        color,mark=[(gray,'s'),(coral,'^'),(purple,'o')][h]
        y=j+(h-1)*.264
        b.plot([float(r['wrong_lo']),float(r['wrong_hi'])],[y,y],lw=1.05,color=color,solid_capstyle='round')
        b.scatter(float(r['wrong_pp']),y,s=13.8,marker=mark,c=color,lw=.33,edgecolor='white',zorder=4)
    z=rename[m,t,8]
    xs=[100*int(z['wrong_'+q])/int(z['n']) for q in ('stable','renamed')]
    c.plot(xs,[j,j],lw=1.13,color=gray,zorder=1)
    for idx,(x,col,mark) in enumerate(zip(xs,(gray,coral),('s','o'))):
        c.scatter(x,j,marker=mark,color=col,s=25,edgecolor='white',linewidth=.45,zorder=3)
        side=1 if x>xs[1-idx] else -1
        c.annotate(str(round(x,1)),(x,j),xytext=(side*4.2,0),textcoords='offset points',ha='left' if side==1 else 'right',va='center',fontsize=7.5)
b.set_xlim(0,12.35);b.set_xticks([0,3,6,9,12])
b.set_xlabel('Wrong writes (pp)')
c.set_xlim(-6,87);c.set_xticks([0,20,40,60,80]);c.set_xlabel('Wrong writes (%)')
for ax in (b,):
    ax.grid(axis='x',lw=.42,color=gray,alpha=.38)
    ax.set_axisbelow(True)
def key(ax,items):
    handles=[Line2D([],[],marker=sh,color=color,markersize=4.25,lw=0,label=label) for color,sh,label in items]
    ax.legend(handles=handles,loc='center',bbox_to_anchor=(.5,1.13),ncol=len(items),fontsize=7.8,handletextpad=.22,handlelength=.85,columnspacing=.82,borderpad=0)
key(b,[(gray,'s','2'),(coral,'^','4'),(purple,'o','8 queues')])
key(c,[(gray,'s','Stable'),(coral,'o','Reassigned')])
fig.canvas.draw()
p=base/'out/fig6'
if os.environ.get('FIGURE_AUDIT_PATH'):
    sys.path.insert(0,os.environ['FIGURE_AUDIT_PATH'])
    from audit_panel_alignment import require_matplotlib_panel_alignment
    require_matplotlib_panel_alignment(fig,panel_ids=list('abc'),json_out=str(p)+'.alignment.json',
        overlay_svg=str(p)+'.alignment.svg',tolerance_pt=1.5,gutter_tolerance_pt=1.5,strict=True)
fig.savefig(p.with_suffix('.pdf'),metadata={'CreationDate':None,'ModDate':None})
fig.savefig(p.with_suffix('.svg'),metadata={'Date':None})
fig.savefig(p.with_suffix('.png'),dpi=190)
(base.parent/'Paper88/figures').mkdir(parents=True,exist_ok=True)
(base.parent/'Paper88/figures/fig6.pdf').write_bytes(p.with_suffix('.pdf').read_bytes())



