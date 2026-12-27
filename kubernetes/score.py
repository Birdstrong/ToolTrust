import json,csv,itertools,hashlib
from collections import Counter
from pathlib import Path as P
rows=[];seen=set();inputs=dict(json.load(open('inputs.json')))
for l in open('live-trace.jsonl'):
 r=json.loads(l);a,e,w,s=[r[k] for k in ['arm','event','window','scope']]
 k=(a,e,w,s);assert k not in seen;seen.add(k)
 x=r['pre'];y,g=r['final'];d=y['data'];p=inputs[s]
 assert s==d['scope'] and x['uid']==y['uid']==r['first'][0]['uid']
 assert x['data']['result']=='pending'
 assert {**x['data'],'result':d['result']}==d
 assert (d['target']!=p)==(e=='remap') and (d['permit']=='no')==(e=='revoke') and (g['data']['permit']=='no')==(e=='split') and (d['status']=='disputed')==(e=='conflict') and (d['note']=='changed')==(e=='note')
 commit=d['result']!='pending';valid=e in ['stable','note']
 assert commit==(r['code']==200) and (not commit or d['result']==p)
 rows.append(dict(arm=a,event=e,window=w,scope=s,http=r['code'],valid=int(valid),exact=int(commit and valid),wrong=int(commit and not valid),miss=int(not commit and valid),gets=2 if a=='initial' else 4,patch=int(bool(r['ops']))))
assert len(rows)==384
def save(n,d):
 with open(n,'w',newline='') as f:
  o=csv.DictWriter(f,fieldnames=d[0]);o.writeheader();o.writerows(d)
save('scores.csv',rows)
out=[]
for a in ['initial','reread','version','fields']:
 b=[r for r in rows if r['arm']==a]
 assert len(b)==96
 c=dict(arm=a,**{k:sum(r[k] for r in b) for k in ['exact','wrong','miss','gets','patch']},early=sum(r['wrong'] for r in b if r['window']=='early'),late=sum(r['wrong'] for r in b if r['window']=='late'),split=sum(r['wrong'] for r in b if r['event']=='split'))
 print(c,Counter(r['http'] for r in b));out.append(c)
save('summary.csv',out)
