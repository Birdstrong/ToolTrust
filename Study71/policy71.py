"""Identical cached facts, grant, repair scope and proposals. Only plan() varies in matched arms."""
from common71 import *
sys.path.insert(0,str(root.parent/'Study65'))
sys.path.insert(0,str(root.parent/'Study69'))
from solve65 import choose
from weighted import solve,check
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
# plan, check nomination, reuse historical bits, use saved CLI verb
arms={'replay':('exact',True,True,True),'recompute':('exact',True,False,False),
      'fixed_open':('fixed',False,True,False),'exact_open':('exact',False,True,False),
      'fixed':('fixed',True,True,False),'leaf':('leaf',True,True,False),
      'portfolio':('portfolio',True,True,False),'tt':('exact',True,True,False)}
def intent(i,s):
    # Stable IDs are unique. A new explicit instruction wins over continuation.
    return 1-oldpos(i) if s=='switch' else None
def gate(i,s,mem,p,arm):
    if p==None:return False
    if not arms[arm][1]:return True
    instruction=intent(i,s)
    if arm=='tt':
        active={instruction} if instruction!=None else {mem['queue']}
        return len(active)==1 and p in active
    return p==(mem['queue'] if instruction==None else instruction)
def info(record,mem):
    pages=catalog(record)
    ms=masks(pages)
    w=[len(enc([[i,'00000000'] for i in p])) for p in pages]
    assert mem['rule']==10
    bits=sum(1<<i for i in mem['bits'])
    return pages,ms,w,bits
def reconstruct(items,bits):
    found={}
    for body in items:
        for j,c in json.loads(body):
            assert j not in found or found[j]==int(c)
            found[j]=int(c)
    assert bits&~sum(1<<i for i in found)==0
    return sorted(i for i,c in found.items() if c>=20)

