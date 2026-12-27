import csv,itertools,json,statistics,time,functools,random,math
from pathlib import Path
from collections import Counter
data=json.loads(Path('placement.json').read_bytes())
arms=['effect','fixed','sequential','rich-first','greedy','joint','joint-greedy']
rows=[]
def play(task,mode,layout,B,arm):
    # All fields are available through the same cost-one request catalog.
    st=time.perf_counter_ns()
    sizes=task['sizes']
    obs=tuple(task['obs'])+(mode,)
    H=tuple(itertools.product(*[sorted(set(s)) for s in task['mat']],(0,1)))
    probes=[(0,),(1,),(2,)]
    if layout>=0: probes.append((layout,2))
    def outcome(h):return tuple(int(3*v>z) for v,z in zip(h,sizes))
    def target(h):
        e=outcome(h)
        return e,tuple(a^h[2] for a in e)
    def see(h,q):return tuple(h[i] for i in q)
    def groups(S,q):
        d={}
        for h in S:d.setdefault(see(h,q),[]).append(h)
        return [tuple(v) for v in d.values()]
    @functools.lru_cache(None)
    def plan(S,b):
        if len(set(map(target,S)))==1:return len(S),0,None
        best=(0,0,None)
        if b:
            for q in probes:
                g=groups(S,q)
                if len(g)<2:continue
                children=[plan(s,b-1) for s in g]
                val=sum(x[0] for x in children),-len(S)+sum(x[1] for x in children),q
                if val[:2]>best[:2]:best=val
        return best
    def edges(s):
        return len(s)**2-sum(n*n for n in Counter(map(target,s)).values())
    S=H; path=[]
    for k in range(B):
        if len(set(map(target,S)))==1:break
        useful=[q for q in probes if len(groups(S,q))>1]
        if arm=='effect' and len(set(map(outcome,S)))==1:break
        if arm=='joint':q=plan(S,B-k)[2]
        elif arm=='fixed':q=useful[0]
        elif arm in ('greedy','joint-greedy'):
            # greedy = largest immediate expected cut of discordant pairs
            # joint-greedy prefers immediate executable leaves, then edge cuts
            def score(q):
                gs=groups(S,q)
                return (sum(len(g) for g in gs if not edges(g)) if arm=='joint-greedy' else 0,-sum(len(g)*edges(g) for g in gs))
            q=max(useful,key=score)
        else:
            disputed=[j for j in range(2) if len({outcome(h)[j] for h in S})>1]
            j=disputed[0] if disputed else 2
            q=max((q for q in useful if j in q),key=len) if arm=='rich-first' else next(q for q in useful if j in q)
        if q is None:break
        path.append(q)
        S=tuple(h for h in S if see(h,q)==see(obs,q))
    e=len(set(map(outcome,S)))==1
    T=set(map(target,S))
    # Separate evaluator decodes the selected call under the actual binding.
    call=next(iter(T))[1] if len(T)==1 else None
    elapsed=(time.perf_counter_ns()-st)/1000
    correct=tuple(int(x>z//3) for x,z in zip(task['obs'],sizes))
    actual=tuple(1-a if mode else a for a in call) if call else None
    return int(e),int(actual==correct),int(call!=None and actual!=correct),len(path),sum(map(len,path)),elapsed,str(path)
rng=random.Random(5281)
for i,x in enumerate(data):
 for mode,layout,B in itertools.product(range(2),[-1,0,1],[1,2,3]):
    order=arms.copy();rng.shuffle(order)
    for arm in order:rows.append([i,x['tool'],mode,layout,B,arm,*play(x,mode,layout,B,arm)])
with open('joint.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('pair tool mode layout budget arm identified exact wrong requests fields us path'.split());w.writerows(rows)
assert not any(r[8] for r in rows)
for l in [-1,0,1]:
 for b in [1,2,3]:
    for a in arms:
        v=[r for r in rows if r[3:6]==[l,b,a]]
        print(l,b,a,*[sum(r[k] for r in v) for k in [6,7,8,9,10]],round(statistics.median(r[11] for r in v),1))
# Equal weight per file pair over both bundled layouts and both encodings.
import sys
sys.path.insert(0,'run/tools/Lib/site-packages')
import numpy as np
rng=np.random.default_rng(5281)
for a in ['sequential','rich-first','greedy','joint-greedy']:
 delta=np.zeros(len(data))
 for r in rows:
    if r[3]>=0 and r[4]==2:delta[r[0]]+=(int(r[5]=='joint')-int(r[5]==a))*r[7]/4
 print(a,delta.mean(),np.quantile(delta[rng.integers(0,len(data),(10000,len(data)))].mean(1),[.025,.975]),Counter(delta))
