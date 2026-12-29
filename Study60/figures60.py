"""Build the manuscript panels from audited CSVs. Run after audit60.py."""
from pathlib import Path
import os,sys,csv
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
root=Path(__file__).resolve().parents[1]/'output'
out=root/'figures'
out.mkdir(parents=True,exist_ok=True)
def table(f):
    with (root/'60'/(f+'.csv')).open() as stream:return list(csv.DictReader(stream))
plt.rcParams.update({'font.size':8,'font.family':'sans-serif','font.sans-serif':['DejaVu Sans','Arial'],'pdf.fonttype':42,'svg.fonttype':'none',
    'axes.spines.top':False,'axes.spines.right':False,'axes.spines.left':False,'axes.linewidth':.65,
    'xtick.labelsize':7.6,'ytick.labelsize':8,'xtick.major.size':2.5,'ytick.major.size':0})
blue,violet,rust,grey='#4c96c6','#6b68b8','#9a585b','#949697'
def panel(names,headers):
    fig,axs=plt.subplots(1,3,figsize=(7.12,1.77),sharey=True)
    fig.subplots_adjust(left=.121,right=.974,top=.763,bottom=.27,wspace=.24)
    for i,(ax,title) in enumerate(zip(axs,headers)):
        ax.set(xlim=(-1,101),xticks=[0,25,50,75,100],ylim=(-.6,len(names)-.4))
        ax.set_yticks(range(len(names)),names[::-1])
        ax.grid(False)
        ax.set_axisbelow(True)
        ax.set_title('  '.join([chr(97+i),title]),fontsize=8.6,fontweight='bold',loc='left',pad=9)
    return fig,axs
def save(fig,name,qa=True):
    fig.canvas.draw()
    if qa and os.getenv('NATURE_QA'):
        sys.path.insert(0,os.environ['NATURE_QA'])
        from audit_panel_alignment import require_matplotlib_panel_alignment
        require_matplotlib_panel_alignment(fig,json_out=out/(name+'.layout.json'))
    fig.savefig(out/(name+'.pdf'))
    fig.savefig(out/(name+'.svg'))
    fig.savefig(out/(name+'.png'),dpi=600)
    plt.close(fig)
def compare():
    rows=[table('supplied'),[r for r in table('format') if r['fmt']=='structured']]
    fig,axs=panel(['Fixed','ToolTrust'],['Supplied: exact','Model: exact','Model: wrong target'])
    for i,ax in enumerate(axs):
        col='wrong' if i==2 else 'exact'
        for y,key in enumerate(('tooltrust','fixed')):
            row=next(r for r in rows[int(i>0)] if r['arm']==key)
            n,k=int(row['legal']),int(row[col])
            v=100*k/n
            ax.barh(y,v,height=.43,color=grey if y else (rust if i==2 else blue))
            ax.text(v+2,y,f'{v:.1f}',ha='left',va='center',fontsize=8,fontweight='bold')
        ax.set_xlabel(f'% of {n:,} attempts',labelpad=2)
    save(fig,'targets60')
def by_model():
    data=table('model_ci')
    names=['Qwen','Gemma','Llama']
    fig,axs=panel(names,['Project correct','Exact import','Wrong project'])
    for ax,f,c in zip(axs,['project','exact','wrong_project'],[violet,blue,rust]):
        for y,m in enumerate(names[::-1]):
            r=next(r for r in data if r['model']==m and r['field']==f)
            avg,lo,hi=map(float,[r['rate'],r['low'],r['high']])
            ax.errorbar(avg,y,xerr=[[avg-lo],[hi-avg]],color=c,fmt='o',capsize=2.6,lw=1.25,markersize=4.2)
            right=hi<79
            ax.text(hi+3 if right else lo-3,y,str(r['count']),ha='left' if right else 'right',va='center',fontsize=8)
        ax.set_xlabel('% of 96 histories',labelpad=2)
    save(fig,'models60')
def commit():
    fig=plt.figure(figsize=(245.2/72,148.96/72))
    a=fig.add_axes([0,0,1,1])
    a.set(xlim=(0,245.2),ylim=(0,148.96))
    a.axis('off')
    def label(x,y,t,bold=False,size=8.5,color='#505050'):
        a.text(x,y,t,fontsize=size,fontweight='bold' if bold else 'normal',ha='center',va='center',color=color)
    label(122,137,'Verified call at time 1',True,9.1)
    for x,status,effect,col,bg in [(64,'Grant still valid','Commit','#426e7d','#dcecef'),(181,'Grant revoked','Reject','#924747','#f6dada')]:
        a.add_patch(Rectangle((x-51,103),102,22,lw=.85,edgecolor='#585858',facecolor='white'))
        label(x,114,'exchange(G, B)',True)
        a.annotate('',xy=(x,78),xytext=(x,103),arrowprops={'arrowstyle':'-|>','lw':1,'color':'#585858'})
        label(x,69,status,True,8.4)
        a.add_patch(Rectangle((x-51,31),102,24,lw=.8,edgecolor=col,facecolor=bg))
        label(x,43,effect,True,9,col)
    label(122,13,'Time 2   Check authority with the write',True,8.4)
    save(fig,'commit60',False)
if __name__=='__main__':compare();by_model();commit()

