"""Post hoc paired descriptive diagnostics. Preserve all original outcomes."""
from pathlib import Path as P
import json,csv,sys,numpy as np
from collections import Counter
root=P(sys.argv[1])
def get(f):return json.loads((root/f).read_bytes())
data=get('input.json')
cases=get('trials.json')
repos=sorted({x['repo'] for x in data})
ix=np.random.default_rng(78023).integers(0,len(repos),(20000,len(repos)))
out={}
for t in cases:
    if t['intent']==2:continue
    n,re=t['i'],t['arm']
    ok=t['state']=='pass' and t['proposal']==t['goal'] and re!='old_verb'
    out[t['model'],n,t['cat'],t['intent'],re]=int(ok)
with (root/'contrasts.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('arm relative_only control_only same difference_pp lower upper'.split())
    for arm in ('labels','annotated','no_flags','old_verb','no_intent','leaf','portfolio','id_only','direct'):
        a=np.zeros((len(repos),3),int)
        for key,v in out.items():
            if key[-1]!='relative':continue
            u=out[key[:-1]+(arm,)]
            row=a[repos.index(data[key[1]]['repo'])]
            row[0]+=1
            row[1]+=int(v>u)
            row[2]+=int(v<u)
        n,wins,loss=a.T
        lo,hi=np.percentile(100*(wins-loss)[ix].sum(1)/n[ix].sum(1),[2.5,97.5])
        w.writerow([arm,wins.sum(),loss.sum(),n.sum()-wins.sum()-loss.sum(),round(100*(wins-loss).sum()/n.sum(),4),round(lo,4),round(hi,4)])
with (root/'nominations.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['model','mode','intent','answer','count'])
    for m in ['Qwen','Gemma']:
        cnt=Counter((t['mode'],t['intent'],t['raw']) for t in map(json.loads,(root/(m+'.jsonl')).read_text().splitlines()))
        for k,v in sorted(cnt.items()):w.writerow([m,*k,v])

