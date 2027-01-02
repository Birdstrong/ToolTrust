"""Independent readback, comparison to original arms, and repository-paired estimates."""
import csv,random,json,sqlite3,sys,statistics
from pathlib import Path
from collections import Counter
if not __debug__:raise SystemExit('Enable assertions')
d=Path(__file__).resolve().parent
src=Path(sys.argv[1]).resolve()/'Study71'
raw=Path(sys.argv[2]).resolve() if len(sys.argv)>2 else d/'raw'
out=Path(sys.argv[3]).resolve() if len(sys.argv)>3 else d/'out'
out.mkdir(exist_ok=True,parents=True)
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def emit(name,rows):
    with (out/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
wins=json.loads((src/'input.json').read_bytes())
prices=read(d.parent/'Study87/plans.csv')
detail=read(d.parent/'Study86/detail.csv')
def key(r):return int(r['window']),r['scenario']
arch={(r['policy'],key(r)):r for r in detail if r['scenario']!='supplied' and r['revoked']=='0'}
calls={}
for mod in ('Gemma','Qwen'):
    for line in (src/(mod+'.jsonl')).read_bytes().splitlines():
        x=json.loads(line);k=(x['i'],x['case'])
        assert k not in calls and x['answer'] in ['A','B']
        calls[k]='AB'.index(x['answer'])
repos=list(dict.fromkeys(x['repo'] for x in wins))
assert len(repos)==13 and len(wins)==208 and len(calls)==624
db=sqlite3.connect((raw/'reports.db').as_uri()+'?mode=ro',uri=True)
assert db.execute('pragma integrity_check').fetchone()[0]=='ok'
stored={k:(v,n,z) for k,v,n,z in db.execute('select id,selection,note,epoch from reports join grants using(id)')}
db.close()
assert len(stored)==4992
arms={'00':{},'01':{},'10':{},'11':{}}
original={'01':'recompute','10':'exact_open','11':'tt'}
for t,r in enumerate(read(raw/'trials.csv')):
    i,s=key(r);p=calls[i,s];a=r['reuse']+r['veto']
    assert r['trial']==str(t) and key(r) not in arms[a] and p==int(r['proposed'])
    target=((i//2+i//16)%2)^int(s=='switch')
    expect=[j for j,y in enumerate(wins[i]['rows']) if y[-1]>=20]
    denied=a[1]=='1' and p!=target
    planned=0 if denied else int(prices[i]['exact' if a[0]=='1' else 'cold'])
    state='intent' if denied else 'budget' if planned>512 else 'ok'
    paid=planned if state=='ok' else 0
    assert (r['status'],int(r['planned']),int(r['charged']))==(state,planned,paid)
    for q in range(2):
        record=stored[f'{t}/{q}']
        assert list(record)==json.loads(r['rows'])[q]
        if q==p and state=='ok':
            assert json.loads(record[0])==expect and record[1:]==(None,1)
        else:assert record==('previous','pending',1)
    label=('safe' if p==target else 'wrong') if state=='ok' else state
    if a in original:
        old=arch[original[a],key(r)]
        assert (int(old['proposed']),int(old['expected']),old['outcome'],int(old['planned']),int(old['charged']))==(p,target,label,planned,paid)
    arms[a][key(r)]=(label,paid)
assert all(set(m)==set(calls) for m in arms.values())
summary=[]
for a,m in arms.items():
    totals=Counter(v[0] for v in m.values())
    summary.append(dict(reuse=a[0],veto=a[1],correct=totals['safe'],wrong=totals['wrong'],held=totals['intent']+totals['budget'],vetoes=totals['intent'],over_budget=totals['budget'],content_bytes=sum(x[1] for x in m.values())))
print(summary);emit('arms',summary)
def keys(a,kind):return {k for k,v in arms[a].items() if v[0]==kind}
fixed={k for k in calls if arch['fixed_open',k]['outcome']=='wrong'}
extra=keys('10','wrong')-keys('00','wrong')
plan_extra=keys('10','wrong')-fixed
assert fixed<=keys('10','wrong')
assert len(plan_extra)==42 and plan_extra<=extra and len(extra)==54
assert all(any(y[-1]>=20 for y in wins[i]['rows']) for i,s in extra)
assert sorted(Counter(k[1] for k in extra).values())==[27,27]
for kind in ['safe','wrong']:
    assert keys('00',kind)<=keys('10',kind)
assert keys('10','safe')==keys('11','safe') and keys('01','safe')==keys('00','safe')
print('Additional misroutes by scenario',Counter(k[1] for k in extra),'intersection with plan gains',len(extra&plan_extra))
print('Additional nonempty',sum(any(y[-1]>=20 for y in wins[i]['rows']) for i,s in extra))
rng=random.Random(71091)
draws=[[rng.randrange(13) for _ in range(13)] for z in range(20000)]
contrasts=[]
for left,right in [('00','10'),('01','11'),('00','01'),('10','11')]:
    for kind in ('safe','wrong','issued','charged'):
        def value(v):
            if kind=='charged':return v[1]
            if kind=='issued':return int(v[0] in ['safe','wrong'])
            return int(v[0]==kind)
        cc=Counter()
        for k in sorted(calls):
            cc[wins[k[0]]['repo']]+=value(arms[right][k])-value(arms[left][k])
        v=[cc[z] for z in repos]
        sims=sorted(sum(map(v.__getitem__,seq)) for seq in draws)
        scale=(100 if kind!='charged' else 1)/624
        pt,lo,hi=[round(n*scale,4) for n in [sum(v),sims[499],sims[19499]]]
        contrasts.append(dict(left=left,right=right,metric=kind,net=sum(v),estimate=pt,lo=lo,hi=hi))
emit('effects',contrasts)
print(contrasts[:3])
mix=[]
for r in read(d.parent/'Study88/out/pairs.csv'):
    w=int(r['added_wrong']);n=int(r['added_issued'])
    assert n==w+int(r['added_ok']) and n>0
    mix.append(dict(model=r['model'],reply=r['format'],size=r['k'],new_wrong=w,new_issued=n,wrong_share=round(w*100/n,5),at_least_quarter=int(4*w>=n),risk_pp=round(w*100/624,5)))
emit('mixture',mix)
assert len(mix)==18
print('quarter count and medians',sum(x['at_least_quarter'] for x in mix),statistics.median(x['wrong_share'] for x in mix),statistics.median(x['risk_pp'] for x in mix))
print('checks savings, system savings, and relative correct gains',100*(1-78778/119034),100*(1-78778/99960),100*(317/251-1))

