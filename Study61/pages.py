"""Query planning. No actual date or label enters plan(). Zero-based page IDs."""
from itertools import combinations
from collections import deque
from pathlib import Path
import json,time
ROOT=Path(__file__).resolve().parent
ARMS=['one_view','greedy','pruned','two_step','multi_start','cover','exact']
def read():return json.loads((ROOT/'batches.json').read_bytes())
def pages(r):
    return [tuple(seq[j:j+4]) for seq in (list(range(24)),sorted(range(24),key=r['doi'].__getitem__)) for j in range(0,24,4)]
def masks(ps):return [sum(1<<x for x in page) for page in ps]
def missing(lo,c):return sum(1<<i for i,l in enumerate(lo) if l<c<=l+1)
def cost(ids,w):return sum(w[j] for j in ids)
def flow(m,w):
    # Integer augmenting paths and source-reachable cut. Source=12, sink=13.
    adj=[{} for _ in range(14)]
    def arc(i,j,c):adj[i][j]=c;adj[j][i]=0
    for i in range(6):
        arc(12,i,w[i]);arc(i+6,13,w[i+6])
        for j in range(6,12):
            if m[i]&m[j]:arc(i,j,sum(w)+1)
    value=0
    while True:
        q=deque([12]);prev={12:None}
        while q and 13 not in prev:
            i=q.popleft()
            for j,v in adj[i].items():
                if v and j not in prev:prev[j]=i;q.append(j)
        if 13 not in prev:break
        d=sum(w)+1;j=13
        while j!=12:
            i=prev[j];d=min(d,adj[i][j]);j=i
        j=13
        while j!=12:
            i=prev[j];adj[i][j]-=d;adj[j][i]+=d;j=i
        value+=d
    selected=[i for i in range(6) if i not in prev]+[i for i in range(6,12) if i in prev]
    assert cost(selected,w)==value
    return selected
def plan(arm,access,w,needed):
    m=[x&needed for x in access]
    if not needed:return []
    if arm=='cover':return flow(m,w)
    ids=[i for i,x in enumerate(m) if x]
    def key(a):return (cost(a,w),len(a),a)
    def valid(a):
        left=needed
        for i in a:left&=~m[i]
        return not left
    if arm=='exact':
        return min((list(a) for k in range(1,len(ids)+1) for a in combinations(ids,k) if valid(a)),key=key)
    if arm=='one_view':return min(([i for i in ids if i//6==v] for v in [0,1]),key=key)
    def run(first=None):
        left=needed;sel=[]
        if first is not None:sel.append(first);left&=~m[first]
        while left:
            opts=[i for i in ids if m[i]&left]
            def gain(i):return (left&m[i]).bit_count()/w[i]
            if arm=='two_step':
                # Evaluate best two-page joint gain per cost, using a single page only when it finishes.
                def horizon(i):
                    if not left&~m[i]:return (gain(i),gain(i))
                    return (max(((m[i]|m[j])&left).bit_count()/(w[i]+w[j]) for j in opts if i!=j),gain(i))
                i=max(opts,key=horizon)
            else:i=max(opts,key=gain)
            sel.append(i);left&=~m[i]
        if arm!='greedy':
            for i in sel[::-1]:
                trial=[j for j in sel if j!=i]
                if valid(trial):sel=trial
        return sel
    if arm=='multi_start':return min([run(i) for i in ids]+[plan('one_view',access,w,needed)],key=key)
    assert arm in ('two_step','greedy','pruned')
    return run()
def reconstruct(lo,cut,selected,ps,lookup):
    ranges=[(x,x+1) for x in lo]
    for j in selected:
        reply=lookup(j)
        assert len(reply)==len(ps[j])
        for i,y in zip(ps[j],reply):
            assert ranges[i][0]<=y<=ranges[i][1]
            ranges[i]=(y,y)
    if any(l<cut<=u for l,u in ranges):return None
    return ''.join('B' if l>=cut else 'A' for l,u in ranges)
def propose(r,cut,arm,cap=4,weights=(1,1)):
    ps=pages(r);access=masks(ps);lo=[y//2*2 for y in r['year']]
    w=[weights[0]]*6+[weights[1]]*6
    needed=missing(lo,cut)
    tick=time.perf_counter_ns()
    chosen=plan(arm,access,w,needed)
    ns=time.perf_counter_ns()-tick
    assert len(set(chosen))==len(chosen)
    price=cost(chosen,w)
    def query(i):return [r['year'][k] for k in ps[i]]
    call=None
    if price<=cap:
        call=reconstruct(lo,cut,chosen,ps,query)
        assert call is not None
    return dict(batch=r['batch'],topic=r['topic'],cut=cut,arm=arm,choice=chosen,price=price,ns=ns,
                requests=len(chosen) if call else 0,flags=call)
if __name__=='__main__':
    for k in (0,1,15,164,255,3495,2**24-1):
        a=masks([list(range(j,j+4)) for j in range(0,24,4)]+[list(range(j,24,6)) for j in range(6)])
        for w in ([1]*12,[1]*6+[2]*6,[2]*6+[1]*6):
            opt=cost(plan('exact',a,w,k),w)
            for method in ARMS:
                ids=plan(method,a,w,k)
                assert cost(ids,w)>=opt
                if method=='cover':assert cost(ids,w)==opt
    print('Artificial masks passed')

