"""Pointwise improvement over an implementable reference tree, not an oracle."""
from functools import lru_cache
def improve(order,pages,w,reference):
    k=len(order)
    rank={v:j for j,v in enumerate(order)}
    b=[]
    for t in range(k+1):
        # Only the hypothetical prefix and public incidence are visible here.
        label=lambda j:((v,rank.get(v,k)<t) for v in pages[j])
        sel,path=reference('portfolio',label)
        assert sel==sorted(order[:t])
        b.append(sum(w[j] for j in path))
    piv=[sorted(rank[i] for i in pg if i in rank) for pg in pages]
    @lru_cache(None)
    def options(l,r):
        unique={}
        for j,idx in enumerate(piv):
            points=tuple(i for i in idx if l<=i<r)
            if not points:continue
            if points not in unique or w[j]<w[unique[points]]:unique[points]=j
        return [(j,tuple(zip((l,)+tuple(x+1 for x in q),q+(r,)))) for q,j in unique.items()]
    @lru_cache(None)
    def slack(l,r):
        # Largest already-paid prefix cost still admitting a safe subtree.
        if l==r:return b[l]
        return max(min(slack(a,z) for a,z in children)-w[j] for j,children in options(l,r))
    @lru_cache(None)
    def cost(l,r,paid):
        if l==r:
            assert paid<=b[l]
            return 0,-1
        candidates=[]
        for j,bands in options(l,r):
            nxt=paid+w[j]
            if all(nxt<=slack(a,z) for a,z in bands):
                candidates.append(((r-l+1)*w[j]+sum(cost(a,z,nxt)[0] for a,z in bands),j))
        return min(candidates)
    assert slack(0,k)>=0
    value=cost(0,k,0)[0]
    assert value<=sum(b)
    def run(fetch):
        if value==sum(b):return reference('portfolio',fetch)
        l,r,p=0,k,0
        seq=[]
        while l<r:
            j=cost(l,r,p)[1]
            seq.append(j)
            p+=w[j]
            for a,yes in fetch(j):
                if a in rank:
                    if yes:l=max(l,rank[a]+1)
                    else:r=min(r,rank[a])
            assert l<=r and len(seq)<=k
        assert p<=b[l]
        return sorted(order[:l]),seq
    return run,b,value

