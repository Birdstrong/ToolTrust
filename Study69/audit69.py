"""Offline verification from public identifiers, plan witnesses and receipt hashes."""
import csv,sys,statistics as st
from sample import exclusions
from bench69 import arms,here,freeze,json,prepare,compact,body,select,check,sha,Path

from stats69 import summarize

def write(name,records):
    with (output/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
        w = csv.DictWriter(f,fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)
def load(f):
    return json.loads(f.read_bytes())
if not __debug__: raise RuntimeError('Assertions required')
archived = len(sys.argv)==1
src = here if archived else Path(sys.argv[1])
output = here.parent/'output'/'69' if archived else src/'tables'
output.mkdir(parents=True,exist_ok=True)
assert freeze()==load(src/'lock.json')
data = load(src/'raw.json')
cohort = load(here/'cohort.json')
seen,hashes = exclusions()
for i,r in enumerate(cohort):
    assert i==r['batch'] and len(r['doi'])==len(r['year'])==96
    for d,y in zip(r['doi'],r['year']):
        assert d not in seen and sha(d.encode()) not in hashes and 2020<=y<=2025
        seen.add(d)
trials = data['trials']
assert len(trials)==528 and {(t['batch'],t['cut']) for t in trials}=={(i,c) for i in range(176) for c in (2021,2023,2025)}
rows,receipts = [],[]
for t in trials:
    b,c = t['batch'],t['cut']
    r = cohort[b]
    ps,lo,m,w,bits = prepare(r,c)
    assert t['topic']==r['topic'] and t['cap']==16*st.median(w)
    assert w==[len(body(r,p)) for p in ps]
    assert set(t['arms'])==set(arms)
    for a,z in t['arms'].items():
        ids,cert = select(a,m,w,bits)
        assert z['ids']==ids and z['dual']==[list(x) for x in cert]
        if a=='sparse': check(m,w,bits,ids,cert)
        assert z['cost']==sum(w[j] for j in ids)
        touched = {k for j in ids for k in ps[j]}
        assert all(k in touched or (x>=c)==(x+1>=c) for k,x in enumerate(lo))
        assert z['flags']==''.join('B' if y>=c else 'A' for y in r['year'])
        cap_ok = z['cost']<=t['cap']
        if cap_ok:
            chosen = [d for d,y in zip(r['doi'],r['year']) if y>=c]
            receipts.append([b,c,a,b,sha(compact(chosen))])
        gap = z['cost']-t['arms']['sparse']['cost']
        assert gap>=0 and (a=='leaf' or gap==0)
        assert len(z['plan_ns'])==len(z['total_ns'])==9 and all(0<x<=y for x,y in zip(z['plan_ns'],z['total_ns']))
        rows.append(dict(topic=t['topic'],batch=b,cutoff=c,arm=a,pages=len(ids),bytes=z['cost'],gap=gap,
                         cap=t['cap'],committed=int(cap_ok),plan_ns=st.median(z['plan_ns']),total_ns=st.median(z['total_ns'])))
assert sorted(receipts)==data['receipts']
stats,groups = summarize(trials)
print(data['meta'])
print(stats)
summary=[]
for arm in arms:
    subset = [r for r in rows if r['arm']==arm]
    def total(key): return sum(r[key] for r in subset)
    def mid(key): return st.median(r[key] for r in subset)
    summary.append(dict(arm=arm,complete=len(subset),above_min=sum(r['gap']>0 for r in subset),
                        bytes=total('bytes'),pages=total('pages'),receipts=total('committed'),
                        capped_bytes=sum(r['bytes'] for r in subset if r['committed']),
                        capped_pages=sum(r['pages'] for r in subset if r['committed']),
                        sum_plan_ms=total('plan_ns')/1e6,
                        median_plan_us=mid('plan_ns')/1000,median_validation_us=mid('total_ns')/1000,
                        sum_validation_ms=total('total_ns')/1e6))
    print(summary[-1])
write('summary',summary)
write('primary',[stats])
write('topics',[dict(topic=k,leaf_ns=v[0],sparse_ns=v[1]) for k,v in sorted(groups.items())])
write('paired',rows)
print('Study69 PASS')
