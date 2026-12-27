import csv,sqlite3,json,hashlib,ast,statistics,itertools,collections
from pathlib import Path
for f,h in json.load(open('lock.json')).items():assert hashlib.sha256(Path(f).read_bytes()).hexdigest()==h
db=sqlite3.connect('file:chain.db?mode=ro',uri=True)
years=json.load(open('years.json'))
C=list(csv.DictReader(open('chain.csv')))
assert len(C)==len({(r['library'],r['scenario'],r['arm']) for r in C})==1800
for r in C:
 i=int(r['library']);s=r['scenario'];a=r['arm'];c,y=years[i]
 if s in ['changed','offline-change']:c=4049-c
 got=dict(db.execute('select y,n from reports where id=?',(f'{i}-{s}-{a}',)))
 assert (got=={2024:y.count(2024) if c==2024 else 0,2025:y.count(2025)})==bool(int(r['exact']))
 assert bool(int(r['held']))==bool(not got)
for a in sorted({r['arm'] for r in C}):
 v=[r for r in C if r['arm']==a]
 print(a,*(sum(int(r[k]) for r in v) for k in ['exact','held','wrong','lookups','probes','calls']),round(statistics.median(float(r['total_us']) for r in v if int(r['exact']))))
D=json.load(open('placement.json'))
J=list(csv.DictReader(open('joint.csv')))
assert len(J)==len({tuple(list(r.values())[:6]) for r in J})==22680
for r in J:
 x=D[int(r['pair'])];m=int(r['mode']);l=int(r['layout']);path=ast.literal_eval(r['path'])
 assert len(path)==int(r['requests'])<=int(r['budget'])
 assert all(q in [(0,),(1,),(2,)]+([(l,2)] if l>=0 else []) for q in path)
 assert sum(map(len,path))==int(r['fields'])
 seen=set(itertools.chain(*path))
 need={j for j in range(2) if min(x['mat'][j])<=x['sizes'][j]//3<max(x['mat'][j])}
 assert int(r['identified'])==(need<=seen)
 assert int(r['exact'])==((need|{2})<=seen)
 assert not int(r['wrong'])
 if r['arm']=='joint':
    bound=1+len(need-{l})
    assert len(path)==(bound if bound<=int(r['budget']) else 0)
print('all joint decisions reproduced by closed-form bound')
for a in sorted({r['arm'] for r in J}):
 v=[r for r in J if r['arm']==a and r['layout']!='-1' and r['budget']=='2']
 print(a,*(sum(int(r[k]) for r in v) for k in ['exact','requests','fields']),round(statistics.median(float(r['us']) for r in v)))

import numpy as np
delta=collections.Counter()
for r in J:
 if r['layout']!='-1' and r['budget']=='2' and r['arm']=='sequential' and r['exact']=='0':
    delta[D[int(r['pair'])]['id']]+=1
z=np.array([delta[j]/12 for j in sorted(set(x['id'] for x in D))])
print('independent pairs',len(z),'benefiting',sum(z>0),'delta',z.mean(),'cluster CI',np.quantile(z[np.random.default_rng(5281).integers(0,60,(10000,60))].mean(1),[.025,.975]))
print('gains by codec',collections.Counter(r['tool'] for r in J if r['layout']=='0' and r['mode']=='0' and r['budget']=='2' and r['arm']=='sequential' and r['exact']=='0'))
