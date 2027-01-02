"""Use Study69's sparse Python code to verify every real-stream optimum.
Execute in results/. Supply the parent containing the Study directories as argv[1]."""
from make import *
import csv,collections,statistics
base=P(sys.argv[1]).resolve()
sys.path[:0]=[str(base/d) for d in ('Study69','Study65')]
from weighted import solve,check
from solve65 import choose
def rd(n):
    with open('qpc/'+n+'.csv') as f:return list(csv.DictReader(f))
def verify(stream):
    name=stream.__name__
    rows=rd(name+'_cost')
    assert sha(name+'_cost.csv')==sha('qpc/'+name+'_cost.csv')
    results=[];mistakes=0
    for label,n,edges,states in stream():
        for t,(active,w) in enumerate(states):
            # Reduce the vertex array to endpoints with an unresolved incident record.
            left=sorted({edges[e][0] for e in active});right=sorted({edges[e][1] for e in active})
            k=max(len(left),len(right))
            pos={u:i for i,u in enumerate(left)}|{u:i+k for i,u in enumerate(right)}
            masks=[0]*(2*k);prices=[1]*(2*k)
            for v,j in pos.items():prices[j]=w[v]
            bits=0
            for z,e in enumerate(sorted(active)):
                u,v=edges[e];masks[pos[u]]|=1<<z;masks[pos[v]]|=1<<z;bits|=1<<z
            a,dual=solve(masks,prices,bits)
            check(masks,prices,bits,a,dual);value=sum(prices[x] for x in a)
            row=rows[len(results)]
            assert row['name']==label and int(row['step'])==t and int(row['cost'])==value
            # Archive-scale heuristic diagnostics up to 64 disputed records, without timing.
            leaf=''
            if len(active)<=64:
                sel=choose('leaf',masks,prices,bits)
                pending=bits
                for j in sel:pending&=~masks[j]
                assert not pending
                leaf=sum(prices[j] for j in sel)
                assert leaf>=value
                mistakes+=int(leaf>value)
            results.append([label,t,len(active),value,leaf])
    assert len(results)==len(rows)
    with open('check_'+name+'.csv','w',newline='') as h:
        writer=csv.writer(h);writer.writerow(['trace','state','disputed','optimum','leaf_cost_le64']);writer.writerows(results)
    print(name,len(results),'verified, Leaf nonminimal',mistakes,'of',sum(a[-1]!='' for a in results),flush=True)
assert __debug__
assert sha('cohort.json')==sha(base/'Study69/cohort.json')
for group in [git,lit]:
    verify(group)
for group in ('git','lit','stress'):
    a=[x for x in rd('traces') if x['group']==group]
    assert sha(group+'_cost.csv')==sha('qpc/'+group+'_cost.csv')
    print(group,'unchanged guard_skip solves',*[sum(int(r[k]) for r in a) for k in ['identical','guard_skip','solves']])
    if group=='stress':continue
    for k in ('all','init','refresh'):
        print(k,*(round(sum(float(r[k+'_'+sub+'_us']) for r in a),3) for sub in ('local','best','cold')))
    print('win traces',sum(float(r['all_gain_pct'])>0 for r in a),'of',len(a))
    print('min LOO',min(100*(1-sum(float(r['all_local_us']) for r in a if r['cluster']!=q)/sum(float(r['all_best_us']) for r in a if r['cluster']!=q)) for q in set(r['cluster'] for r in a)))
print('PASS')

