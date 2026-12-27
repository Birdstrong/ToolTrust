from pathlib import Path
import csv,sqlite3,json,numpy as np,collections
db=sqlite3.connect(':memory:')
db.execute('create table ledger(model,job,policy,target,value)')
db.executemany('insert into ledger values(?,?,?,?,?)',json.load(open('ledger.json')))
W,J=json.load(open('work.json'))
a=[json.loads(x) for f in Path('.').glob('*.jsonl') for x in f.read_text().splitlines()]
assert len(set((x['model'],x['j']) for x in a))==len(a)==288
assert db.execute('select count(*) from ledger').fetchone()[0]==1728
G=collections.defaultdict(list)
for z in a:
 i,b,arm=J[z['j']]
 assert [i,b,arm]==[z['i'],z['b'],z['a']]
 d,old,h,hist,q,t=W[i]
 def val(k,x):return [x//d, (2*x+d)//(2*d),-(-x//d)][k]
 def act(k,x):return ['accept','review'][val(k,x)>=5]
 gold=[act(h,x) for x in t]
 assert gold==z['truth']
 assert z['state']['each'][0]==z['state']['effect'][0]
 for mode,(state,sec,clar) in z['state'].items():
  assert state==[r[0] for r in db.execute('select value from ledger where model=? and job=? and policy=? order by target',(z['model'],z['j'],mode))]
  for n,x in enumerate(t):
   p=act(z['k'],x) if z['k']!=None else None
   G[arm,b,mode].append([i,int(state[n]==gold[n]),int(state[n]!=None and state[n]!=gold[n]),int(p==gold[n] and state[n]==None),int(p!=gold[n] and state[n]==None),int(n==0 and state==gold),int(n==0 and bool(clar)),int(n==0 and z['k']!=h),sec*1000,z['model']])
boot=np.random.default_rng(281).integers(0,24,(20000,24))
with open('summary.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('arm cap rule model correct wrong falseblock blocked_error complete requests profile_errors mean_ms p95_ms'.split())
 for key,g in sorted(G.items()):
  for model in ['all','Qwen3-4B','gemma-3-12b-it']:
   mat=np.array([x[1:-1] for x in g if model=='all' or x[-1]==model])
   row=[*key,model,*mat[:,:7].sum(0).astype(int).tolist(),round(float(mat[::2,7].mean()),2),round(float(np.percentile(mat[::2,7],95)),2)]
   w.writerow(row)
   if model=='all' and key[2]!='each':print(*row)
with open('paired.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('arm cap control delta_pp low high clusters'.split())
 for arm in ['validated','none','direct']:
  for b in [1,2]:
   def scores(a,m):return np.array([sum(x[5] for x in G[a,b,m] if x[0]==i) for i in range(24)])
   for label,ctrl in [('raw',scores(arm,'raw')),('each',scores(arm,'each')),('direct_effect',scores('direct','effect')),('none_effect',scores('none','effect'))]:
    D=scores(arm,'effect')-ctrl
    w.writerow([arm,b,label,D.mean()*50,*np.percentile(D[boot].mean(1)*50,[2.5,97.5]),np.count_nonzero(D)])
