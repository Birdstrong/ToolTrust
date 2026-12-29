from common66 import *
sys.path.insert(0,str(here.parent/'Study65'))
from solve65 import choose, v
def problem(keys):
 sides=[sorted({k[i] for k in keys if k[1].endswith('.py')}) for i in range(2)]
 n=max(map(len,sides))
 pages=[[] for _ in range(n*2)]
 for i,side in enumerate(sides):
    lookup={k:j+i*n for j,k in enumerate(side)}
    for k,pair in enumerate(keys):
        if pair[i] in lookup:pages[lookup[pair[i]]].append(k)
 need=sum(1<<k for k,row in enumerate(keys) if row[1].endswith('.py'))
 return sides,pages,need
arms66=('commit','greedy','multi_start','leaf_unit','dual_leaf','leaf','exact_unit','exact','bulk','filtered')
def plan(keys,a):
 sides,ps,x=problem(keys)
 if not x:return [],0,0
 m=v.masks(ps);n=len(ps)//2
 w=[1 if a.endswith('_unit') else 2*len(keys)+1+len(p) for p in ps]
 if a in ['bulk','filtered']:return [-1],1,len(keys) if a=='bulk' else x.bit_count()
 if a=='commit':s=list(range(len(sides[0])))
 elif a=='dual_leaf':
    l=choose('leaf',m,w,x)
    r=[(j+n)%(2*n) for j in choose('leaf',m[n:]+m[:n],w[n:]+w[:n],x)]
    s=min([l,r],key=lambda s:sum(w[i] for i in s))
 else:s=choose('fast' if a.startswith('exact') else 'leaf' if a.startswith('leaf') else a,m,w,x)
 for j in s:x&=~m[j]
 assert x==0
 return s,len(s),sum(len(ps[i]) for i in s)

