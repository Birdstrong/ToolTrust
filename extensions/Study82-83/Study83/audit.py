from dev import *
from fast import adaptive,sweep,trim
from collections import defaultdict
import hashlib,csv,sqlite3,statistics
import numpy as np
src=P(__file__).resolve().parent
out,repeat,dest=map(P,sys.argv[1:4])
dest.mkdir(exist_ok=True,parents=True)
def data(p):return json.loads(p.read_bytes())
def read(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def save(n,values):
    with (dest/n).open('w',newline='') as f:
        w=csv.DictWriter(f,list(values[0]));w.writeheader();w.writerows(values)
def verify(p,h):assert hashlib.sha256(p.read_bytes()).hexdigest()==h,p
for name in ['design','generation-lock']:
    for n,h in data(out/(name+'.json')).items():
        verify(next(p/n for p in [src,out] if (p/n).exists()),h)
for path,h in data(out/'timing-lock.json').items():
    d,n=path.split('/')
    verify({'trial82':repeat,'trial83':out}.get(d,src.parent/d)/n,h)
def db(p):
    return sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True)
with db(out/'new.sqlite') as c:
    assert c.execute('pragma integrity_check').fetchone()==('ok',)
    reports={k:(a,b) for k,a,b in c.execute('select * from reports')}
    grants=dict(c.execute('select * from grants'))
prices=read(out/'costs.csv')
times=read(out/'timings.csv')
raw=defaultdict(dict)
for t in times:
    v=raw[int(t['source']),int(t['i']),t['arm']]
    assert t['block'] not in v
    v[t['block']]=int(t['ns_total'])/3000
assert len(times)==84*21*7 and len(prices)==84 and len(reports)==336
assert len({(x['source'],x['i']) for x in prices})==84
rows=[];stats=[];repos=[]
seen=set()
for s,path in [(83,out),(82,repeat)]:
    wins=data(path/'input.json')
    assert len(wins)==(36 if s==83 else 48)
    with db(path/'old.sqlite') as c:old={k:(json.loads(a),b) for k,a,b in c.execute('select * from reports')}
    for rec in prices:
        if int(rec['source'])!=s:continue
        i=int(rec['i']);x=wins[i]
        assert rec['repo']==x['repo']
        assert len(x['commits'])==15 and not seen.intersection(x['commits'])
        seen.update(x['commits'])
        order,tail,pages,w=case(x)
        assert old[f'{i}/{i%2}']==(order,None)
        hits,pts=index(tail,pages,w)
        h,p=trim(hits,pts,w)
        C=sweep(h,w)[0]
        val,fn=adaptive(C,w,p,h)
        # Independent full recurrence, not the optimized endpoint sweep.
        @lru_cache(None)
        def cost(a,b):
            if a==b:return 0
            vals=[]
            for j,ps in enumerate(pts):
                t=[a-1]+[z for z in ps if a<=z<b]+[b]
                if len(t)>2:vals.append(w[j]+max(cost(l+1,r) for l,r in zip(t,t[1:])))
            return min(vals)
        for end in range(len(C)):
            for start in range(end+1):assert cost(start,end)==C[start][end]
        assert C[0][-1]==int(rec['reserve']) and val[0]==int(rec['uniform_sum'])
        assert sum(w[q] for q in json.loads(rec['seq']))==int(rec['paid'])<=int(rec['reserve'])
        expected=[j for j,v in enumerate(x['rows']) if v[-1]>=20]
        oracle,run,*_=policy(order,pages,w)
        sel,seq=run('joint',lambda p:[(j,x['rows'][j][-1]) for j in pages[p]])
        assert sel==expected and seq==json.loads(rec['seq']) and oracle['joint']==(C[0][-1],val[0])
        for e in [0,1]:
            for q in [0,1]:
                k=f'{s}/{i}/{e}/{q}'
                a,b=reports[k];assert grants[k]==1+e
                if not e and q==i%2:assert json.loads(a)==expected and b is None
                else:assert a=='previous' and b=='pending'
        row=dict(source=s,i=i,repo=x['repo'])
        for tag in ['scan','heap','necessary','early','residual','proposed','floor']:
            v=raw[s,i,tag]
            assert len(v)==21
            row[tag]=statistics.median(v.values())
        row['best3']=min(row[k] for k in ('scan','heap','necessary'))
        row['best5']=min(row['best3'],row['early'],row['residual'])
        rows.append(row)
    part=[r for r in rows if r['source']==s]
    names=sorted({r['repo'] for r in part})
    draws=np.random.default_rng(83057).integers(0,len(names),(20000,len(names)))
    for name in names:
        group=[r for r in part if r['repo']==name]
        repos.append(dict(source=s,repo=name,n=len(group),**{t:sum(r[t] for r in group) for t in ['best3','best5','proposed']}))
    for tag in ['scan','heap','necessary','best3','early','residual','best5','floor']:
        sums=np.array([[sum(r[t] for r in part if r['repo']==name) for t in (tag,'proposed')] for name in names])
        ref,tt=sums.sum(axis=0)
        u=sums[draws].sum(1)
        lo,hi=np.percentile(100*(1-u[:,1]/u[:,0]),[2.5,97.5])
        stat=dict(source=s,baseline=tag,baseline_us=ref,tt_us=tt,pct=100*(1-tt/ref),lower=lo,upper=hi,wins=sum(r['proposed']<r[tag] for r in part),n=len(part),baseline_median_us=statistics.median(r[tag] for r in part),tt_median_us=statistics.median(r['proposed'] for r in part))
        print(s,tag,*[round(z,2) for z in list(stat.values())[2:]])
        stats.append(stat)
save('medians.csv',rows);save('paired.csv',stats);save('repos.csv',repos)
print('Independent recurrence, versioned writes, grants, timestamps and old memory checked.')

