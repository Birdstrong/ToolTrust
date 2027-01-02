"""Post hoc matched-state mechanism audit, not a new longitudinal arm.
Replay the same incoming state across a rule change. Drop information only
in diagnostic copies, never in the observed arm. No new model calls.
"""
import sys,csv,json
from collections import defaultdict
from pathlib import Path
from online import minimum

src,out=map(Path,sys.argv[1:3])
data=json.loads(src.read_bytes())
runs=defaultdict(list)
for r in csv.DictReader((out/'trials.csv').open()):
    if r['cap']=='512':runs[r['repo'],int(r['episode']),r['arm']].append(r)
summary=defaultdict(list)
with (out/'switches.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('repo episode arm step from_cut to_cut changed_if_old_rule full_cost verdict_cost completed_facts_cost facts_cost full_possible verdict_possible completed_facts_possible facts_possible'.split())
    for (name,ep,arm),entries in runs.items():
        rev=data[name][64*ep:64*ep+64]
        exact={};completed_facts=set()
        low,high={},{}
        for j,(_,files) in enumerate(rev[:16]):
            for p,x in files:
                if x>=10:low[j,p]=10
                else:high[j,p]=9
        for t,r in enumerate(entries):
            a=int(r['threshold'])
            rows=[(j,p,x) for j in range(t,t+16) for p,x in rev[j][1]]
            idx=list(dict.fromkeys(p for j,p,x in rows))
            n=max(len(idx),16)
            ms=[0]*(2*n)
            prices=[1]*(2*n)
            for i,(j,p,x) in enumerate(rows):
                for col in [j-t,n+idx.index(p)]:
                    ms[col]|=1<<i
                    prices[col]+=len(str(i))+14
            if t in [16,32,48]:
                old=int(entries[t-1]['threshold'])
                full=(1<<len(rows))-1
                # Every prior successful report contributes TRUE/FALSE
                # inequalities for its live rows, with all thresholds retained.
                need=sum(1<<i for i,(j,p,x) in enumerate(rows) if low.get((j,p),0)<a<=high.get((j,p),10**12))
                raw=sum(1<<i for i,(j,p,x) in enumerate(rows) if (j,p) not in exact and high.get((j,p),10**12)>=a)
                partial=need & ~sum(1<<i for i,(j,p,x) in enumerate(rows) if (j,p) in completed_facts)
                costs=[minimum(ms,prices,b)[1] for b in (full,need,partial,raw)]
                assert costs[-1]==int(r['optimum']) and costs[0]>=costs[1]>=costs[2]>=costs[3]
                outcomes=[int(c<=512) for c in costs]
                diff=int(any((x>=old)!=(x>=a) for _,_,x in rows))
                w.writerow([name,ep,arm,t,old,a,diff,*costs,*outcomes])
                summary[arm].append([diff,*costs,*outcomes])
            for pg in json.loads(r['pages']):
                for i,(j,p,x) in enumerate(rows):
                    if ms[pg]>>i&1:
                        exact[j,p]=x
                        if r['eligible']=='1':completed_facts.add((j,p))
            if r['eligible']=='1':
                for j,p,x in rows:
                    if x>=a:low[j,p]=max(a,low.get((j,p),0))
                    else:high[j,p]=min(a-1,high.get((j,p),10**12))
for arm,X in summary.items():
    assert len(X)==234
    print(arm,len(X),list(map(sum,zip(*X))))


