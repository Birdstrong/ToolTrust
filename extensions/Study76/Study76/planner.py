"""Two announced screens. Inputs are page incidence masks and dispute bits."""
from collections import deque
from functools import reduce
from operator import or_

def union(ms, ids):
    return reduce(or_, (ms[i] for i in ids), 0)

def nested(ms, a, b):
    """Return minimum first cover and incremental second cover.
    Pay M for every first vertex and 1 per vertex ever selected.
    Left selection is sink side, right selection is source side.
    """
    m=len(ms)
    n=m//2
    M=m+1
    inf=(M+1)*m+1
    s=2*m
    t=s+1
    g=[{} for _ in range(t+1)]
    def arc(i,j,w):
        g[i][j]=w
        g[j][i]=0
    for i in range(n):
        for z,w in ((0,M),(m,1)):
            arc(s,z+i,w)
            arc(z+n+i,t,w)
        arc(m+i,i,inf)             # first left => cumulative left
        arc(n+i,m+n+i,inf)         # first right => cumulative right
        for j in range(n,m):
            e=ms[i]&ms[j]
            if e&a: arc(i,j,inf)
            if e&b: arc(m+i,m+j,inf)
    total=0
    while True:
        parent={s:-1}
        q=deque([s])
        while q and t not in parent:
            u=q.popleft()
            for v,w in g[u].items():
                if w and v not in parent:
                    parent[v]=u
                    q.append(v)
        if t not in parent: break
        x=t
        d=inf
        while x!=s:
            y=parent[x]
            d=min(d,g[y][x])
            x=y
        total+=d
        x=t
        while x!=s:
            y=parent[x]
            g[y][x]-=d
            g[x][y]+=d
            x=y
    def cover(z):
        return {i for i in range(m) if ((z+i in parent)==(i>=n))}
    f,c=cover(0),cover(m)
    assert f<=c and M*len(f)+len(c)==total
    assert not a&~union(ms,f) and not b&~union(ms,c)
    return tuple(sorted(f)),tuple(sorted(c-f))

def controls(ms,a,b,choose,solve):
    m=len(ms)
    n=m//2
    w=[1]*m
    def plan(which,pending):
        return tuple(sorted(choose(which,ms,w,pending)))
    def complete(f):
        return f,plan('fast',b&~union(ms,f))
    exact=plan('fast',a)
    yield 'old_C2',complete(exact)
    leaf=plan('leaf',a)
    yield 'Leaf' if len(leaf)==len(exact) else 'Leaf_fallback',complete(leaf if len(leaf)==len(exact) else exact)
    candidates={exact}
    for shift in (0,n):
        mm=ms[shift:]+ms[:shift]
        for sel in ('fast','leaf','multi_start','future_weight'):
            if sel=='future_weight':
                price=[1+sum(q.bit_count() for q in mm)-(b&q).bit_count() for q in mm]
                ids=solve(mm,price,a)[0]
            else:
                ids=choose(sel,mm,w,a)
            if len(ids)==len(exact):
                candidates.add(tuple(sorted((i+shift)%m for i in ids)))
    def key(p):return len(p[1]),p[0]
    best=min(map(complete,candidates),key=key)
    yield 'portfolio',best
    while True:
        nxt=best
        for i in best[0]:
            keep=set(best[0])-{i}
            need=a&~union(ms,keep)
            assert need
            for j,x in enumerate(ms):
                if i!=j and not need&~x:
                    trial=complete(tuple(sorted(keep|{j})))
                    if key(trial)<key(nxt):nxt=trial
        if len(nxt[1])>=len(best[1]):break
        best=nxt
    yield 'swap',best

