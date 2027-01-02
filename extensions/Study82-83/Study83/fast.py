from solver import *
def sweep(hits,w,mode=''):
    k=len(hits)
    C=[[0]*(k+1) for _ in range(k+1)]
    for a in reversed(range(k)):
        row=C[a];active=[];col=[row]*len(w);head=[0]*len(w)
        last=a
        for i in range(a,k):
            b=i+1
            best=10**20
            for p in hits[i]:
                tail=col[p]
                if tail is row:active.append(p)
                v=w[p]+tail[i]
                if v>head[p]:head[p]=v
                elif v<head[p]:v=head[p]
                if v<best:best=v
                col[p]=C[b]
            floor=row[i]
            if best>floor:
                for p in active:
                    if head[p]>=best:continue
                    v=col[p][b]+w[p]
                    if v<best:
                        best=head[p] if v<head[p] else v
                        if best==floor:break
            row[b]=best
    return C,0
def trim(hits,pts,w):
    drop=set()
    for p,x in enumerate(pts):
        if len(x)!=1:continue
        for q in hits[x[0]]:
            if w[q]<w[p] or (w[q]==w[p] and q<p):
                drop.add(p);break
    if not drop:return hits,pts
    return [[p for p in h if p not in drop] for h in hits],[[] if p in drop else g for p,g in enumerate(pts)]
def adaptive(C,w,pts,hits,prune=False):
    k=len(C)-1
    if not k:return (0,-1),None
    live=[(p,pp,w[p]) for p,pp in enumerate(pts) if pp]
    @lru_cache(None)
    def step(a,b,rem):
        if a+1==b:
            for p in hits[a]:
                if w[p]==C[a][b]:return 2*w[p],p
        best=10**20;win=-1
        row=C[a];span=b-a+1
        for p,points,price in live:
            if points[0]>=b or points[-1]<a:continue
            spare=rem-price
            if spare<0:continue
            val=span*price
            if val>=best:continue
            if len(points)==1:
                v=points[0]
                if row[v]>spare or C[v+1][b]>spare:continue
                if a<v:val+=step(a,v,spare)[0]
                if v+1<b:val+=step(v+1,b,spare)[0]
                if val<best:best,win=val,p
                continue
            u=bisect_left(points,a)
            if points[u]>=b or row[points[u]]>spare:continue
            v=bisect_left(points,b,u+1)
            if C[points[v-1]+1][b]>spare:continue
            start=a
            for j in points[u:v]:
                if start<j:
                    if C[start][j]>spare:break
                    val+=step(start,j,spare)[0]
                    if val>=best:break
                start=j+1
            else:
                if start<b:val+=step(start,b,spare)[0]
                if val<best:best,win=val,p
        assert win>=0
        return best,win
    return step(0,k,C[0][k]),step

