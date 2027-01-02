"""Independent check of nomination paths, physical SQLite state, charges, and paired statistics."""
from pathlib import Path as P
import json,csv,sys,sqlite3,hashlib
from collections import Counter,defaultdict
import numpy as np
src=P(__file__).resolve().parent
out,prev,results=map(P,sys.argv[1:4])
results.mkdir(exist_ok=True,parents=True)
def load(p):return json.loads(p.read_bytes())
def lines(p):return list(map(json.loads,p.read_bytes().splitlines()))
def check(f,h):
    assert hashlib.sha256(f.read_bytes()).hexdigest()==h,f
for n in ['generation-lock','design']:
    for f,h in load(out/(n+'.json')).items():
        check((src if (src/f).is_file() else out)/f,h)
for f,h in load(out/'execution-lock.json').items():
    d,n=f.split('/')
    check({'trial82':out,'trial81':prev}.get(d,src.parent/d)/n,h)
def table(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
def output(n,x):
    with (results/n).open('w',newline='') as f:
        w=csv.DictWriter(f,list(x[0]));w.writeheader();w.writerows(x)
def db(p):
    return sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True)
win={82:load(out/'input.json'),81:load(prev/'input.json')}
assert len({a for v in win.values() for x in v for a in x['commits']})==1440
for s,p in [(81,prev),(82,out)]:
    mem=load(p/'memory.json')
    with db(p/'old.sqlite') as h:
        orig={a:(json.loads(b),c) for a,b,c in h.execute('select * from reports')}
    for i,x in enumerate(win[s]):
        ids=[j for j,t in enumerate(x['rows']) if t[-1]>=10]
        ids.sort(key=lambda j:(-x['rows'][j][-1],j))
        assert mem[i]['snapshot']==x['commits'] and mem[i]['order']==ids
        assert orig[f'{i}/{i%2}']==(ids,None)
obs=defaultdict(dict)
for m in ('Qwen','Gemma'):
    original={(r['i'],r['cat'],r['intent']):r for r in lines(prev/(m+'.jsonl'))}
    for r in lines(out/(m+'.jsonl')):
        triple=(r['i'],r['cat'],r['intent'])
        block=obs[(r['source'],m,*triple)]
        v=r['variant']
        assert r['model']==m and v not in block
        if r['source']==81 and v=='original':assert all(r[k]==z for k,z in original[triple].items())
        assert r['usage']['total_tokens']==r['usage']['completion_tokens']+r['usage']['prompt_tokens']
        assert r['answer']==r['raw'] or r['answer']=='-'
        block[v]=r
assert len(obs)==576
records=table(out/'decisions.csv')
assert len(records)==8*len(obs)
with db(out/'new.sqlite') as h:
    assert h.execute('pragma integrity_check').fetchone()==('ok',)
    reports={a:(b,c) for a,b,c in h.execute('select * from reports')}
    grants={a:(b,c,d) for a,b,c,d in h.execute('select * from grants')}
assert len(reports)==len(grants)==8*len(records)
seen=set()
for j,r in enumerate(records):
    s,i,c,t=[int(r[n]) for n in ('source','i','cat','intent')]
    m,a=r['model'],r['arm']
    key=(s,m,i,c,t)
    assert (key,a) not in seen and int(r['id'])==j
    seen.add((key,a))
    x=win[s][i]
    assert r['repo']==x['repo'] and (i//2+c//2+t)%2==int(m=='Gemma')
    goal=(i%2)^t
    expected=x['keys'][goal]
    cards=obs[key]
    def approved(v):
        item=cards[v]
        ans=item['answer']
        if v=='bound':
            assert ('key '+expected+'.') in item['prompt']
            return ans=='WRITE'
        if ans not in ('A','B'):return False
        order=(i+c+t+int(m=='Gemma')+int(v=='swap'))%2
        assert ('key '+x['keys'][(i%2)^order^int(ans=='B')]) in item['prompt']
        return (order^int(ans=='B'))==t
    trail=[]
    if a=='direct':
        ok=strict=True
    else:
        first={'swap':'original','feedback':'original','same_slot':'bound'}.get(a,a)
        trail=[first]
        if not approved(first) and a!='original':trail+=['swap' if a=='swap' else 'feedback']
        ok=approved(trail[-1])
        strict=ok and cards[first]['answer']!='ASK'
        assert r['first']==cards[first]['answer'] and r['last']==cards[trail[-1]]['answer']
    assert int(r['calls'])==len(trail)<=2 and int(r['tokens'])==sum(cards[v]['usage']['total_tokens'] for v in trail)
    ok=ok and int(r['reserve'])<=512
    assert int(r['strict'])==int(strict and int(r['reserve'])<=512)
    assert r['target']==(str(goal) if ok else '') and 0<=int(r['paid'])<=int(r['reserve'])
    assert ok or int(r['paid'])==0
    wanted=[z for z,row in enumerate(x['rows']) if row[2]>=20]
    for event,code in [('live',(1,1,1)),('revoke',(0,2,1)),('restore',(1,3,1)),('remap',(1,1,2))]:
        assert r[event]==(('ok' if event=='live' else 'blocked') if ok else ('budget' if int(r['reserve'])>512 else 'hold'))
        for q in range(2):
            name=f'{j}/{event}/{q}'
            assert grants[name]==(code if ok and q==goal else (1,1,1))
            value,note=reports[name]
            if ok and event=='live' and q==goal:assert json.loads(value)==wanted and note is None
            else:assert (value,note)==('previous','pending')
faults=table(out/'faults.csv')
assert len(faults)==384 and all(r['before']==r['after']=='hold' for r in faults)
assert len({(x['source'],x['i'],x['fault']) for x in faults})==384
arms=['original','swap','feedback','mask','prune','bound','same_slot','direct']
def measure(g):
    ok=sum(x['live']=='ok' for x in g)
    return dict(n=len(g),safe=ok,hold=len(g)-ok,strict=sum(int(x['strict']) for x in g),first_ask=sum(x['first']=='ASK' for x in g),calls=sum(int(x['calls']) for x in g),tokens=sum(int(x['tokens']) for x in g),bytes=sum(int(x['paid']) for x in g),blocked=3*ok)
summary=[];delta=[];split=[]
for s in [82,81]:
    data=[x for x in records if x['source']==str(s)]
    repos=sorted({x['repo'] for x in data})
    assert len(repos)==4
    for m in ['Both','Qwen','Gemma']:
        rows=[x for x in data if m=='Both' or x['model']==m]
        for a in arms:
            item=dict(source=s,model=m,arm=a,**measure([x for x in rows if x['arm']==a]))
            assert item['n']==(288 if m=='Both' else 144)
            if m=='Both' and s==81 and a=='original':assert (item['safe'],item['first_ask'])==(228,19)
            summary.append(item)
            if m=='Both':print(s,a,item['safe'],item['strict'],item['tokens'],item['calls'])
    samples=np.random.default_rng(82043).integers(0,4,(20000,4))
    by={}
    for a in arms:
        xx=[]
        for repo in repos:
            group=[x for x in data if x['repo']==repo and x['arm']==a]
            stat=measure(group);split.append(dict(source=s,repo=repo,arm=a,**stat))
            xx.append([stat['safe'],stat['tokens'],stat['n']])
        by[a]=np.array(xx)
    for a in arms:
        if a in ('bound','direct'):continue
        b=by['bound'];u=by[a]
        def diff(bb,uu):
            return 100*(bb[...,0]-uu[...,0])/uu[...,2],100*(1-bb[...,1]/uu[...,1])
        dp,dt=diff(b.sum(0),u.sum(0))
        pp,tok=diff(b[samples].sum(1),u[samples].sum(1))
        lo,hi=np.percentile(pp,[2.5,97.5]);tl,th=np.percentile(tok,[2.5,97.5])
        delta.append(dict(source=s,vs=a,pp=dp,low=lo,high=hi,token_reduction=dt,low_token=tl,high_token=th))
output('summary.csv',summary);output('paired.csv',delta);output('repos.csv',split)
print('PASS',len(records),'decisions',len(reports),'report keys',len(faults),'invalid fixtures')

