"""Weighted evidence plans. All scorers see identical frozen costs."""
from common64 import *
import statistics as st
from functools import lru_cache
from collections import defaultdict
def independent(pages,lo,cut,weights):
    # Build graph independently with record-to-page labels. Solve using branch/decompose.
    n=len(pages)
    coverers=defaultdict(list)
    for j,indices in enumerate(pages):
        for k in indices:coverers[k].append(j)
    neighbors=[0]*n
    for k,y in enumerate(lo):
        if y<cut<=y+1:
            a,b=coverers[k]
            neighbors[a]|=1<<b;neighbors[b]|=1<<a
    @lru_cache(None)
    def solve(rem):
        if not rem:return 0,()
        active=[i for i in range(n) if (rem>>i)&1 and neighbors[i]&rem]
        if not active:return 0,()
        i=max(active,key=lambda j:(neighbors[j]&rem).bit_count())
        prev=0;part=1<<i
        while part!=prev:
            prev=part
            for j in active:
                if (prev>>j)&1:part|=neighbors[j]&rem
        if any(not ((part>>j)&1) for j in active):
            a,x=solve(part);b,y=solve(rem^part)
            return a+b,x+y
        # Every cover buys i or all its remaining neighbors.
        a,x=solve(rem^(1<<i))
        adj=neighbors[i]&rem
        q=tuple(j for j in active if (adj>>j)&1)
        b,y=solve(rem&~(adj|(1<<i)))
        return min((a+weights[i],(i,)+x),(b+sum(weights[j] for j in q),q+y))
    return sorted(solve((1<<n)-1)[1])
def payload(page,r):
 return json.dumps([[r['doi'][k],r['year'][k]] for k in page],separators=(',',':'),ensure_ascii=False).encode('utf8')
def measure(d):
 db=sqlite3.connect((d/'dev/dictionary.db').resolve().as_uri()+'?mode=ro',uri=True)
 rng=random.Random(64019)
 results=[]
 for b,r in enumerate(items):
    ps=v.pages(r)
    queries=[(b,*page) for page in ps]
    times=[[] for _ in ps]
    for repeat in range(12):
        idx=list(range(48));rng.shuffle(idx)
        for j in idx:
            t=time.perf_counter_ns()
            vals=list(db.execute('select j,year from catalog where b=? and j in (?,?,?,?)',queries[j]))
            elapsed=time.perf_counter_ns()-t
            assert dict(vals)=={k:r['year'][k] for k in ps[j]}
            if repeat:times[j].append(elapsed)
    results.append(times)
 write(d/'ticks.json',results)
def costs(r,times):
 ps=v.pages(r)
 return {'unit':[1]*48,'bytes':[len(payload(page,r)) for page in ps],'ns':[st.median(z) for z in times]}
algorithms=['one_view','greedy','pruned','two_step','multi_start','cover','independent']
def solve_job(r,cut,ws,algo):
    ps=v.pages(r);lo=[y//2*2 for y in r['year']]
    masks=v.masks(ps);need=v.missing(lo,cut)
    start=time.perf_counter_ns()
    sol=independent(ps,lo,cut,ws) if algo=='independent' else v.plan(algo,masks,ws,need)
    time_ns=time.perf_counter_ns()-start
    assert len(set(sol))==len(sol)
    for j in sol:need&=~masks[j]
    assert not need and all(x>0 for x in ws)
    return sum(ws[j] for j in sol),time_ns
def run(d):
 times=json.loads((d/'ticks.json').read_bytes())
 res=[];rng=random.Random(64019)
 for b,r in enumerate(items):
    for measure_name,w in costs(r,times[b]).items():
        for cut in (2021,2023,2025):
            order=algorithms.copy();rng.shuffle(order)
            vals={a:solve_job(r,cut,w,a) for a in order}
            assert vals['cover'][0]==vals['independent'][0]==min(x[0] for x in vals.values())
            res.append([b,measure_name,cut,vals])
 write(d/'weighted.json',res)
 print(len(res),'plans per solver checked')
if __name__=='__main__':
 d=P(sys.argv[1]);measure(d);run(d)
