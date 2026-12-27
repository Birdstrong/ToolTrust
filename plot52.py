from pathlib import Path
p=Path('Replay/placement_plot.py')
s=p.read_text().replace('f,ax=plt.subplots(1,3,figsize=(7.05,2.15)','f,axs=plt.subplots(2,3,figsize=(7.05,4.55)').replace('f.subplots_adjust(wspace=.41)','ax=axs[0]\nf.subplots_adjust(wspace=.41,hspace=.69)')
s=s[:s.index('out=P(')]
__file__=str(p.resolve())
exec(compile(s,str(p),'exec'))
rows=list(csv.DictReader(open('joint.csv')))
for j,(title,metric,label,limit) in enumerate([('Calls identified','exact','Correct / 720',980),('Separate fields','requests','Requests',840),('Bundled replies','fields','Fields returned',2400)]):
 a=axs[1,j]
 for k,(arm,name,color) in enumerate([('sequential','Seq.','#f3f3f3'),('greedy','Greedy','#b8b9b9'),('joint','Joint','#6b68b8')]):
    ys=[sum(int(r[metric]) for r in rows if r['arm']==arm and int(r['budget'])==b and (int(r['layout'])<0)==(j==1)) for b in [1,2,3]]
    a.bar(np.arange(3)+(k-1)*.30,ys,.29,color=color,label=name,edgecolor='#555555',linewidth=.4)
 a.legend(frameon=False,fontsize=6.25,ncol=3,loc='upper center',handlelength=.78,columnspacing=.65,handletextpad=.3,borderaxespad=.1)
 a.set(xticks=range(3),xticklabels=['1','2','3'],xlabel='Request limit',ylim=(0,limit),ylabel=label)
 a.set_yticks([[0,180,360,540,720],[0,200,400,600],[0,500,1000,1500]][j])
 a.set_title(title,weight='bold',fontsize=8.7,pad=8)
 a.text(-.17,1.07,'def'[j],transform=a.transAxes,fontsize=10,weight='bold')
for ext in ['pdf','svg','png']:f.savefig('output/figures/placement2.'+ext,bbox_inches='tight',dpi=300 if ext!='png' else 150)
