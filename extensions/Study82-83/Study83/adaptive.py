from functools import lru_cache
from bisect import bisect_left
def rerank(C,w,pts,hits,dominance):
    """Solve sum at a hard worst-case limit. Cache split feasibility by interval."""
    k=len(C)-1
    single=[min(P,key=lambda p:(w[p],p)) for P in hits]
    @lru_cache(None)
    def options(a,b):
        splits=[]
        for p,points in enumerate(pts):
            if not points or points[-1]<a or points[0]>=b:continue
            u=bisect_left(points,a)
            if points[u]>=b:continue
            start=a;need=0;parts=[]
            for pos in points[u:]:
                if pos>=b:break
                if start<pos:
                    gap=C[start][pos]
                    if gap>need:need=gap
                    parts.append((start,pos))
                start=pos+1
            if start<b:
                if C[start][b]>need:need=C[start][b]
                parts.append((start,b))
            splits.append((need+w[p],p,parts))
        return splits
    @lru_cache(None)
    def step(a,b,rem):
        if a==b:return 0,-1
        if b==a+1:return 2*C[a][b],single[a]
        result=(10**20,-1)
        for need,p,parts in options(a,b):
            if need>rem:continue
            spare=rem-w[p]
            val=(b-a+1)*w[p]
            for l,r in parts:val+=step(l,r,spare)[0]
            if val<result[0]:result=val,p
        assert result[1]>=0
        return result
    return step(0,k,C[0][k]),step

def necessary(C,w,pts,hits,prune=True):
    k=len(C)-1
    single=[min(P,key=lambda p:(w[p],p)) for P in hits]
    live=tuple(p for p,row in enumerate(pts) if row)
    if prune:masks=[sum(1<<p for p in g) for g in hits]
    if not k:return (0,-1),None
    cheapest=min(w[p] for p in live) if prune else 0
    @lru_cache(None)
    def step(a,b,rem):
        if a==b:return 0,-1
        if b==a+1:return 2*C[a][b],single[a]
        best=10**20;win=-1
        # If the first action avoids a subrange J, that subproblem survives undivided.
        # A proof for J costing more than rem-min(price) forces a hit.
        limit=rem-cheapest
        if prune and C[a][b]>limit:
            right=bisect_left(C[a],limit+1,a+1,b+1)
            left=a
            while left+1<right and C[left+1][right]>limit:left+=1
            bits=0
            for h in range(left,right):bits|=masks[h]
            picks=[]
            while bits:
                low=bits&-bits
                picks.append(low.bit_length()-1);bits^=low
        else:picks=live
        for p in picks:
            budget=rem-w[p]
            if budget<0:continue
            points=pts[p]
            if points[-1]<a or points[0]>=b:continue
            u=bisect_left(points,a)
            if points[u]>=b:continue
            v=bisect_left(points,b,u+1)
            if C[a][points[u]]>budget or C[points[v-1]+1][b]>budget:continue
            price=w[p]*(b-a+1)
            if price>=best:continue
            start=a
            for j in points[u:v]:
                if start<j:
                    if C[start][j]>budget:break
                    price+=step(start,j,budget)[0]
                    if price>=best:break
                start=j+1
            else:
                if start<b:price+=step(start,b,budget)[0]
                if price<best:best,win=price,p
        assert win>=0
        return best,win
    return step(0,k,C[0][k]),step


