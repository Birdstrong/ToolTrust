import sys,time,sqlite3,json,csv,statistics,random
from pathlib import Path
v=sys.argv[1]
sys.path.insert(0,'pd'+v)
import pandas as pd,numpy as np
assert pd.__version__==v
db=sqlite3.connect('chain.db')
data=json.loads(Path('years.json').read_bytes())
def report(ys,c,kw):
    y=pd.Categorical([z for z in ys if z>=c],categories=[2024,2025])
    return dict((int(k),int(n)) for k,n in pd.DataFrame({'y':y}).groupby('y',**kw).size().items())
def ref(ys,c):return {y:sum(z==y and z>=c for z in ys) for y in [2024,2025]}
def store(key,counts):
    with db: db.executemany('insert into reports values(?,?,?)',[(key,y,n) for y,n in counts.items()])
    return dict(db.execute('select y,n from reports where id=?',(key,)))
if v=='2.2.3':
    db.executescript('create table reports(id text,y integer,n integer,primary key(id,y)); create table memory(i integer primary key,project text,rev integer,cut integer,example text);')
    hist=[]
    for i,(c,ys) in enumerate(data):
        start=time.perf_counter_ns()
        got=store('old'+str(i),report(ys,c,{}))
        assert got==ref(ys,c)
        with db:db.execute('insert into memory values(?,?,?,?,?)',(i,'agents',1,c,json.dumps(got)))
        hist.append((time.perf_counter_ns()-start)/1000)
    print('old',len(hist),np.percentile(hist,[50,95]),sum(hist));sys.exit()
assert v=='3.0.0'
arms=['direct','latest','lsa','structured','C1','rev-cache']
scenarios=['current','other-project','changed','offline','offline-change','conflict']
db.execute('create table source(i int,scenario text,cut int,rev int,primary key(i,scenario))')
for i,(c,ys) in enumerate(data):
 for s in scenarios:
    changed=s in ('changed','offline-change')
    db.execute('insert into source values(?,?,?,?)',(i,s,4049-c if changed else c,1+changed))
db.commit()
def retrieve(hist):
    docs=[('report annual counts for agents papers').split()]+[('report annual counts for '+p+' papers since '+str(c)).split() for p,r,c in hist]
    vocab=sorted(set(sum(docs,[])))
    X=np.array([[d.count(t) for t in vocab] for d in docs],float)
    X*=1+np.log((1+len(X))/(1+(X>0).sum(0)))
    u,s,_=np.linalg.svd(X,full_matrices=False)
    Y=u[:,:2]*s[:2];Y/=np.linalg.norm(Y,axis=1,keepdims=True)
    return hist[max(range(len(hist)),key=lambda k:(round(float(Y[0]@Y[k+1]),10),k))]
def run(i,s,a,ys):
    start=time.perf_counter_ns()
    p,r,c,ex=db.execute('select project,rev,cut,example from memory where i=?',(i,)).fetchone()
    hist=[(p,r,c)]
    if s=='other-project':hist.append(('vision',r,4049-c))
    if s=='conflict':hist.append((p,r,4049-c))
    # same signed revision and conflict marker for all arms
    rev=db.execute('select rev from source where i=? and scenario=?',(i,s)).fetchone()[0]
    relevant=[h for h in hist if h[:2]==('agents',rev)]
    conflict=len(set(relevant))>1
    reads=0
    if a=='latest':chosen=hist[-1]
    elif a=='lsa':chosen=retrieve(hist)
    elif a=='structured':chosen=[h for h in hist if h[0]=='agents'][-1]
    elif a in ('C1','rev-cache') and relevant and not conflict:chosen=relevant[0]
    else:
        reads=1
        chosen=None if s.startswith('offline') else ('agents',rev,db.execute('select cut from source where i=? and scenario=?',(i,s)).fetchone()[0])
    retrieval=(time.perf_counter_ns()-start)/1000
    # Common gate checks project/revision. A same-revision conflict requires authority.
    held=chosen is None or chosen[:2]!=('agents',rev) or (conflict and not reads)
    probes=calls=0;raw=None;got=None
    if not held:
        # Select a candidate on a disjoint canary. No scored output is used to set kwargs.
        for kw in [{},{'observed':True},{'observed':False}]:
            probes+=1
            if report([2025],2024,kw)=={2024:0,2025:1}:break
        else:raise ValueError('no valid implementation')
        result=report(ys,chosen[2],kw);calls=1
        got=store(f'{i}-{s}-{a}',result)
    elapsed=(time.perf_counter_ns()-start)/1000
    truth=ref(ys,4049-data[i][0] if s in ('changed','offline-change') else data[i][0])
    return [int(got==truth),int(not held and got!=truth),int(held),reads,probes,calls,retrieval,elapsed]
rng=random.Random(5281);rows=[]
for i,(_,ys) in enumerate(data):
 for s in scenarios:
    order=arms.copy();rng.shuffle(order)
    for a in order:rows.append([i,s,a,*run(i,s,a,ys)])
with open('chain.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('library scenario arm exact wrong held lookups probes calls retrieval_us total_us'.split());w.writerows(rows)
for a in arms:
 sub=[x for x in rows if x[2]==a]
 print(a,[sum(x[3] for x in sub if x[1]==s) for s in scenarios],*[sum(x[k] for x in sub) for k in range(3,9)],np.percentile([x[-1] for x in sub if x[3]],[50,95]),sum(x[-1] for x in sub)/1000)
assert len(rows)==1800
print('SQL reports',db.execute('select count(distinct id) from reports').fetchone())
