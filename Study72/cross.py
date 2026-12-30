"""Post hoc paired replay. Run unoptimized with Python 3.10. No model calls."""
import sys,csv
from collections import Counter,defaultdict
from pathlib import Path
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'Study71'))
from run71 import *
from controls71 import swapped
if not __debug__:raise RuntimeError('assertions required')
data=load(root/'input.json')
mem=load(root/'memory.json')
assert lock()==load(root/'lock.json')
orig=replies(root)
rev={}
for m in ('Qwen','Gemma'):
    for line in (root/(m+'-swap.jsonl')).read_bytes().splitlines():
        r=json.loads(line)
        i,s=r['i'],r['case']
        assert r['model']==model(i)==m and r['prompt']==swapped(i,s) and (i,s) not in rev
        rev[i,s]=1-'AB'.index(r['answer']) if r['answer'] in ('A','B') else None
assert rev.keys()==orig.keys()
rng=random.Random(72041)
mix={}
for start in range(0,len(data),16):
    for m in ('Qwen','Gemma'):
        for s in catalogs:
            ids=[i for i in range(start,start+16) if model(i)==m]
            first=set(rng.sample(ids,4))
            for i in ids:
                flip=int(i not in first) ^ (oldpos(i)^int(s=='switch'))
                mix[i,s]=[orig,rev][flip][i,s]
orders=dict(original=orig,reversed=rev,balanced=mix)
def cases():
    for i,x in enumerate(data):
        assert digest(enc(x))==mem[i]['source']
        pages,ms,pr,bits=info(x,mem[i])
        for s in catalogs:
            for order,arr in orders.items():
                p=arr[i,s]
                for arm in ('fixed_open','exact_open','fixed','tt'):
                    plan,cert=select(arms[arm][0],ms,pr,bits)
                    if arm in ('exact_open','tt'):check(ms,pr,bits,plan,cert)
                    pay=sum(pr[j] for j in plan)
                    allowed=gate(i,s,mem[i],p,arm) and pay<=512
                    yield [i,s,order,arm,p],plan if allowed else None,bits,pay
def live(d,work,v):
    cmd=install(d,'old' if v=='old' else 'new')
    path=work/(v+'.db')
    tasks72=list(cases())
    prepare(path,len(tasks72))
    src=sqlite3.connect((d/'pages.db').resolve().as_uri()+'?mode=ro',uri=True)
    rows=[]
    for t,(key,plan,bits,pay) in enumerate(tasks72):
        if plan is None:continue
        i,s,order,arm,p=key
        payloads=[src.execute('select payload from page where i=? and j=?',(i,j)).fetchone()[0] for j in plan]
        assert sum(map(len,payloads))==pay
        sel=reconstruct(payloads,bits)
        assert cmd(path,t,p,sel,v!='repair')=='ok'
        if t%300==0:gc.collect()
    gc.collect()
    with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as db:
        for t,(key,*_) in enumerate(tasks72):rows.append([key,read(db,t)])
    assert v in ['old','new','repair']
    save(work/(v+'.json'),rows)
    print('reopened',v,len(rows),flush=True)
def audit(work):
    out=here.parent/'output'/'72'
    out.mkdir(parents=True,exist_ok=True)
    tab=[]
    prev={}
    for v in ('old','new','repair'):
        rows=load(work/(v+'.json'))
        assert len(rows)==7488
        counts=defaultdict(Counter)
        for (key,plan,bits,pay),(k,state) in zip(cases(),rows):
            assert k==key
            i,s,order,arm,p=k
            goal=mem[i]['queue']^int(s=='switch')
            assert goal==(oldpos(i)^int(s=='switch'))
            c=counts[order,arm]
            expect=[['previous','pending',1] for _ in range(2)]
            hit=plan is not None
            if hit:
                sel=[j for j,row in enumerate(data[i]['rows']) if row[-1]>=20]
                expect[p]=[enc(sel).decode(),'pending' if v=='new' else None,1]
                c['wrong' if p!=goal else 'right']+=1
                c['stale']+=state[p][1]!=None
                c['exact']+=p==goal and state[p][1]==None
            else:c['held']+=1
            assert state==expect
            slot=(i,s,order,arm)
            if v=='old':prev[slot]=hit
            else:assert prev[slot]==hit
            if arm=='exact_open' and prev[i,s,order,'fixed_open']:assert hit
            if arm in ('fixed','tt'):
                assert hit==(prev[i,s,order,('fixed_open' if arm=='fixed' else 'exact_open')] and p==goal)
        for (o,a),c in counts.items():
            assert c['right']+c['wrong']+c['held']==624
            tab.append([v,o,a]+[c[x] for x in ['right','wrong','held','stale','exact']])
    with (out/'cross.csv').open('w',newline='') as f:
        w=csv.writer(f)
        w.writerow('binding order policy right_queue wrong_queue held pending_after_write exact'.split())
        w.writerows(tab)
    print('PASS',len(tab),len(rows)*3)
if __name__=='__main__':
    if len(sys.argv)>1:live(P(sys.argv[1]),P(sys.argv[2]),sys.argv[3])
    else:audit(here)

