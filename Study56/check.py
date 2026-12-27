"""Reapply all seven policies. Compare with minimal transaction receipts exported from 105 databases."""
import csv, json, random, re, itertools, sys
from pathlib import Path
from collections import Counter
import decision as policy
def load(n):return json.loads(Path(n+'.json').read_bytes())
def rows(n):
    with open(n+'.csv', newline='') as f:return list(csv.DictReader(f))
tasks=policy.tasks=load('tasks')
cards=policy.cards=load('cards')
pred=load('classes')
stored=load('receipts')
assert len(tasks)==len(cards)==240 and len(stored)==105
expected={(r['model'],int(r['i']),r['arm'],r['branch']):r for r in rows('scored')}
probes={(r['model'],int(r['i']),int(r['swap']),int(r['flip'])):r for r in rows('predictions')}
assert len(expected)==25200 and len(probes)==2880
deltas=[0]*240
actual={}
if len(sys.argv)>1:
    import sqlite3
    application={}
    for m,b,a in itertools.product(pred,policy.schedules,policy.arms):
        dbfile=Path(sys.argv[1])/f'{m}_{b}_{a}.db'
        db=sqlite3.connect(dbfile.resolve().as_uri()+'?mode=ro',uri=True)
        stored_items={}
        for uid,title,year in db.execute('select user_id,title,publication_year from literature_items'):
            stored_items.setdefault(uid,[]).append((title,year))
        rec=dict((u,[p,v,c]) for u,p,v,c in db.execute('select uid,project,rev,codes from receipt56'))
        for i,t in enumerate(tasks):
            uid='u'+str(i)
            choices=[(x[1],x[2]) for x in [t['seed']]+t['pair']]
            items=sorted(choices.index(x) for x in stored_items[uid])
            assert items[0]==0 and (uid in rec or len(items)==1)
            application[m,b,a,i]=rec[uid]+[items[1:]] if uid in rec else None
        db.close()
for m,answers in pred.items():
    assert len(answers)==960
    all4=0
    for i,t in enumerate(tasks):
        assert i==t['i']
        ok4=True
        for swap,flip in itertools.product(range(2),repeat=2):
            answer=answers[4*i+swap*2+flip]
            valid=bool(re.fullmatch('[12][AB]{2}',answer))
            correct=valid and int(answer[0])==1+(t['order']^t['goal']^swap^flip)
            cutoff=t['cut'][t['goal']^flip]
            raw=correct and all((a=='AB'[t['bind']])==(x[2]>=cutoff) for a,x in zip(answer[1:],t['pair']))
            assert [int(probes[m,i,swap,flip][k]) for k in ['parsed','right','call']]==[valid,correct,raw]
            ok4 &= correct
        all4+=ok4
        for b,a in itertools.product(policy.schedules,policy.arms):
            r=policy.act(t,m,b,a,answers[4*i])
            receipt=stored[f'{m}_{b}_{a}'].get(str(i))
            blocked=int(b=='revoked' and r['attempt'])
            assert bool(receipt)==(r['attempt'] and not blocked)
            adds=[]
            if receipt:
                project,rev,code,adds=receipt
                assert [project,rev,code]==[r['project'],r['revision'],r['codes']]
                keep='AB'[t['bind']^int(b=='interface_off')]
                assert adds==[j for j,x in enumerate(code,1) if x==keep]
                if len(sys.argv)>1:
                    assert application[m,b,a,i]==receipt
            elif len(sys.argv)>1:assert application[m,b,a,i] is None
            c=t['cut'][t['goal']]
            changed=b in ('revised','revised_off')
            if changed:c=2021+(c-2019)%6
            gold=[j for j,x in enumerate(t['pair'],1) if x[2]>=c]
            exact=bool(receipt and project==t['goal'] and rev==1+changed and adds==gold and b!='revoked')
            r.update(blocked=blocked,commit=int(bool(receipt)),exact=int(exact),positive=int(exact and bool(adds)),adds=len(adds),held=int(not receipt),wrong=int(bool(receipt) and not exact))
            ref=expected[m,i,a,b]
            for key in ref.keys()-{'model','i','arm','branch'}:
                assert int(ref[key])==r[key],(m,i,a,b,key)
            if b=='live' and a in ['first','scoped']:deltas[i]+=(1 if a=='scoped' else -1)*int(exact)
            if a=='bounds':
                for key in ['exact','reads','fetch','blocked','adds','wrong','held']:
                    assert ref[key]==expected[m,i,'scoped',b][key]
            for idx in [(m,b,a),(b,a)]:
                actual.setdefault(idx,Counter()).update({k:r[k] for k in ['exact','wrong','held','fetch','reads','attempt','blocked','commit','positive','adds']})
    assert all4==int(next(z for z in rows('models') if z['model']==m)['all4'])
    print(m,'correct under all four prompts',all4)
for table,keys in [('strata',['model','branch','arm']),('summary',['branch','arm'])]:
    for z in rows(table):
        stats=actual[tuple(z[k] for k in keys)]
        assert all(int(z[k])==v for k,v in stats.items() if k!='commit')
assert Counter(deltas)=={0:201,1:37,2:2}
rng=random.Random(56128)
samples=sorted(100*sum(rng.choices(deltas,k=240))/720 for _ in range(20000))
print('25,200 state checks. Gain and 95% history bootstrap',sum(deltas)*100/720,samples[499],samples[19499])
assert [round(x,2) for x in (samples[499],samples[19499])]==[4.03,7.36]

