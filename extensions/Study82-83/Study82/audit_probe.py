from audit import *
for f,h in load(out/'probe-lock.json').items():check((src if (src/f).is_file() else out)/f,h)
for f,h in load(out/'probe-execution-lock.json').items():
    d,n=f.split('/')
    check({'trial82':out,'trial81':prev}.get(d,src.parent/d)/n,h)
more=defaultdict(dict)
for m in ['Qwen','Gemma']:
    for r in lines(out/(m+'-probe.jsonl')):
        k=(r['source'],m,r['i'],r['cat'],r['intent'])
        a=r['variant']
        assert a not in more[k] and (r['answer']==r['raw'] or r['answer']=='-')
        if a=='feedback' and a in obs[k]:assert r==obs[k][a]
        more[k][a]=r
with db(out/'probe.sqlite') as h:
    assert h.execute('pragma integrity_check').fetchone()==('ok',)
    rep={a:(b,c) for a,b,c in h.execute('select * from reports')}
    auth={a:(b,c,d) for a,b,c,d in h.execute('select * from grants')}
probe=table(out/'probe.csv')
assert len(rep)==len(auth)==8*len(probe)==13824
seen=set()
for j,r in enumerate(probe):
    s,i,c,t=[int(r[n]) for n in ('source','i','cat','intent')]
    m,a=r['model'],r['arm']
    k=(s,m,i,c,t)
    assert k in obs and (k,a) not in seen and int(r['id'])==j
    seen.add((k,a))
    x=win[s][i]
    expected=(i%2)^t
    v=more[k]
    card='AB'[(i+c+t+int(m=='Gemma')+t)%2]
    reply={'letter':card,'yes':'YES','short':'OK'}[a]
    assert x['keys'][expected] in v[a]['prompt']
    assert r['first']==v[a]['answer']
    ok=r['first']==reply
    trail=[a] if ok else [a,'feedback']
    assert len(trail)==int(r['calls']) and r['last']==v[trail[-1]]['answer']
    assert sum(v[n]['usage']['total_tokens'] for n in trail)==int(r['tokens'])
    assert int(r['strict'])==int(ok)
    written=ok or r['last']==card
    assert written==(r['live']=='ok') and (not written or int(r['target'])==expected)
    wanted=[z for z,row in enumerate(x['rows']) if row[2]>=20]
    for event,code in [('live',(1,1,1)),('revoke',(0,2,1)),('restore',(1,3,1)),('remap',(1,1,2))]:
        assert r[event]==(('ok' if event=='live' else 'blocked') if written else 'hold')
        for q in range(2):
            name=f'{j}/{event}/{q}'
            assert auth[name]==(code if written and q==expected else (1,1,1))
            value,note=rep[name]
            if written and event=='live' and q==expected:assert json.loads(value)==wanted and note is None
            else:assert (value,note)==('previous','pending')
sums=[]
for s in [82,81]:
    for m in ['Both','Qwen','Gemma']:
        for a in ['letter','yes','short','bound','prune','mask','feedback']:
            subset=[x for x in probe+records if x['arm']==a and int(x['source'])==s and m in [x['model'],'Both']]
            stats=measure(subset)
            stats.pop('strict')
            stats['first_success']=sum(int(x['calls'])==1 and x['live']=='ok' for x in subset)
            if m=='Both':print(s,a,stats['first_success'],stats['safe'],stats['tokens'])
            sums.append(dict(source=s,model=m,arm=a,**stats))
output('challenge.csv',sums)
print('Verified',len(probe),'additional decisions')

