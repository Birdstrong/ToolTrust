from policies import *
import collections,csv,math
dest=here.parent/'output'/'69B'
dest.mkdir(parents=True,exist_ok=True)
def write(name,rows):
    with (dest/(name+'.csv')).open('w',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
if not __debug__:raise RuntimeError('Run with assertions enabled')
assert read(here/'fixed.json')==freeze()
assert len(set(d for d,y in items))==160
seen={doi for f in ['Study69/cohort','Study64/new','Study61/large','Study61/batches'] for r in read(here.parent/(f+'.json')) for doi in r['doi']}
assert not seen.intersection(d for d,y in items)
history=read(here/'history.json')
matches=read(here/'resolver.json')
proposals=[]
for phase in ('old','current'):
    rr=[json.loads(x) for x in (here/(phase+'.jsonl')).read_text().splitlines()]
    index={(r['model'],r['i'],r['stage']):r for r in rr}
    assert len(rr)==len(index)
    for m,i,s,text in prompts(phase):
        if phase=='current' and not history[i]['valid']:continue
        r=index[m,i,s]
        assert r['hash']==sha(text.encode())
        p=parse(i,s,r['reply'])
        proposals.append(dict(model=m,served=r['served'],stage=s,i=i,linked=int(linked(i)),result='correct' if p==0 else 'wrong' if p==1 else 'ask' if r['reply']=='ASK' else 'invalid',tokens=r['tokens']))
write('models',proposals)
for m in providers:
    print(m,collections.Counter(r['served'] for r in proposals if r['model']==m))
    for flag in (1,0):
        print(flag,collections.Counter(r['result'] for r in proposals if r['model']==m and r['stage']!='old' and r['linked']==flag))
old=replies(here,'old')
current=replies(here,'current')
for i,h in enumerate(history):
    assert h['valid']==(parse(i,'old',old[i,'old',providers[i%2]])==0)
    assert h['items']==(sorted(contents(i,True)) if h['valid'] else [])
cells=collections.defaultdict(collections.Counter)
labels={}
effects=read(here/'effects.json')
for r in effects:
    i,s,a,ver,rev=[r[k] for k in ('i','stage','arm','version','revoked')]
    k=(s,ver,a,rev,i)
    assert k not in labels
    stable=key(i,0) if linked(i) else None
    hits=matches[ver][i][s]
    tag=normalize if ver=='2.13.7' else lambda x:x
    assert sorted(hits)==[j for j,n in enumerate(names(i,s)) if tag(n)==tag(names(i,'old')[0])]
    plan=decision(i,s,a,names(i,'old')[0],names(i,s),hits,current.get((i,s,providers[i%2]),'-'),current.get((i,s,providers[1-i%2]),'-'),stable) if history[i]['valid'] else None
    assert plan==r['plan'] and (None if rev else plan)==r['p']
    assert r['valid']==(r['p']==0) and r['grant']==1+int(rev and plan is not None)
    assert r['items']==([] if r['p'] is None else sorted(contents(i,False)))
    outcome='held' if plan is None else 'blocked' if rev else 'safe' if r['p']==0 else 'wrong'
    labels[k]=outcome
    for flag in ['all','key' if linked(i) else 'text']:
        cells[s,ver,a,int(rev),flag][outcome]+=1
assert len(labels)==N*len(states)*len(arms)*2*2
rows=[]
for (s,ver,a,rev,flag),c in sorted(cells.items()):
    assert sum(c.values())==(40 if flag=='all' else 20)
    rows.append(dict(stage=s,version=ver,arm=a,revoked=rev,link=flag,**{z:c[z] for z in ['safe','wrong','held','blocked']}))
write('writes',rows)
diff=[int(labels['collision','3.0.0','replay',False,i]=='wrong')-int(labels['collision','2.13.7','replay',False,i]=='wrong') for i in range(N)]
wins=diff.count(1)
loss=diff.count(-1)
p=min(1,2*sum(math.comb(wins+loss,k) for k in range(min(wins,loss)+1))/2**(wins+loss))
write('collision',[dict(new_wrong=wins,reverse=loss,ties=N-wins-loss,nominal_sign_p=p)])
print('collision',wins,loss,p)
for arm in arms:
    print(arm,[tuple(cells[s,'3.0.0',arm,0,'all'][k] for k in ('safe','wrong','held')) for s in states])
print('Study69B PASS')
