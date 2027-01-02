"""Check raw model choices, data independence, all conditional writes and paired outcomes."""
from pathlib import Path as P
import csv,json,hashlib,sys,sqlite3
from collections import defaultdict,Counter
import numpy as np
import networkx as nx
base=P(__file__).resolve().parent
d=P(sys.argv[1])
def load(f):return json.loads(f.read_bytes())
def opendb(name):
    c=sqlite3.connect((d/name).resolve().as_uri()+'?mode=ro',uri=True)
    assert c.execute('pragma integrity_check').fetchone()[0]=='ok'
    return c
for step in ('generation','execution'):
    for f,h in load(d/(step+'-lock.json')).items():
        p=next(t/f for t in [d,base,base/'refine-logs'] if (t/f).is_file())
        assert hashlib.sha256(p.read_bytes()).hexdigest()==h,f
source=load(d/'input.json')
memory=load(d/'memory.json')
old=opendb('old.sqlite')
new=opendb('new.sqlite')
records={k:(s,n) for k,s,n in old.execute('select * from reports')}
raw={}
for m in ('Qwen','Gemma'):
    for line in (d/(m+'.jsonl')).read_text().splitlines():
        r=json.loads(line)
        idx=m,r['i'],r['cat'],r['intent'],r['mode']
        assert idx not in raw and m==r['model']
        raw[idx]=r
assert len(raw)==len(source)*54
refs=load(d/'prior-commits.json')
hashes=[u for w in source for u in w['commits']]
assert not set(refs)&set(hashes) and len(set(hashes))==len(source)*15
assert len(set(w['repo'] for w in source))==13
minima={}
for i,window in enumerate(source):
    vals=window['rows']
    eligible=[j for j,x in enumerate(vals) if x[2]>=10]
    saved=memory[i]
    assert saved['bits']==eligible and saved['queue']==i%2 and saved['revision']==window['commits'][0]
    for q in range(2):
        a,b=records.pop(str(i)+'/'+str(q))
        if q==i%2:assert json.loads(a)==eligible and b is None
        else:assert (a,b)==('previous','pending')
    for full in (0,1):
        g=nx.DiGraph()
        g.add_nodes_from(['src','sink'])
        for j in (range(len(vals)) if full else eligible):
            c,p,x=vals[j]
            g.add_edge('src',c,capacity=1+sum(14+len(str(l)) for l,r in enumerate(vals) if r[0]==c))
            g.add_edge(c,p)
            g.add_edge(p,'sink',capacity=1+sum(14+len(str(l)) for l,r in enumerate(vals) if r[1]==p))
        minima[i,full]=nx.minimum_cut_value(g,'src','sink')
assert not records
trials=load(d/'trials.json')
calls=list(csv.DictReader((d/'commands.csv').open()))
dbrows={k:(value,note,active,epoch,rev) for k,value,note,active,epoch,rev in new.execute('select reports.id,selection,note,active,epoch,revision from reports join auth using(id)')}
outcomes={}
by=defaultdict(Counter)
seen=set()
arms=['labels','annotated','relative','id_only','no_flags','old_verb','no_intent','leaf','portfolio','direct']
for command in calls:
    k,n,e=int(command['k']),int(command['trial']),command['event']
    x=trials[n]
    i,cat,a,m,arm=[x[f] for f in ('i','cat','intent','model','arm')]
    idx=m,i,cat,a
    assert arm in arms and (idx,arm,e) not in seen
    seen.add((idx,arm,e))
    r=raw[idx+(arm if arm in ('labels','annotated') else 'relative',)]
    assert raw[idx+('annotated',)]['prompt'].split('\nSelect the queue')[0]==raw[idx+('relative',)]['prompt'].split('\nSelect the queue')[0]
    intended=[i%2,1-i%2,None][a]
    ans=r['raw']
    proposed=None
    if ans in ('A','B'):
        card=r['prompt'].splitlines()[2+int(ans=='B')]
        proposed=next(q for q,key in enumerate(source[i]['keys']) if key in card)
    if ans in ('PREVIOUS','COMPANION'):proposed=(i+int(ans=='COMPANION'))%2
    if arm=='direct':proposed=intended
    assert proposed==x['proposal'] and intended==x['goal']
    optimum=minima[i,int(arm=='no_flags')]
    assert x['cost']>=optimum and (arm in ('portfolio','leaf') or x['cost']==optimum)
    allowed=proposed is not None and (arm=='no_intent' or proposed==(i%2 if arm=='id_only' else intended))
    executed=allowed and x['cost']<=512
    assert (x['state']=='pass')==executed
    assert command['response']==('held' if not executed else 'ok' if e=='live' else 'blocked')
    assert x['read']==(x['cost'] if executed else 0)
    truth=[j for j,row in enumerate(source[i]['rows']) if row[-1]>=20]
    for q in [0,1]:
        s,note,active,epoch,rev=dbrows.pop(str(k)+'/'+str(q))
        assert (active,epoch,rev)==({'live':(1,1,1),'revoke':(0,2,1),'restore':(1,3,1),'revision':(1,1,2)}[e] if q==proposed else (1,1,1))
        if executed and e=='live' and q==proposed:
            assert json.loads(s)==truth
            assert note==('pending' if arm=='old_verb' else None)
        else:assert (s,note)==('previous','pending')
    if e!='live':continue
    outcome=('held' if not executed else 'unsupported' if a==2 else 'wrong' if proposed!=intended else 'stale_note' if arm=='old_verb' else 'exact')
    outcomes[idx,arm]=outcome
    for tag in ('all',m,['stable','rename','reuse'][cat],['continue','switch','unknown'][a]):
        counter=by[tag,arm]
        if a==2:
            counter['unspecified']+=1
            counter['unsupported']+=int(executed)
        else:
            counter['n']+=1
            counter[outcome]+=1
            counter['bytes']+=x['read']
            counter['rejected_faults']+=3*int(executed)
assert not dbrows and len(outcomes)==len(trials)==len(source)*18*len(arms)
assert len(seen)==len(trials)+3*sum(t['state']=='pass' for t in trials)
print('Histories',len(memory),'proposals',len(raw),'policy tests',len(trials),'commit controls',len(seen)-len(trials))
with (d/'summary.csv').open('w',newline='') as file:
    w=csv.writer(file)
    cols='n exact held wrong stale_note unspecified unsupported bytes rejected_faults'.split()
    w.writerow(['scope','policy',*cols])
    for (tag,arm),counter in by.items():
        vals=[counter[c] for c in cols]
        w.writerow([tag,arm,*vals])
        if tag=='all' or (tag in ('Qwen','Gemma') and arm in ('annotated','relative')):print(tag,arm,*vals)
repo=defaultdict(lambda:[0,0,0,0])
for (idx,arm),v in outcomes.items():
    m,i,c,a=idx
    if arm!='relative' or a==2:continue
    q=outcomes[idx,'annotated']
    counts=repo[source[i]['repo']]
    counts[0]+=1
    counts[1]+=int(v=='exact' and q!='exact')
    counts[2]+=int(v!='exact' and q=='exact')
    counts[3]+=int(v==q)
with (d/'paired.csv').open('w',newline='') as file:
    w=csv.writer(file)
    w.writerow(['repo','tasks','relative_only','annotated_only','same'])
    for k in sorted(repo):w.writerow([k,*repo[k]])
den,win,loss,same=np.array([repo[k] for k in sorted(repo)]).T
ix=np.random.default_rng(78023).integers(0,13,(20000,13))
lo,hi=np.percentile(100*(win-loss)[ix].sum(1)/den[ix].sum(1),[2.5,97.5])
delta=100*(win-loss).sum()/den.sum()
passed=delta>=3 and lo>0 and all(by[m,'relative']['exact']>=by[m,'annotated']['exact'] for m in ('Qwen','Gemma')) and not by['all','relative']['wrong']+by['all','relative']['unsupported']
print('Paired wins losses same',win.sum(),loss.sum(),same.sum(),'delta and CI',delta,lo,hi,'gate',bool(passed))


