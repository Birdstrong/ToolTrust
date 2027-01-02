"""Reconstruct the masks and independently check every plan and stored output."""
import csv,json,sys,hashlib,sqlite3,itertools,statistics
from pathlib import Path
from collections import defaultdict
import networkx as nx
import numpy as np
from planner import nested
here=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else here.parent
out=Path(sys.argv[2]) if len(sys.argv)>2 else root/'output/76'
lock=json.loads((out/'inputs.json').read_bytes())
for f in ['Study64/new.json','Study69/cohort.json','Study61/variable.py','Study65/solve65.py','Study69/weighted.py']:
    p=root/f
    assert lock[p.name]==hashlib.sha256(p.read_bytes()).hexdigest(),f
for f in ['planner.py','protocol.md','run.py']:
    assert lock[f]==hashlib.sha256((here/f).read_bytes()).hexdigest()
db=sqlite3.connect((out/'reports.sqlite').resolve().as_uri()+'?mode=ro',uri=True)
stored={k:(c,json.loads(a)) for k,c,a in db.execute('select * from outputs')}
assert db.execute('pragma integrity_check').fetchone()[0]=='ok'
rows=list(csv.DictReader((out/'pairs.csv').open()))
arms=['old_C2','Leaf','portfolio','swap','nested']
groups=defaultdict(dict)
for r in rows:
    key=tuple(int(r[k]) for k in ['source','batch','first','next'])
    assert r['arm'] not in groups[key]
    groups[key][r['arm']]=r
def bound(edges):
    # Independent reference using max flow with different vertex labels and scale.
    g=nx.DiGraph()
    g.add_nodes_from(['s','t'])
    for phase,E in enumerate(edges):
        for a,b in E:
            g.add_edge((phase,a),(phase,b),capacity=10000)
            g.add_edge('s',(phase,a),capacity=[101,1][phase])
            g.add_edge((phase,b),'t',capacity=[101,1][phase])
    for i in range(48):
        u,v=((1,i),(0,i)) if i<24 else ((0,i),(1,i))
        g.add_edge(u,v,capacity=10000)
        if g.has_edge('s',(0,i)):g.add_edge('s',(1,i),capacity=1)
        if g.has_edge((0,i),'t'):g.add_edge((1,i),'t',capacity=1)
    return divmod(nx.minimum_cut_value(g,'s','t'),101)
def match(E):
    g=nx.Graph()
    g.add_edges_from(E)
    return len(nx.bipartite.maximum_matching(g,top_nodes={a for a,b in E}))//2
dois=set()
for s,path,n in [(64,'Study64/new.json',120),(69,'Study69/cohort.json',176)]:
    data=json.loads((root/path).read_bytes())
    assert len(data)==n
    ids=[d.lower() for r in data for d in r['doi']]
    print(s,'records, unique, overlap with previous cohort',len(ids),len(set(ids)),len(dois&set(ids)))
    dois.update(ids)
    for i,r in enumerate(data):
        order=sorted(range(96),key=r['doi'].__getitem__)
        e=[(j//4,24+order.index(j)//4) for j in range(96)]
        for a,b in itertools.permutations((2021,2023,2025),2):
            E,F=[{e[j] for j,y in enumerate(r['year']) if y in [k-1,k]} for k in (a,b)]
            vals=groups[s,i,a,b]
            assert set(vals)==set(arms)
            k,t=bound([E,F])
            assert k==match(E)
            pool=match(E|F)
            for arm,x in vals.items():
                assert int(x['topic'])==r['topic']
                p,q=[set(json.loads(x[f])) for f in ['first_plan','next_plan']]
                assert not p&q and p|q<=set(range(48))
                assert k==len(p)==int(x['k1']) and pool==int(x['pooled'])
                assert all(p.intersection(edge) for edge in E)
                R={edge for edge in F if not p.intersection(edge)}
                assert len(q)==int(x['k2'])==match(R) and all(q.intersection(edge) for edge in R)
                assert int(x['total'])==len(p|q)>=t>=pool
                if arm=='nested':assert int(x['total'])==t
                done=spent=0
                for c,pages in ((a,p),(b,q)):
                    if len(pages)>16: break
                    tag=f'{s}-{i}-{a}-{b}-{arm}-{c}'
                    assert stored.pop(tag)==(c,[j for j,y in enumerate(r['year']) if y>=c])
                    done+=1
                    spent+=len(pages)
                assert done==int(x['n_done']) and spent==int(x['read'])
assert not stored and len(groups)==1776
def brute():
    # Each of the nine records is settled, disputed in the first, or in the second.
    ms=[sum(1<<(3*i+j) for j in range(3)) for i in range(3)]+[sum(1<<(3*i+j) for i in range(3)) for j in range(3)]
    coverage=[0]*64
    for i in range(64):
        for j in range(6):
            if i>>j&1:coverage[i]|=ms[j]
    opt=[min(i.bit_count() for i,x in enumerate(coverage) if x&a==a) for a in range(512)]
    for a in range(512):
        eligible=[x for i,x in enumerate(coverage) if i.bit_count()==opt[a] and x&a==a]
        for b in range(512):
            if a&b:continue
            x,y=nested(ms,a,b)
            assert (len(x),len(y))==(opt[a],min(opt[b&~z] for z in eligible))
brute()
print('PASS: 19683 small graphs, 1776 independent cuts, 8880 plans, all stored screens')
with (out/'summary.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('source,arm,pairs,topics,all_pages,improved,tied,worse,saving_pct,lo_pct,hi_pct,cap_complete,cap_reads,median_ms,c2_mean_extra_ms,fallback'.split(','))
    gate=True
    for s in [64,69]:
        samples=[d for k,d in sorted(groups.items()) if k[0]==s]
        for arm in arms:
            A=np.array([int(d[arm]['total']) for d in samples])
            B=np.array([int(d['nested']['total']) for d in samples])
            topics=[int(d[arm]['topic']) for d in samples]
            means=np.bincount(topics,weights=A)
            diff=np.bincount(topics,weights=A-B)
            ix=np.random.default_rng(76017).integers(0,30,(20000,30))
            assert len(means)==30 and means.min()>0
            lo,hi=np.percentile(100*diff[ix].sum(1)/means[ix].sum(1),[2.5,97.5])
            pct=100*(A-B).sum()/A.sum()
            comp=sum(d[arm]['n_done']=='2' for d in samples)
            assert all(int(d[arm]['n_done'])<=int(d['nested']['n_done']) for d in samples)
            def total(v):return sum(int(d[arm][v]) for d in samples)
            def ms(a):return np.array([float(d[a]['actual_ms']) for d in samples])
            result=[s,arm,len(A),len(means),A.sum(),(A>B).sum(),(A==B).sum(),(A<B).sum(),round(pct,4),round(lo,4),round(hi,4),comp,total('read'),round(np.median(ms(arm)),4),round((ms('nested')-ms(arm)).mean(),4),total('fallback')]
            w.writerow(result)
            print(*result)
            if arm=='swap':gate &= bool((pct>=1 and lo>0) if s==64 else pct>0)
print('Paper gate',gate)

