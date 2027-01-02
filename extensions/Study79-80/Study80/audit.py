"""Independent small-tree enumeration plus paired summaries of real windows."""
import sys,json,csv,random,statistics,hashlib,sqlite3
from pathlib import Path as P
here=P(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'Study79'))
from rank import tree
from safe import improve
from functools import lru_cache
out=P(sys.argv[1])
def test():
    rng=random.Random(80023)
    for k in range(7):
        for rep in range(30):
            n=max(1,k//2)
            pages=[[] for _ in range(n*2)]
            for i in range(k):
                pages[rng.randrange(n)].append(i)
                pages[n+rng.randrange(n)].append(i)
            w=[rng.randrange(1,12) for _ in pages]
            _,_,ref=tree(list(range(k)),pages,w)
            _,b,value=improve(list(range(k)),pages,w,ref)
            @lru_cache(None)
            def all_costs(positions):
                if len(positions)==1:return {(0,)}
                S=set()
                for j,pg in enumerate(pages):
                    buckets={}
                    for t in positions:buckets.setdefault(sum(a<t for a in pg),[]).append(t)
                    if len(buckets)<2:continue
                    costs={()}
                    for group in buckets.values():
                        costs={x+y for x in costs for y in all_costs(tuple(group))}
                    S.update(tuple(v+w[j] for v in item) for item in costs)
                return S
            assert min(sum(x) for x in all_costs(tuple(range(k+1))) if all(a<=v for a,v in zip(x,b)))==value
    print('210 exhaustive comparisons passed')
test()
d=list(csv.DictReader((out/'scores.csv').open()))
logs=[json.loads(l) for l in (out/'paths.jsonl').read_text().splitlines()]
assert len(d)==len(logs)==393
for r,(s,i,a,b,seq) in zip(d,logs):
    assert s==int(r['source']) and i==int(r['id'])
    assert sum(a)==int(r['sum0']) and sum(b)==int(r['sum1'])
    assert len(a)==len(b)==1+int(r['k']) and all(v<=u for u,v in zip(a,b))
with (out/'summary.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('study n repos boundaries cheaper_b sum0 sum1 max0 max1 actual0 actual1 wins ties losses pages0 pages1 slower_page_count median_build_ms median_extra_ms'.split())
    for s in ('80','71','74','78'):
        z=[r for r in d if r['source']==s]
        def total(c):return sum(int(x[c]) for x in z)
        wins=sum(int(x['paid0'])>int(x['paid1']) for x in z)
        loss=sum(int(x['paid0'])<int(x['paid1']) for x in z)
        line=[s,len(z),len(set(x['repo'] for x in z)),total('k')+len(z),total('improved'),*[total(c) for c in ('sum0','sum1','max0','max1','paid0','paid1')],wins,len(z)-wins-loss,loss,total('pages0'),total('pages1'),sum(int(x['pages0'])<int(x['pages1']) for x in z),*[round(statistics.median(float(x[c]) for x in z),5) for c in ('build_ms','extra_ms')]]
        w.writerow(line)
        print(*line)

