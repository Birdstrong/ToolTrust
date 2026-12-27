from pathlib import Path as P
import json,random,csv,collections,sys
meta=json.loads(P('crossref.json').read_text())
ids=sorted(meta);random.Random(411).shuffle(ids)
old=set(ids[:96])
for i in range(48):old.add(next(k for k in ids[96+i:] if meta[k][1]>=[2020,2022,2024][i%3]))
assert not old.intersection(ids[176:])
log=list(map(json.loads,open('events.jsonl')))
props={(m,i):(y,pair,a) for m,i,y,pair,codes,opt,a,*_ in map(json.loads,open('proposals.jsonl'))}
assert len(props)==64
assert len(log)==len({(x['model'],x['i'],x['arm']) for x in log})==448
A=collections.defaultdict(dict)
metrics=collections.defaultdict(collections.Counter)
for x in log:
 m,i,p=x['model'],x['i'],x['arm']
 assert props[m,i]==(x['y'],x['pair'],x['a'])
 assert x['pair']==ids[176+2*i:178+2*i] and x['y']==[2020,2022,2024][i%3]
 assert len(x['db'])==1+(x['status']!='PENDING')
 assert x['ok']==(x['status']=='APPROVED')
 assert x['ok'] or not x['actual']
 t=metrics[p]
 t['events']+=len(x['db']);t['matched']+=int(x['db']==x['redis'])
 if i>=24:
  assert not x['ok'] and not x['actual']
  t[x['status']]+=1
  continue
 truth=sorted(k for k in x['pair'] if meta[k][1]>=x['y'])
 exact=x['ok'] and truth==x['actual']
 t['exact']+=exact;t['wrong']+=x['ok'] and not exact;t['held']+=not x['ok']
 t['reads']+=x['reads'];t['items']+=len(x['actual']);t['nonempty']+=bool(x['actual']) and exact;t[m]+=exact
 A[p][m,i]=(int(exact),x['actual'],x['z'],x['reads'])
assert all(len(v)==48 for v in A.values())
fields='exact wrong held reads items nonempty Qwen Gemma REJECTED PENDING events matched'.split()
with open('recomputed.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['policy']+fields);print(fields)
 for p,t in metrics.items():
  row=[p]+[t[k] for k in fields];w.writerow(row);print(*row)
print('bounds=repair',A['bounds']==A['repair'])
d=[sum(A['repair'][m,i][0]-A['fixed'][m,i][0] for m in ('Qwen','Gemma')) for i in range(24)]
rng=random.Random(3404)
b=sorted(sum(rng.choices(d,k=24))*100/48 for _ in range(20000))
print('paired changes by DOI pair',collections.Counter(d),'95% percentile CI',b[499],b[19499])
print('events',sum(len(x['db']) for x in log),sum(len(x['redis']) for x in log))
print('distinct',len({k for x in log for k in x['db']}))

assert sum(len(x['db']) for x in log)==723
assert all(x['db']==x['redis'] for x in log)
assert len({k for x in log for k in x['db']})==723
