"""Property test on arbitrary two-view pages and equal or unequal positive byte charges."""
from solver import *
from fast import sweep,adaptive,trim
import random
rng=random.Random(83058)
for rep in range(2000):
    k=rng.randrange(13)
    n=rng.randint(1,15)
    pages=[[] for j in range(n*2)]
    for j in range(k):
        for side in (0,n):pages[side+rng.randrange(n)].append(j)
    w=[rng.randint(1,23) if rep%2 else 1 for p in pages]
    hits,pts=index(list(range(k)),pages,w)
    h,p=trim(hits,pts,w)
    C=sweep(h,w)[0]
    val,fn=adaptive(C,w,p,h)
    def gaps(a,b,q):
        piv=[a-1]+[j for j in pts[q] if a<=j<b]+[b]
        return list(zip([i+1 for i in piv],piv[1:])) if len(piv)>2 else []
    @lru_cache(None)
    def opt(a,b):
        if a==b:return 0
        return min(w[j]+max(opt(u,v) for u,v in gaps(a,b,j)) for j in range(len(w)) if gaps(a,b,j))
    @lru_cache(None)
    def avg(a,b,B):
        if a==b:return (0,-1)
        return min(((b-a+1)*w[j]+sum(avg(u,v,B-w[j])[0] for u,v in gaps(a,b,j)),j)
                   for j in range(len(w)) if gaps(a,b,j) and all(w[j]+opt(u,v)<=B for u,v in gaps(a,b,j)))
    for a in range(k+1):
        for b in range(a,k+1):assert C[a][b]==opt(a,b)
    assert val==avg(0,k,opt(0,k)),rep
    for z in range(k+1):
        a,b,rem=0,k,opt(0,k)
        while a<b:
            assert fn(a,b,rem)==avg(a,b,rem),rep
            j=fn(a,b,rem)[1];rem-=w[j]
            a,b=next((l,r) for l,r in gaps(a,b,j) if l<=z<=r)
        assert a==z and rem>=0
print('PASS 2000 generated cases, all intervals and reachable paths')

