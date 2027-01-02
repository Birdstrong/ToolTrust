"""Paper85 figures 3–5. Run python plot.py. Data are derived by derive.py.
All measurement marks use the same five colours. Black and white are for text,
axes, outlines and paper. No random numbers or fitted curves are used.
"""
from pathlib import Path
from collections import Counter
import csv,os,sys
import matplotlib as mpl
mpl.use('Agg')
from matplotlib import pyplot as plt
from matplotlib.patches import Rectangle,Patch
from matplotlib.lines import Line2D
FIG_WIDTH_MM=180
root=Path(__file__).resolve().parent
dest=root/'output'
dest.mkdir(exist_ok=True)
if os.environ.get('FIGURE_AUDIT_PATH'):
    sys.path.insert(0,os.environ['FIGURE_AUDIT_PATH'])
    from audit_panel_alignment import require_matplotlib_panel_alignment
CREAM,CORAL,GREY,PURPLE,AMBER=('#fcead6','#d98476','#b8b9b9','#8c2cb7','#f9ac62')
mpl.rcParams.update({'font.family':'sans-serif','font.sans-serif':['Arial','Liberation Sans','DejaVu Sans'],
    'font.size':8.3,'pdf.fonttype':42,'ps.fonttype':42,'svg.fonttype':'none','svg.hashsalt':'ToolTrust',
    'axes.spines.top':False,'axes.spines.right':False,'axes.linewidth':.65,'axes.grid':False,
    'ytick.major.width':.65,'xtick.major.width':.65,'xtick.major.size':2.5,'ytick.major.size':2.5,
    'axes.labelpad':3,'xtick.major.pad':3,'ytick.major.pad':2.5,'legend.frameon':False,
    'lines.linewidth':1.4,'savefig.facecolor':'white','figure.facecolor':'white'})
def data(stem):
    with (root/'data'/(stem+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def finish(fig,num,ids):
    name=dest/('fig'+str(num))
    fig.canvas.draw()
    if os.environ.get('FIGURE_AUDIT_PATH'):
        require_matplotlib_panel_alignment(fig,panel_ids=list(ids),json_out=str(name)+'.alignment.json',
          overlay_svg=str(name)+'.alignment.svg',tolerance_pt=1.5,gutter_tolerance_pt=1.5,strict=True)
    fig.savefig(str(name)+'.pdf',metadata={'CreationDate':None,'ModDate':None})
    fig.savefig(str(name)+'.svg',metadata={'Date':None})
    fig.savefig(str(name)+'.png',dpi=320)
    fig.savefig(str(name)+'.tiff',dpi=600,pil_kwargs={'compression':'tiff_lzw'})
    fig.savefig(str(name)+'_preview.png',dpi=685/fig.get_figwidth())
    plt.close(fig)
def title(ax,i,name,dx=-.19,y=1.1):
    ax.text(dx,y,i,transform=ax.transAxes,ha='left',va='bottom',weight='bold',size=11)
    ax.text(.50,y,name,transform=ax.transAxes,ha='center',va='bottom',weight='bold',size=9.3)
def panelgrid(width,height,rows,cols,bounds,gaps):
    fig,axes=plt.subplots(rows,cols,figsize=(width/25.4,height/25.4),dpi=300,squeeze=False)
    left,right,bottom,top=bounds
    fig.subplots_adjust(left=left,right=right,bottom=bottom,top=top,wspace=gaps[0],hspace=gaps[1])
    return fig,axes
def reuse():
    # Binary interventions, receipt counts and lookup counts share row order.
    fig,axs=panelgrid(FIG_WIDTH_MM,67,1,3,(.042,.994,.040,.726),(.127,0))
    a,b,c=axs[0]
    names=['stable','binding','offline','binding_offline','rule','rule_offline','unverified']
    flags=[[],[0],[1],[0,1],[2],[1,2],[3]]
    policies=['lookup','whole','minimal','tooltrust']
    raw={(x['event'],x['arm']):x for x in data('reuse')}
    assert len(raw)==28
    for k,row in raw.items():
        assert int(row['n'])==192 and int(row['wrong'])==0
    for event in names:
        for key in ('exact','fetch','fields'):
            assert raw[event,'minimal'][key]==raw[event,'tooltrust'][key]
    for ax,i,h in zip([a,b,c],'abc',['Conditions','Exact imports','Rule lookups']):
        ax.set(xlim=(-.5,3.5),ylim=(6.5,-.5))
        ax.axis('off')
        title(ax,i,h,-.046,1.26)
        labels=['New\ncodes','Source\noffline','New\nrule','Missing\nrevision'] if ax is a else ['Direct','Whole','Field','ToolTrust']
        for j,t in enumerate(labels):
            ax.text((j+.5)/4,1.12,t,transform=ax.transAxes,ha='center',va='center',fontsize=8,
                fontweight='bold' if j==3 and ax is not a else 'normal')
        ax.plot([-.5,3.5],[-.54,-.54],clip_on=False,color='black',lw=.6)
    for row,(name,active) in enumerate(zip(names,flags)):
        if row==3:
            a.add_patch(Rectangle((-.5,row-.47),4,.94,facecolor=CREAM,edgecolor='none'))
        a.text(-.68,row,str(row+1),ha='center',va='center',size=8.2,weight='bold' if row==3 else 'normal')
        if active:a.plot([min(active),max(active)],[row,row],color=CORAL,lw=2,solid_capstyle='round')
        for col in range(4):
            a.plot(col,row,marker='o',ms=6.5 if col in active else 4.4,mec='none',mfc=CORAL if col in active else GREY)
        for ax,key,col in [(b,'exact',PURPLE),(c,'fetch',AMBER)]:
            for j,policy in enumerate(policies):
                v=int(raw[name,policy][key])
                ax.add_patch(Rectangle((j-.49,row-.478),.98,.956,fc=col if v else CREAM,ec='none'))
                ax.text(j,row,str(v),ha='center',va='center',color='white' if v and ax is b else 'black',
                        size=8.6,fontweight='bold' if v else 'normal')
    finish(fig,3,'abc')
def budget():
    rows=data('budget')
    fig,axs=panelgrid(FIG_WIDTH_MM,58,1,3,(.074,.982,.196,.705),(.32,0))
    a,b,c=axs[0]
    for ax,i,t in zip([a,b,c],'abc',['Original (261)','Fresh (360)','Gain over multi-start']):
        title(ax,i,t,-.19,1.07)
        ax.set_xlim(-.6,24.6)
        ax.set_xticks([0,4,8,12,16,20,24])
        ax.set_xlabel('Page budget')
        ax.axvspan(15.4,16.6,color=CREAM,lw=0,zorder=0)
        ax.axvline(16,ls=':',lw=.85,color=CORAL,zorder=0)
    for i,(z,ax) in enumerate([('dev',a),('fresh',b)]):
        values=sorted([row for row in rows if row['set']==z],key=lambda row:int(row['budget']))
        x=[int(r['budget']) for r in values]
        assert x==list(range(25))
        def gains(k):return [int(r['fast'])-int(r[k]) for r in values]
        assert max(map(abs,gains('leaf')))==0 and gains('multi_start')[16]==8
        ax.set(ylim=(-3,52),yticks=[0,10,20,30,40,50])
        ax.plot(x,gains('greedy'),color=CORAL,marker='s',ms=3.0,ls='--',lw=1.2,label='Greedy')
        ax.plot(x,gains('multi_start'),color=PURPLE,marker='o',ms=3.05,lw=1.25,label='Multi-start',zorder=4)
        ax.plot(x,gains('leaf'),color=GREY,lw=2.4,label='Leaf',zorder=3)
        c.plot(x,gains('multi_start'),ls='-' if i else '--',lw=1.2,color=PURPLE if i else CORAL,
               marker='D' if i else 's',ms=3.6,markerfacecolor=PURPLE if i else 'white',
               label='Fresh' if i else 'Original')
    a.set_ylabel('Additional decisions')
    c.set(ylim=(-.5,10),yticks=[0,2,4,6,8,10])
    for x,ax in [(.355,a),(.845,c)]:
        fig.legend(*ax.get_legend_handles_labels(),loc='upper center',bbox_to_anchor=(x,.984),
              handlelength=1.9,handletextpad=.5,ncol=3,columnspacing=1.7,fontsize=8.4)
    finish(fig,4,'abc')
def risk():
    # The layout is exactly 685:428. The final point uses a separate intent check.
    fig,axs=panelgrid(FIG_WIDTH_MM,180*428/685,2,3,(.077,.982,.096,.821),(.403,.62))
    col1,col2,col3=axs.T
    pairs=data('paired_proposals')
    check={x['system']:x for x in data('destination')}
    fig.legend(handles=[Patch(fc=PURPLE,label='Intended'),Patch(fc=AMBER,label='Wrong target')],
        loc='upper center',bbox_to_anchor=(.319,1.002),ncol=2,handlelength=1.2,handletextpad=.5,columnspacing=1.35,fontsize=9.1)
    fig.legend(handles=[Line2D([],[],marker='s',ms=4.6,color=GREY,ls='--',label='Per write'),
                        Line2D([],[],marker='o',ms=4.8,color=CORAL,label='Per request')],
        loc='upper center',bbox_to_anchor=(.842,1.002),ncol=2,handlelength=1.45,handletextpad=.4,columnspacing=1.2,fontsize=8.8)
    for i,system in enumerate(['PaperMind','sqlite-utils']):
        a,c,e=axs[i]
        xs=[x for x in pairs if x['system']==system]
        assert len(xs)==len({(x['unit'],x['slot']) for x in xs})==[288,624][i]
        assert all(x['before']=='held' or x['before']==x['after'] for x in xs)
        added=[x for x in xs if x['before']=='held' and x['after']!='held']
        stages=[Counter(x[k] for x in xs) for k in ('before','after')]
        g=check[system]
        stages.append({k:int(g[k]) for k in ('correct','wrong','held')})
        assert all(sum(t.values())==len(xs) for t in stages)
        assert stages[2]['wrong']==0 and stages[2]['correct']==stages[1]['correct']
        assert len(added)==[57,108][i]
        w=sum(x['after']=='wrong' for x in added)
        assert w==[19,42][i]
        title(a,'ab'[i],['PaperMind','Code review'][i],-.245,1.105)
        title(c,'cd'[i],'Additional writes',-.245,1.105)
        title(e,'ef'[i],'Wrong targets',-.245,1.105)
        ticks=[['Fixed','Targeted'],['Commit','Exact']][i]
        a.set_xticks([0,1],ticks)
        a.set(ylabel='Writes',xlim=(-.52,1.52),ylim=(0,[215,395][i]),yticks=[0,50,100,150,200] if i==0 else [0,100,200,300])
        for dx,key,co in [(-.177,'correct',PURPLE),(.177,'wrong',AMBER)]:
            v=[s[key] for s in stages[:2]]
            bars=a.bar([dx,1+dx],v,width=.34,color=co,linewidth=0)
            a.bar_label(bars,padding=2,size=8.7,weight='bold')
        groups=[['Qwen','Gemma','Llama'],['stable','renamed','switch']][i]
        labs=[['Qwen','Gemma','Llama'],['Stable','Renamed','Switch']][i]
        c.set_xticks([0,1,2],labs)
        c.set(ylabel='New writes',xlim=(-.58,2.58),ylim=(0,[31,49][i]),yticks=[0,10,20] if i==0 else [0,10,20,30,40])
        c.text(.5,.912,f'{w} of {len(added)} wrong ({100*w/len(added):.1f}%)',transform=c.transAxes,
            va='center',ha='center',size=8.25,weight='bold',bbox=dict(facecolor=CREAM,edgecolor='none',pad=2.5))
        for j,group in enumerate(groups):
            h=Counter(x['after'] for x in added if x['slot']==group)
            base=0
            for k,co in [('correct',PURPLE),('wrong',AMBER)]:
                n=h[k]
                if not n: continue
                c.bar(j,n,bottom=base,width=.64,color=co,linewidth=0)
                if n<3:
                    c.annotate(str(n),(j,base+n),xytext=(0,2),textcoords='offset points',ha='center',va='bottom',size=8.3,weight='bold')
                else:
                    c.text(j,base+n/2,str(n),ha='center',va='center',color='white' if k=='correct' else 'black',weight='bold',size=8.4)
                base+=n
        e.set(xlim=(-.26,2.28),ylim=(-1.5,44),yticks=[0,10,20,30,40],ylabel='Wrong target (%)')
        e.set_xticks([0,1,2],ticks+['+ Check'])
        for j,(co,mk,ls) in enumerate([(GREY,'s','--'),(CORAL,'o','-')]):
            v=[100*t['wrong']/(t['correct']+t['wrong'] if j==0 else len(xs)) for t in stages]
            e.plot([0,1,2],v,ls=ls,marker=mk,color=co,lw=1.55,ms=5 if j else 6,mec='none',clip_on=False)
            for x in (0,1):
                e.annotate(f'{v[x]:.1f}',(x,v[x]),xytext=(0 if j==0 else (-10 if x else 0),5 if not j else -7),
                    textcoords='offset points',va='bottom' if not j else 'top',ha='center',size=8.6)
        e.annotate('0',(2,0),xytext=(5,4),textcoords='offset points',va='bottom',ha='left',size=8.7,weight='bold')
    finish(fig,5,'acebdf')
if __name__=='__main__':
    reuse()
    budget()
    risk()
