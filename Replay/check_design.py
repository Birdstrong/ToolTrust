"""Design checks and retrospective sensitivities. Run after mechanisms.py."""
from pathlib import Path
from collections import defaultdict, Counter
import csv, json, hashlib, random
import numpy as np
from papermind import decide
from replay import run

root=Path(__file__).resolve().parent
def load(n): return json.loads((root/n).read_bytes())
def rows(n):
    with (root/n).open(newline="") as f: return list(csv.DictReader(f))

def coherent_read():
    # Equality test. Two truthful reads can form a third, never active state.
    states=[(0,0),(1,1),(0,1)]
    observations=[(0,0,0),(1,1,1)]  # revision, field, value
    def evaluate(obs):
        if len({rev for rev,_,_ in obs})!=1: return None
        answers={a==b for a,b in states if all((a,b)[j]==v for _,j,v in obs)}
        return answers.pop() if len(answers)==1 else None
    assert evaluate(observations) is None
    assert evaluate([(0,k,v) for _,k,v in observations]) is False
    assert all(evaluate([(rev,0,rev),(rev,1,rev)]) is True for rev in (0,1))
    print("Mixed-revision example: defer. Both coherent snapshots: equal.")

def provenance():
    x=load('sampling.json')
    assert len(set(x['prior']))==len(x['prior']) and len(set(x['pool']))==len(x['pool'])
    pool=sorted(set(x['pool'])-set(x['prior']))
    assert len(pool)==2370
    random.Random(82014).shuffle(pool)
    assert pool[:1200]==x['picked']
    assert [hashlib.sha256(json.dumps([i,r]).encode()).hexdigest()
            for i,r in zip(pool,load("features.json"))]==x['feature_hashes']
    print("Sampling: 2370 -> 1200 derived ranks. Original freeze manifest entries:",len(load("lock.json")))

def retail():
    grouped=defaultdict(dict)
    data=rows("retail_pairs.csv")
    assert Counter((r['arm'],r['outcome']) for r in data)==Counter(
        (r['arm'],r['outcome']) for r in rows('retail.csv') if r['arm'] in {'adapter','raw','rebind','source_bind'})
    for r in data:
        key=r['customer'],r['model'],r['branch']
        grouped[key][r['arm']]=(r['proposal'],r['outcome'])
    assert len(grouped)==152 and len(data)==608
    assert len({r['proposal'] for r in data})==152
    shifts=Counter()
    changes=Counter()
    for (c,m,b),g in grouped.items():
        assert len({i for i,v in g.values()})==1 and len(g)==4
        assert g['source_bind']==g['rebind']
        u,v=g['adapter'][1],g['rebind'][1]
        shifts[u,v]+=1
        changes[c]+=int(v=='exact')-int(u=='exact')
    assert len(changes)==38 and sum(changes.values())==36 and Counter(changes.values())=={1:13,2:12,0:12,-1:1}
    print("Mechanical to rebound:",shifts,"customer net changes",Counter(changes.values()))

def interval(vals,seed):
    a=np.array(vals)
    idx=np.random.default_rng(seed).integers(len(a),size=(20000,len(a)))
    return np.percentile(a[idx].mean(1)*100,[2.5,97.5]).round(2).tolist()

def paired():
    diffs=Counter()
    for r in rows("output/transcripts.csv"):
        diffs[int(r['plan'])]+=(int(r['C2']==r['truth'])-int(r['raw']==r['truth']))/3
    plans=interval([diffs[i] for i in range(86)],2101)
    files=Counter()
    for r in rows('plot_arms.csv'):
        if r['model']=='Host':
            files[int(r['id'])]+=(1 if r['policy']=='target' else -1)*int(r['status']=='exact')/3
    assert len(files)==60
    sizes=interval([files[i] for i in range(60)],521)
    delta=[]
    for rev in (False,True):
        counts=Counter()
        for y,code,opts,r,years in load("paired.json"):
            if rev:
                opts,years=opts[::-1],years[::-1]
                if r in ('AA','AB','BA','BB'): r=r[::-1]
            truth=''.join(code[int(t<y)] for t in years)
            z=[int(decide(m,y,code,opts,r,years.__getitem__)==truth) for m in ('fixed','repair')]
            counts.update(dict(zip(('fixed','repair'),z)))
            if not rev: delta.append(z[1]-z[0])
        assert counts=={"fixed":25 if rev else 29,"repair":38}
        print("Reverse order",rev,counts)
    d=[x+y for x,y in zip(delta,delta[24:])]
    rng=random.Random(3404)
    boot=sorted(sum(rng.choices(d,k=24))*100/48 for _ in range(20000))
    app=[round(boot[j],2) for j in (499,19499)]
    print("Paired estimates (pp)", [round(x,2) for x in (sum(diffs.values())*100/86,sum(files.values())*100/60,sum(d)*100/48)])
    print("Paired 95% intervals",plans,sizes,app)
    assert (plans,sizes,app)==([20.93,38.76],[17.22,27.22],[4.17,35.42])
    diff=[]
    for i,(h,t,y,g) in enumerate(load('tasks.json')):
        if g is None: continue
        a,b=[run(list(map(tuple,h)),t,y,m) for m in ('ec','look')]
        if a!=b: diff.append((i,a,b))
    print("Distinct decision/read differences",diff)
    assert len(diff)==2 and sum(a[0]!=b[0] for i,a,b in diff)==1

if __name__=='__main__':
    if not __debug__: raise RuntimeError("Enable assertions")
    coherent_read()
    provenance()
    retail()
    paired()



