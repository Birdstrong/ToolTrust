"""Controlled host-only extension. Latest eligible paper, original position breaks ties."""
from audit60 import *
from itertools import product,combinations
def solve(years,cut,code,unknown,policy):
    years0=[(y//2*2,y//2*2+1) for y in years]
    H=list(product(*years0,([0,1] if unknown else [code])))
    def label(h):
        y,z,b=h
        yes=(y>=cut and y>=z,z>=cut and z>y)
        return yes,''.join('AB'[int(not v)^b] for v in yes)
    L={h:label(h) for h in H}
    qs=[(),(0,),(1,),(2,),(0,2),(1,2)]
    def reply(h,q):return tuple(h[i] for i in q)
    def survivors(q,key):return [h for h in H if reply(h,q)==key]
    def unique(hs):return len({L[h] for h in hs})==1
    def count(q):
        return sum(len(g) for key in {reply(h,q) for h in H}
                   if unique(g:=survivors(q,key)))
    def greedy(q):
        # Expected cross-class edges removed by observing the answer.
        return sum(sum(reply(h,q)!=reply(x,q) or reply(h,q)!=reply(y,q)
                       for h in H) for x,y in combinations(H,2) if L[x]!=L[y])
    if unique(H):q=()
    elif policy=='component':
        d=[j for j,(lo,hi) in enumerate(years0) if lo<cut<=hi]
        q=tuple(d[:1]+([2] if unknown else []))
    elif policy=='greedy':q=max(qs,key=lambda s:(greedy(s),-len(s)))
    elif policy=='joint':q=max(qs,key=lambda s:(count(s),-len(s)))
    else:
        # independent pairwise check of whether another world shares an observation but differs in label
        def covered(q):
            return sum(all(L[h]==L[k] or any(h[j]!=k[j] for j in q) for k in H) for h in H)
        q=max(qs,key=lambda s:(covered(s),-len(s)))
    # Actual years only enter here, after selection.
    alive=survivors(q,reply([*years,code],q))
    call=L[alive[0]][1] if unique(alive) else None
    if call:
        ids=[j for j,y in enumerate(years) if y>=cut]
        expected=[max(ids,key=lambda j:years[j])] if ids else []
        assert [j for j,c in enumerate(call) if c=='AB'[code]]==expected
    return call,q
def main():
    OUT.mkdir(exist_ok=True,parents=True)
    rows=[]
    for t in load('cases.json'):
        for ev,s in product(EVENTS,[0,1]):
            ys,cuts,enc,meta=world(t,ev,s)
            for arm in ['component','greedy','joint','exhaustive']:
                if ev in ['rule_offline','unverified']:call,q=None,()
                else:call,q=solve(ys,cuts[t['goal']],enc,meta['binding']==2,arm)
                rows.append(dict(i=t['i'],order=s,event=ev,arm=arm,call=call,query=''.join(map(str,q)),
                           resolved=int(bool(call)),requests=int(bool(q)),fields=len(q)))
    for k,g in grouped(rows,'i','order','event').items():assert g[2]['call']==g[3]['call'] and g[2]['query']==g[3]['query']
    emit('coupled_trace',rows)
    results=[dict(arm=arm,n=len(g),**{x:sum(r[x] for r in g) for x in ['resolved','requests','fields']}) for (arm,),g in grouped(rows,'arm').items()]
    emit('coupled',results)
    emit('coupled_pairs',[z for c in ['component','greedy'] for z in compare('joint vs '+c,
        [dict(r,arm='tooltrust' if r['arm']=='joint' else r['arm']) for r in rows],c,'tooltrust',['resolved','requests'])])
    print(results)
if __name__=='__main__':main()
