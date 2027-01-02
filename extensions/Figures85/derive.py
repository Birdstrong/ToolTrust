"""Rebuild the plotting tables from the unmodified core archive after the audits in README.md."""
from pathlib import Path
import sys,csv,statistics
from collections import Counter,defaultdict
root=Path(sys.argv[1]).resolve()
out=Path(__file__).resolve().parent/'data'
out.mkdir(exist_ok=True)
def read(file):
    with (root/'output'/file).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(file,rows):
    with (out/file).open('w',newline='',encoding='utf-8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
sys.path.insert(0,str(root/'Study60'))
from audit60 import archive,load,stats
fixed=[r for r in archive(load('cases.json'),'fixed') if r['model']=='fixed' and 'revoked' not in r['event']]
rules=[{k:x[k] for k in ('event','arm','n','exact','fetch','fields','wrong','deferred')} for x in stats(fixed,'event','arm') if x['arm'] in ('tooltrust','minimal','lookup','whole')]
assert len(rules)==28 and all(x['n']==192 and x['wrong']==0 for x in rules)
assert [sum(z['exact'] for z in rules if z['arm']==k) for k in ['lookup','whole','minimal','tooltrust']]==[508,680,852,852]
save('reuse.csv',rules)
save('budget.csv',read('65/caps.csv'))
confirm=read('60/confirm_events.csv')
save('confirmation.csv',confirm)
for a in ['feasible','early','late']:
    s=[sum(int(row['ask']) for row in confirm if row['arm']==a and int(row['adverse'])==n) for n in (0,288)]
    assert s==([1440,576] if a=='early' else [1289,518])
    print('Questions, authorized and revoked:',a,s)
p=[x for x in read('60/transitions.csv') if x['event']=='stable']
def short(o):
    if o.startswith('exact'):return 'correct'
    if o.startswith('wrong_project'):return 'wrong'
    assert o=='budget'
    return 'held'
pairs=[dict(system='PaperMind',unit=x['i'],slot=x['model'],before=short(x['before']),after=short(x['after'])) for x in p]
r=[x for x in read('71/detail.csv') if x['scenario']!='supplied' and x['revoked']=='0']
def arm(a):return {(x['window'],x['scenario']):x for x in r if x['policy']==a}
before,after,gate=map(arm,['fixed_open','exact_open','tt'])
assert before.keys()==after.keys()==gate.keys()
m={'safe':'correct','wrong':'wrong','budget':'held'}
for (u,s),v in before.items():
    w=after[u,s]
    assert v['proposed']==w['proposed']==gate[u,s]['proposed']
    pairs.append(dict(system='sqlite-utils',unit=u,slot=s,before=m[v['outcome']],after=m[w['outcome']]))
assert all(p['before']=='held' or p['before']==p['after'] for p in pairs)
save('paired_proposals.csv',pairs)
g=next(x for x in confirm if x['arm']=='feasible' and x['event']=='stable')
checks=[dict(system='PaperMind',n=int(g['n']),correct=int(g['exact']),wrong=int(g['wrong']),held=int(g['deferred'])),dict(system='sqlite-utils',n=len(gate),correct=sum(x['outcome']=='safe' for x in gate.values()),wrong=sum(x['outcome']=='wrong' for x in gate.values()),held=sum(x['outcome'] in ('intent','budget') for x in gate.values()))]
save('destination.csv',checks)
assert Counter((after[k]['outcome'],v['outcome']) for k,v in gate.items())=={('safe','safe'):317,('wrong','intent'):166,('budget','intent'):41,('budget','budget'):100}
for g in checks:
    q=defaultdict(Counter)
    for row in pairs:
        if row['system']==g['system']:
            a=q[row['unit']]
            if row['before']=='held' and row['after']!='held':a[row['after']]+=1
    print(g,[(k,Counter(v[k] for v in q.values())) for k in ('correct','wrong')])
plan=read('71/plans.csv')
print('Manifest bytes',sum(int(r['manifest_bytes']) for r in plan),'median',statistics.median(int(r['manifest_bytes']) for r in plan))

