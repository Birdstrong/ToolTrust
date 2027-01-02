"""Post hoc lower bound for every report not already witnessed by a policy.
Dependency: NetworkX. No search for a new policy or alternate primary endpoint.
"""
import json,csv,sys
from pathlib import Path
from collections import defaultdict
import networkx as nx
data=json.loads(Path(sys.argv[1]).read_bytes())
root=Path(sys.argv[2])
observed=defaultdict(list)
for r in csv.DictReader((root/'trials.csv').open()):
    if r['cap']=='512' and r['eligible']=='1':
        observed[r['repo'],int(r['episode']),int(r['step'])].append(r['arm'])
cap=512
def metadata(rev,t):
    price=defaultdict(lambda:1)
    rows=[]
    for j in range(t,t+16):
        for p,x in rev[j][1]:
            cost=14+len(str(len(rows)))
            price[p]+=cost
            price[j]+=cost
            rows.append((j,p,x,cost))
    return rows,price

def certify(rows,history,s,t):
    budget=(t-s+1)*cap
    edges=[(j,p,q) for j,p,x,q in rows if (j>=16 or x>=10) and max(0,j-15)>=s]
    minimum=sum(q for _,_,q in edges)
    if minimum>=budget:return minimum+1,'row'
    # If singletons per path or commit suffice within the interval sum, the
    # relaxation cannot certify failure. Use exact price of those pages at t.
    today=history[t]
    for view in (0,1):
        prices=[today[j] for j in {e[view] for e in edges}]
        if sum(prices)<=budget and max(prices,default=0)<=cap:return 0,'skip'
    graph=nx.DiGraph()
    graph.add_nodes_from(['source','sink'])
    path_last={}
    infinity=budget+1
    # One vertex per commit and one per ordered obligation on a path.
    for j,p,q in edges:
        if not graph.has_edge('source',j):
            price=today[j]
            graph.add_edge('source',j,capacity=price if price<=cap else infinity)
        r=max(s,j-15)
        price=min((history[u][p] for u in range(r,t+1) if history[u][p]<=cap),default=infinity)
        key=(p,j)
        last,prev=path_last.get(p,(None,0))
        assert price>=prev and key!=last
        graph.add_edge(key,'sink',capacity=price-prev)
        if last is not None:graph.add_edge(key,last,capacity=infinity)
        graph.add_edge(j,key,capacity=infinity)
        path_last[p]=(key,price)
    return nx.minimum_cut_value(graph,'source','sink'),'page'
cnt=defaultdict(int)
with (root/'page_bound.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['repo','episode','step','status','from_step','floor','budget_through_step','witnesses'])
    for repo,revs in data.items():
        for ep in range(6):
            rev=revs[ep*64:(ep+1)*64]
            history=[]
            for t in range(49):
                rows,p=metadata(rev,t)
                history.append(p)
                proofs=observed[repo,ep,t]
                status='witnessed' if proofs else 'open'
                # Work backwards over distinct release dates. No later
                # interval can force a higher demand with this same edge set.
                for s in sorted({max(0,j-15) for j,path,x,_ in rows if j>=16 or x>=10},reverse=True):
                    cost,kind=certify(rows,history,s,t)
                    if cost>(t-s+1)*cap:
                        assert not proofs
                        status=kind
                        w.writerow([repo,ep,t,status,s,cost,(t-s+1)*cap,''])
                        break
                if status in ('open','witnessed'):
                    w.writerow([repo,ep,t,status,'','','',' '.join(proofs)])
                cnt[status]+=1
print(dict(cnt))
print('Upper limit',cnt['open']+cnt['witnessed'])

