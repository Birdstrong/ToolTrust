"""Independent readback, reconstruction, and paired inference. Requires NumPy and NetworkX."""
from pathlib import Path as P
import json,csv,sys,sqlite3,hashlib,collections
import numpy as np
import networkx as nx
here=P(__file__).resolve().parent
src=P(sys.argv[1])
out=P(sys.argv[2])
def read(p):return json.loads(p.read_bytes())
lock=read(out/'lock.json')
for p in [here/'refine-logs/EXPERIMENT_PLAN.md',here/'weighted.py',here/'online.py',here/'run.py',here/'audit.py',src]:
    assert lock[p.name]==hashlib.sha256(p.read_bytes()).hexdigest(),p
data=read(src)
db=sqlite3.connect((out/'runs.sqlite').resolve().as_uri()+'?mode=ro',uri=True)
assert db.execute('pragma integrity_check').fetchone()[0]=='ok'
got={k:(t,a,json.loads(s)) for k,t,a,s in db.execute('select * from queue')}
guard={(k,z):x for k,z,x in db.execute('select * from guard')}
flags={(r,e):json.loads(x) for r,e,x in db.execute('select * from history')}
print(len(got),'writes,',len(guard),'rejected update checks')
arms=['wait','density','lifetime','pack','suffix']
caps=[512,128,256,1024,2048]
def stat():return np.zeros(7,dtype=np.int64)
stats=collections.defaultdict(stat)
seen=set()
events=collections.defaultdict(dict)
window=None
cuts=0
with (out/'trials.csv').open() as f:
    for r in csv.DictReader(f):
        s=r['repo']
        ep,t,c,k=map(int,[r['episode'],r['step'],r['cap'],r['k']])
        arm=r['arm']
        key=s,ep,t,c,arm
        assert key not in seen and arm in arms and c in caps and 0<=t<=48 and 0<=ep<6
        seen.add(key)
        if window!=(s,ep,t):
            if t==0:
                caches=collections.defaultdict(set)
                rev=data[s][64*ep:64*ep+64]
                fl=[[h,p,x>=10] for h,ls in rev[:16] for p,x in ls]
                assert flags.pop((s,ep))==fl
                excluded={(h,p) for h,p,yes in fl if not yes}
            window=s,ep,t
            bound={}
            edges=[(h,p,x,a) for a,(h,ls) in enumerate(rev[t:t+16]) for p,x in ls]
            idx=list(dict.fromkeys(p for h,p,x,a in edges))
            pos={p:i+max(16,len(idx)) for i,p in enumerate(idx)}
            records=[(h,p) for h,p,x,a in edges]
            pages=collections.defaultdict(list)
            prices={}
            for i,(h,p,x,a) in enumerate(edges):
                for j in [a,pos[p]]:pages[j].append(i)
            for j,ix in pages.items():
                prices[j]=len(('['+','.join('[%d,"%08d"]'%(i,edges[i][2]) for i in ix)+']').encode())
            threshold=[20,15,25,20][t//16]
            truth=[i for i,(_,_,x,_) in enumerate(edges) if x>=threshold]
        mem=caches[c,arm]
        mem.intersection_update(records)
        need=frozenset(i for i,z in enumerate(records) if z not in excluded and z not in mem)
        assert len(mem)==int(r['cached']) and len(need)==int(r['pending']) and int(r['threshold'])==threshold
        if need not in bound:
            g=nx.DiGraph()
            g.add_nodes_from(['s','t'])
            for i in need:
                _,p,x,a=edges[i]
                b=pos[p]
                g.add_edge('s',a,capacity=prices[a])
                g.add_edge(a,b)
                g.add_edge(b,'t',capacity=prices[b])
            bound[need]=nx.minimum_cut_value(g,'s','t')
            cuts+=1
        assert bound[need]==int(r['optimum'])
        chosen=json.loads(r['pages'])
        assert len(chosen)==len(set(chosen))
        cost=sum(prices[j] for j in chosen)
        assert cost==int(r['spent'])<=c
        mem.update(records[i] for j in chosen for i in pages[j])
        ok=all(z in excluded or z in mem for z in records)
        assert ok==bool(int(r['eligible']))==(bound[need]<=c)
        if ok:
            assert cost==bound[need] and got.pop(k)==(t,1,truth)
            if c==512:
                for what in ['revoked','revision']:assert guard.pop((k,what))==0
        else:assert k not in got
        events[s,ep,t,c][arm]=int(ok)
        stats[c,arm,s]+=[1,ok,cost,cost*(not ok),int(r['metadata']),int(bool(truth) and ok),len(chosen)]
assert not got and not guard and not flags and len(seen)==13*6*49*5*5
print('Verified',len(seen),'attempts and',cuts,'distinct residual covers')
with (out/'repo.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['cap','arm','repo','tasks','safe','bytes','bytes_deferred','manifest','nonempty','pages'])
    for keys,v in sorted(stats.items()):w.writerow([*keys,*v])
boot=np.random.default_rng(77017).integers(0,13,(20000,13))
def arr(c,a):return np.array([stats[c,a,s] for s in sorted(data)])
gate=True
with (out/'summary.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('cap arm trials safe bytes deferred_bytes manifest_bytes nonempty_safe pages bytes_per_success suffix_pp lo hi suffix_only baseline_only'.split())
    for cap in caps:
        x=arr(cap,'suffix')
        best=max(arr(cap,a)[:,1].sum() for a in arms[:-1])
        for a in arms:
            b=arr(cap,a)
            diff=x[:,1]-b[:,1]
            pp=100*diff.sum()/x[:,0].sum()
            lo,hi=np.percentile(100*diff[boot].sum(axis=1)/x[boot,0].sum(axis=1),[2.5,97.5])
            wins=sum(r['suffix']>r[a] for key,r in events.items() if key[-1]==cap)
            losses=sum(r['suffix']<r[a] for key,r in events.items() if key[-1]==cap)
            bp=b[:,2].sum()/b[:,1].sum()
            line=[cap,a,*b.sum(axis=0),round(bp,3),round(pp,4),round(lo,4),round(hi,4),wins,losses]
            if cap==512:
                print(*line)
                if a!='suffix':
                    gate &= (pp>=1 and lo>0 and (b[:,1].sum()!=best or x[:,2].sum()/x[:,1].sum()<=bp))
            w.writerow(line)
print('Paper gate',bool(gate))

