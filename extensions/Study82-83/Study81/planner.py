"""Trusted descending integer ranking, ascending immutable row index on ties."""
from functools import lru_cache
from bisect import bisect_right
from rank import tree

def limits(order,ties=True):
    desc=[0] if order else []
    for x,y in zip(order,order[1:]):
        desc.append(desc[-1]+int(ties and x>y))
    guaranteed=bisect_right(desc,(desc[-1] if desc else 0)-10)
    return desc,guaranteed

def policy(order,pages,weights,ties=True):
    d,L=limits(order,ties)
    tail=order[L:]
    k=len(tail)
    rank={x:j for j,x in enumerate(tail)}
    pivots=[sorted(rank[x] for x in page if x in rank) for page in pages]
    plans,best,base=tree(tail,pages,weights)
    @lru_cache(None)
    def splits(l,r):
        opts={}
        for j,pg in enumerate(pivots):
            q=tuple(i for i in pg if l<=i<r)
            if q and (q not in opts or weights[j]<weights[opts[q]]):opts[q]=j
        return [(j,tuple(zip((l,)+tuple(i+1 for i in q),q+(r,)))) for q,j in opts.items()]
    @lru_cache(None)
    def floor(l,r):
        if l==r:return 0
        return min(weights[j]+max(floor(x,y) for x,y in sub) for j,sub in splits(l,r))
    @lru_cache(None)
    def budget(l,r,rem):
        if l==r:return (0,-1)
        opts=[]
        for j,sub in splits(l,r):
            rest=rem-weights[j]
            if all(floor(x,y)<=rest for x,y in sub):
                opts.append(((r-l+1)*weights[j]+sum(budget(x,y,rest)[0] for x,y in sub),j))
        return min(opts)
    bound=floor(0,k)
    assert bound==plans['exact'][0]
    plans['joint']=(bound,budget(0,k,bound)[0])
    assert plans['joint'][1]<=plans['exact'][1]
    def replay(mode,read):
        low,high=0,k
        used=[]
        def fetch(j):
            nonlocal low,high
            if any(low<=i<high for i in pivots[j]):
                used.append(j)
                for a,num in read(j):
                    if a not in rank:continue
                    i=rank[a]+L
                    v=num+d[i]-20
                    low=max(low,bisect_right(d,v,0,i+1)-L)
                    high=min(high,bisect_right(d,v,i)-L)
                assert 0<=low<=high<=k
            # Skip a query only when its comparisons already follow from facts.
            return [(x,rank[x]<low) for x in pages[j] if x in rank and not low<=rank[x]<high]
        if mode=='joint':
            l,r,rem=0,k,bound
            while l<r:
                j=budget(l,r,rem)[1]
                rem-=weights[j]
                for a,yes in fetch(j):
                    if yes:l=max(l,rank[a]+1)
                    else:r=min(r,rank[a])
                assert l<=r
            selection=sorted(tail[:l])
        else:
            selection,_=base(mode,fetch)
        assert low==high and selection==sorted(tail[:low])
        assert len(used)==len(set(used)) and sum(weights[j] for j in used)<=plans[mode][0]
        return sorted(order[:L]+selection),used
    return plans,replay,L,d,best

def dispatch(mem,current):
    if mem is None or mem.get('snapshot')!=current or mem.get('cut')!=10:return 'hold'
    return {'churn_desc/id_asc':'ties','churn_desc':'ordinary'}.get(mem.get('sort'),'hold')

