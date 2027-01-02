"""Planning primitives see memberships, prices, unresolved masks and authorized proposals only."""
from collect74 import *
import itertools
sys.path[:0]=[str(root/d) for d in ('Study65','Study69')]
from solve65 import choose,v
from weighted import solve,check
from policy71 import catalog,payload,select,masks
def plan(arm,ms,w,needs,cap):
    joint=not arm.startswith('serial')
    method={'serial4':'portfolio','serial':'tt','leaf':'leaf','portfolio':'portfolio','general':'general','fixed':'fixed'}.get(arm,'tt')
    cache={}
    def one(u):
        if not u:return []
        if u in cache:return cache[u]
        if method=='tt':
            a,proof=solve(ms,w,u)
            check(ms,w,u,a,proof)
        elif method=='general':a=v.plan('cover',ms,w,u)
        else:a=select(method,ms,w,u)[0]
        cache[u]=a
        return a
    for size in range(len(needs),-1,-1):
        options=[]
        for js in itertools.combinations(sorted(needs),size):
            pending=0
            for j in js:pending|=needs[j]
            if joint:a=one(pending)
            else:
                a=[];left=pending
                for j in js:
                    for k in one(needs[j]&left):
                        left&=~ms[k];a.append(k)
            cost=sum(w[k] for k in a)
            if cost<=cap:options.append((cost,js,a))
        if options:
            cost,js,a=min(options)
            return js,a,cost
    raise AssertionError
def pack(kind,r,t):
    if kind=='git':
        live={'rows':[x for x in r['rows'] if x[0]<12+2*t]}
        pages=catalog(live)
        bodies=[payload(live,p) for p in pages]
        meta=enc([[(c,path) for c,path,x in live['rows']],[len(b) for b in bodies]])
    else:
        pages=v.pages(r)
        bodies=[enc([[r['doi'][k],r['year'][k]] for k in page]) for page in pages]
        meta=enc([r['doi'],[y//2*2 for y in r['year']],[len(b) for b in bodies]])
    return pages,bodies,meta
def setup(kind,i,r,t,mem):
    if kind=='git':
        assert digest(enc(r['commits'][:12]))==mem['scope']
        limit=12+2*t
        ids=[k for k,(c,p,x) in enumerate(r['rows']) if c<limit]
        # Session 0 captures only the old threshold decision, never the raw churn value.
        bands={k:((10,10**10) if k in mem['selected'] else (0,9)) if r['rows'][k][0]<12 else (0,10**10) for k in ids}
        sub=[]
        for j in range(3):
            a,b=scope(i,t,j)
            sub.append([k for k in ids if a<=r['rows'][k][0]<b])
        return bands,sub,(20,15,25)[t],512
    return {k:(y//2*2,y//2*2+1) for k,y in enumerate(r['year'])},[list(range(j*24,j*24+48)) for j in range(3)],(2021,2023,2025)[t],2208
def target(proposals,t,mem,arm):
    eligible={}
    for j,q in enumerate(proposals):
        if q not in ('A','B'):continue
        current=(1-mem['queue']) if instruction(None,t,j)=='follow-up' and arm!='id' else mem['queue']
        if q=='AB'[current] or arm=='open':eligible[j]='AB'.index(q)
    return eligible
def decision(arm,kind,i,r,t,mem,props,facts,pg,w,fetch):
    bands,sub,cut,cap=setup(kind,i,r,t,mem)
    if kind=='git' and arm in ('no_history','full'):bands={k:(0,10**10) for k in bands}
    if arm in ('no_cache','full'):facts.clear()
    eligible=target(props,t,mem,arm) if kind=='git' else {j:0 for j in range(3)}
    ms=masks(pg)
    need={j:sum(1<<k for k in sub[j] if k not in facts and bands[k][0]<cut<=bands[k][1]) for j in eligible}
    stamp=time.perf_counter_ns()
    js,a,cost=plan(arm,ms,w,need,cap)
    dt=time.perf_counter_ns()-stamp
    start=time.perf_counter_ns()
    charged=0
    for h in a:
        raw=fetch(h);charged+=len(raw)
        obj=json.loads(raw)
        assert len(obj)==len(pg[h])
        for k,(rid,value) in zip(pg[h],obj):
            assert rid==(k if kind=='git' else r['doi'][k])
            x=int(value)
            assert bands[k][0]<=x<=bands[k][1] and facts.get(k,x)==x
            facts[k]=x
    assert cost==charged<=cap
    output={}
    for j in js:
        sel=[]
        for k in sub[j]:
            lo,hi=bands[k] if k not in facts else (facts[k],facts[k])
            assert lo>=cut or hi<cut
            if lo>=cut:sel.append(k)
        output[j]=(eligible[j],sel)
    return output,dict(eligible=len(eligible),admitted=len(js),charged=charged,pages=len(a),plan_ns=dt,read_ns=time.perf_counter_ns()-start,cache_bytes=len(enc(facts)))

