# Unchanged function bodies copied from Study65/solve65.py and Study71/policy71.py
import variable as v
from core import enc
from weighted import solve
def unit_cut(ms,left):
    # Sparse alternating paths. Keep selected left pages outside the reachable set
    # and selected right pages inside. Unit arcs carry a matching.
    n=len(ms)//2
    right={}
    for j in range(n,n+n):
        x=ms[j]&left
        while x:
            bit=x&-x;right[bit]=j-n;x^=bit
    adj=[[] for _ in range(n)]
    for i in range(n):
        x=ms[i]&left
        while x:
            bit=x&-x;adj[i].append(right[bit]);x^=bit
    match=[-1]*n
    def augment(i,seen):
        for j in adj[i]:
            if seen[j]:continue
            seen[j]=1
            if match[j]<0 or augment(match[j],seen):
                match[j]=i
                return True
        return False
    roots=[]
    for i in range(n):
        if not adj[i] or not augment(i,bytearray(n)):roots.append(i)
    reach=set(roots);rs=set()
    for i in roots:
        for j in adj[i]:
            if j in rs:continue
            rs.add(j)
            if match[j] not in reach:
                reach.add(match[j]);roots.append(match[j])
    return [i for i in range(n) if i not in reach]+[n+j for j in sorted(rs)]
def choose(arm,ms,w,left):
    if arm=='fast':
        if min(w)==max(w):return unit_cut(ms,left)
        return v.plan('cover',ms,w,left)
    if arm in ('multi_start','greedy','cover'):return v.plan(arm,ms,w,left)
    n=len(ms)//2
    if arm=='dualorder':
        a=v.plan('multi_start',ms,w,left)
        b=[(j+n)%(n+n) for j in v.plan('multi_start',ms[n:]+ms[:n],w[n:]+w[:n],left)]
        return min([a,b],key=lambda s:sum(w[j] for j in s))
    if arm!='leaf':raise KeyError(arm)
    chosen=[]
    while left:
        for i,m in enumerate(ms):
            edge=m&left
            if edge.bit_count()!=1:continue
            other=range(n,n+n) if i<n else range(n)
            j=next(k for k in other if ms[k]&edge)
            if w[j]<=w[i]:break
        else:break
        chosen.append(j);left&=~ms[j]
    return chosen+(v.plan('multi_start',ms,w,left) if left else [])
def catalog(win):
    ids=[(k,path) for k,path,_ in win['rows']]
    groups=[]
    for a in [0,1]:
        keys=sorted(set(x[a] for x in ids))
        groups.append([[i for i,x in enumerate(ids) if x[a]==key] for key in keys])
    n=max(1,len(groups[0]),len(groups[1]))
    pages=[p for g in groups for p in g+[[]]*(n-len(g))]
    return pages
def payload(win,page):
    # Fixed-width counts, no outcome side channel in the posted price.
    return enc([[i,'%08d'%win['rows'][i][2]] for i in page])
def masks(pages):
    return [sum(1<<j for j in page) for page in pages]
def select(a,ms,w,bits):
    n=len(ms)//2
    if a=='fixed':return [i for i in range(n) if ms[i]&bits],[]
    if a=='exact':return solve(ms,w,bits)
    if a=='leaf':return choose('leaf',ms,w,bits),[]
    if a=='portfolio':
        pool=[]
        for method in ('leaf','multi_start'):
            for offset in (0,n):
                plan=choose(method,ms[offset:]+ms[:offset],w[offset:]+w[:offset],bits)
                pool.append([(j+offset)%(2*n) for j in plan])
        return min(pool,key=lambda p:(sum(w[j] for j in p),len(p),p)),[]
    raise KeyError(a)
