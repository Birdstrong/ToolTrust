"""Cost certificates for retesting a previously sorted selection. No content labels."""
from heapq import heappush,heapreplace
from functools import lru_cache
from bisect import bisect_left
def index(order,pages,w):
    ids={v:i for i,v in enumerate(order)}
    hits=[[] for v in order]
    pts=[]
    for p,page in enumerate(pages):
        piv=sorted(ids[v] for v in page if v in ids)
        pts.append(piv)
        for j in piv:hits[j].append(p)
    assert all(hits) and all(i>0 for i in w)
    return hits,pts
def plain(hits,w,method):
    """Exact scan, including the strong cached-gap shortcut and early stopping."""
    k=len(hits)
    C=[[0]*(k+1) for _ in range(k+1)]
    count=0
    for a in reversed(range(k)):
        row=C[a]
        last=[a]*len(w)
        head=[0]*len(w)
        active=[]
        for i in range(a,k):
            b=i+1
            for p in hits[i]:
                start=last[p]
                if start==a:active.append(p)
                v=C[start][i]
                if v>head[p]:head[p]=v
                last[p]=b
            lower=row[i]
            best=10**20

            for p in reversed(active):

                h=head[p];y=C[last[p]][b]
                v=w[p]+(h if h>=y else y)
                if v<best:
                    best=v
                    if v==lower:break
            row[b]=best

    return C,count

def lazy(hits,w,method):
    """A new right boundary only increases a page's score. Refresh the heap minimum lazily."""
    k=len(hits);count=0
    C=[[0]*(k+1) for _ in range(k+1)]
    for a in reversed(range(k)):
        last=[a]*len(w)
        head=[0]*len(w)
        heap=[]
        row=C[a]
        for i in range(a,k):
            b=i+1
            for p in hits[i]:
                start=last[p]
                if start==a:heappush(heap,(w[p],p))
                y=C[start][i]
                if y>head[p]:head[p]=y
                last[p]=b
            while True:
                bound,p=heap[0]
                h=head[p];y=C[last[p]][b]
                v=w[p]+(h if h>=y else y)

                if v==bound:break

                heapreplace(heap,(v,p))
                if heap[0][0]==v:break
            row[b]=v
    return C,count

def frontier(hits,w,method):
    """A later pivot with no larger price or closed-gap cost dominates older pivots."""
    k=len(hits);count=0
    C=[[0]*(k+1) for _ in range(k+1)]
    for a in reversed(range(k)):
        last=[a]*len(w)
        head=[0]*len(w)
        alive=[]
        row=C[a]
        for i in range(a,k):
            b=i+1
            fresh=[]
            for p in hits[i]:
                y=C[last[p]][i]+w[p]
                if y>head[p]:head[p]=y
                last[p]=b
                fresh.append((w[p],head[p],p))
            fresh.sort()
            price,cost,p=fresh[0]
            retained=[(price,cost,p)]
            for wp,hp,j in fresh[1:]:
                if hp<cost:
                    retained.append((wp,hp,j));cost=hp
            best=cost
            for wp,hp,q in alive:
                if last[q]==b:continue
                if wp>=price and hp>=retained[0][1]:continue
                if len(fresh)==2 and wp>=fresh[1][0] and hp>=fresh[1][1]:continue
                retained.append((wp,hp,q))
                if hp>=best or best==row[i]:continue
                y=C[last[q]][b]+wp

                if y<best:best=hp if hp>=y else y
            row[b]=best
            alive=retained
            count+=len(fresh)
    return C,count
def secondary(C,w,pts):
    """At the optimum budget minimize the cost sum over all feasible prefix lengths."""
    k=len(C)-1
    @lru_cache(None)
    def step(a,b,rem):
        if a==b:return 0,-1
        value=(10**20,-1)
        for p,points in enumerate(pts):
            spare=rem-w[p]
            if spare<0:continue
            u=bisect_left(points,a)
            if u==len(points) or points[u]>=b:continue
            start=a
            parts=[]
            for j in range(u,len(points)):
                i=points[j]
                if i>=b:break
                if C[start][i]>spare:break
                if start<i:parts.append((start,i))
                start=i+1
            if start<=points[min(j,len(points)-1)]<b or C[start][b]>spare:continue
            if start<b:parts.append((start,b))
            total=w[p]*(b-a+1)
            for l,r in parts:
                total+=step(l,r,spare)[0]
            if total<value[0]:value=total,p
        assert value[1]>=0
        return value
    return step(0,k,C[0][k]),step


