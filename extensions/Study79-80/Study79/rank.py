"""All functions use only page positions, retained rank and posted prices."""
from math import log2
from functools import lru_cache
from bisect import bisect_left
from weighted import solve,check
BASE=('mid','ratio','entropy','cheap')
def tree(order,pages,prices):
    k=len(order)
    ranks={i:j for j,i in enumerate(order)}
    pivots=[tuple(sorted(ranks[i] for i in pg if i in ranks)) for pg in pages]
    masks=[sum(1<<i for i in pg) for pg in pages]
    wanted=sum(1<<i for i in order)
    full,w=solve(masks,prices,wanted)
    check(masks,prices,wanted,full,w)
    static=sum(prices[j] for j in full)
    # [lo,hi] contains possible prefix lengths. Rank r distinguishes r and r+1.
    @lru_cache(None)
    def options(lo,hi):
        # Identical splits are interchangeable even when prices differ.
        best={}
        for j,p in enumerate(pivots):
            q=p[bisect_left(p,lo):bisect_left(p,hi)]
            if q and (q not in best or prices[j]<prices[best[q]]):best[q]=j
        return [(j,tuple(zip((lo,)+tuple(x+1 for x in q),q+(hi,)))) for q,j in best.items()]
    @lru_cache(None)
    def calc(mode,lo,hi):
        # (maximum bytes, sum over boundaries, next page, continuation)
        if lo==hi:return 0,0,-1,''
        n=hi-lo+1
        choices=options(lo,hi)
        if mode in BASE:
            def key(opt):
                j,bands=opt
                widths=[b-a+1 for a,b in bands]
                left=max(widths)
                price=prices[j]
                if mode=='mid':value=left
                elif mode=='cheap':value=price
                elif mode=='ratio':value=price/(n-left)
                else:value=price/(log2(n)-sum(x*log2(x) for x in widths)/n)
                return value,left,price,j
            choices=[min(choices,key=key)]
        if mode=='base':
            return min((calc(m,lo,hi)[:2]+(-1,m) for m in BASE))
        child='base' if mode=='roll' else mode
        def score(j,bands):
            sub=[calc(child,a,b) for a,b in bands]
            return prices[j]+max(z[0] for z in sub),n*prices[j]+sum(z[1] for z in sub),j,child
        return min((score(*opt) for opt in choices),key=lambda v:(v[1],v[0],v[2]) if mode=='mean' else v)
    plans={m:calc(m,0,k)[:2] for m in BASE+('roll','exact','mean')}
    plans['static']=(static,static*(k+1))
    # Even allow the competing uniform-mean-optimal tree as a control.
    best=min(BASE+('roll','mean','static'),key=plans.get)
    plans['portfolio']=plans[best]
    def predict(mode,fetch):
        if mode=='portfolio':mode=best
        seen=[]
        if mode=='static':
            facts={}
            for j in full:
                seen.append(j)
                facts.update(fetch(j))
            return [i for i in sorted(order) if facts[i]],seen
        lo,hi=0,k
        while lo<hi:
            _,_,j,child=calc(mode,lo,hi)
            if mode=='base':
                mode=child
                continue
            seen.append(j)
            for i,ok in fetch(j):
                if i in ranks:
                    if ok:lo=max(lo,ranks[i]+1)
                    else:hi=min(hi,ranks[i])
            assert lo<=hi and len(seen)<=k
            mode=child
        return sorted(order[:lo]),seen
    return plans,best,predict

