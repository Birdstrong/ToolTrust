"""Post hoc. Cheap independent lower bounds and the integer budget frontier on the same windows."""
from policy71 import *
import csv
if not __debug__:raise RuntimeError('assertions required')
d=P(sys.argv[1]) if len(sys.argv)>1 else root
out=d/'tables' if d!=root else root.parent/'output'/'71'
mem=load(d/'memory.json');data=load(d/'input.json')
rec=[]
for i,w in enumerate(data):
    pages,m,pr,left=info(w,mem[i]);n=len(m)//2
    edges=sorted((u,v) for u in range(n) for v in range(n,2*n) if m[u]&m[v]&left)
    orders=[edges,sorted(edges,key=lambda e:e[::-1]),sorted(edges,key=lambda e:min(pr[e[0]],pr[e[1]]))]
    def pack(order):
        spare=pr.copy()
        for u,v in order:
            delta=min(spare[u],spare[v])
            spare[u]-=delta;spare[v]-=delta
        return sum(pr[:n])-sum(spare[:n])
    low=max(pack(o) for seq in orders for o in [seq,seq[::-1]])
    p,cert=select('exact',m,pr,left)
    check(m,pr,left,p,cert)
    certcost=sum(pr[j] for j in p)
    upper=sum(pr[j] for j in select('portfolio',m,pr,left)[0])
    assert low<=certcost<=upper
    rec.append([i,low,certcost,upper,int(low<=512<upper)])
with (out/'bounds.csv').open('w',newline='') as f:
    cw=csv.writer(f);cw.writerow('window lower minimum upper ambiguous512'.split());cw.writerows(rec)
print('N, tight, proven above cap, ambiguous, ambiguous across integer budgets, actually infeasible among those')
print(len(rec),sum(l==h for _,l,c,h,b in rec),sum(l>512 for _,l,c,h,b in rec),sum(r[-1] for r in rec),sum(h-l for _,l,c,h,b in rec),sum(c-l for _,l,c,h,b in rec))

