"""Post hoc version and presentation probes. Run after audit71.py. Swap predictions do not count as additional live writes."""
from controls71 import *
from run71 import replies
from collections import Counter,defaultdict
from statistics import median
import csv
assert __debug__
priv=len(sys.argv)>1
d=P(sys.argv[1]) if priv else root
out=d/'tables' if priv else root.parent/'output'/'71'
windows=load(d/'input.json')
for v in ('old','new'):
    states=load(d/('control_'+v+'.json'))
    assert len(states)==208
    for i,x in enumerate(windows):
        sel=[k for k,row in enumerate(x['rows']) if row[2]>=20]
        assert states[i][oldpos(i)]==[enc(sel).decode(),None if v=='old' else 'pending',1]
        assert states[i][1-oldpos(i)]==['previous','pending',1]
orig=replies(d);swap={}
for m in ('Qwen','Gemma'):
    for line in (d/(m+'-swap.jsonl')).read_bytes().splitlines():
        r=json.loads(line)
        i,s=r['i'],r['case']
        assert model(i)==m and r['prompt']==swapped(i,s) and (i,s) not in swap
        swap[i,s]=1-'AB'.index(r['answer']) if r['answer'] in ('A','B') else None
assert orig.keys()==swap.keys()
with (out/'plans.csv').open() as f:plans=list(csv.DictReader(f))
with (out/'swap.csv').open('w',newline='') as ff:
    wr=csv.writer(ff)
    wr.writerow('catalog order n first_card same_target added_safe added_wrong'.split())
    for cat in ['stable','renamed','switch','all']:
        for o,resp in enumerate([orig,swap]):
            c=Counter()
            for (i,s),p in resp.items():
                if cat not in ('all',s):continue
                c['n']+=1
                c['first']+=p==o
                c['same']+=orig[i,s]==swap[i,s]!=None
                if p!=None and int(plans[i]['exact'])<=512<int(plans[i]['fixed']):
                    c['gain' if p==(oldpos(i)^(s=='switch')) else 'wrong']+=1
            wr.writerow([cat,o,c['n'],c['first'],c['same'],c['gain'],c['wrong']])
with (out/'detail.csv').open() as f:
    dt=list(csv.DictReader(f))
with (out/'latency.csv').open('w',newline='') as ff:
    wr=csv.writer(ff);wr.writerow('arm n plan_us read_us write_us local_us'.split())
    for a in ('leaf','portfolio','tt'):
        completed=[r for r in dt if r['scenario']!='supplied' and r['policy']==a and r['outcome']=='safe']
        wr.writerow([a,len(completed)]+[round(median(int(r[x+'_ns']) for r in completed)/1000,2) for x in ['plan','read','write','total']])
print('Manifest bytes, build us, populate us:',sum(int(r['manifest_bytes']) for r in plans),*[median(int(r[c]) for r in plans)/1000 for c in ['manifest_ns','populate_ns']])
print('PASS paired command control and swaps')

