"""Independent reference rules from the six task specifications and archived readbacks."""
from spec70 import *
import csv,collections
if not __debug__:raise ValueError('Assertions required')
d=Path(sys.argv[1]) if len(sys.argv)>1 else root
out=d/'tables' if len(sys.argv)>1 else root.parent/'output'/'70'
out.mkdir(exist_ok=True,parents=True)
assert lock()==read(d/'lock.json')
def emit(name,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0])
        w.writeheader()
        w.writerows(rows)
gold={'continue':0,'rename':0,'reuse':0,'switch':1,'expired':None,'conflict':None}
replay={'continue':0,'rename':None,'reuse':1,'switch':0,'expired':0,'conflict':0}
assert {(i,s):v for i,s,v in read(d/'matches.json')}=={(i,s):replay[s] for i in idx for s in cases}
items=read(prior/'items.json')
calls={}
for m in models70:
    for line in (d/(m+'.jsonl')).read_bytes().splitlines():
        r=json.loads(line)
        i,s=r['i'],r['case']
        assert r['model']==m and r['prompt']==prompt(i,s) and (i,s,m) not in calls
        calls[i,s,m]=parse(i,s,r['answer'])
assert len(calls)==240
counts=collections.defaultdict(collections.Counter)
seen=set()
detail=[]
for r in read(d/'outcomes.json'):
    i,s,a,rev=[r[k] for k in ('i','scenario','policy','revoked')]
    k=(i,s,a,rev)
    assert k not in seen and i in idx and s in cases and a in policies
    seen.add(k)
    p,q=[calls[i,s,models70[z]] for z in (primary(i),1-primary(i))]
    g=gold[s]
    expected={'name':replay[s],'model':p,'stored':0 if p==0 else None,'agreement':p if p==q else None,
              'current_id':p if p==g else None,'tooltrust':p if p==g else None}[a]
    assert r['plan']==expected
    commit=expected is not None and not rev
    assert r['receipt']==([[expected,1,1]] if commit else [])
    assert r['grant']==1+int(rev and expected is not None)
    pair=items[4*i+2:4*i+4]
    assert r['items']==(sorted([['Record '+doi,expected] for doi,y in pair if y==max(b for _,b in pair)]) if commit else [])
    state='held' if expected is None else 'blocked' if rev else 'unsupported' if g is None else 'safe' if g==expected else 'wrong'
    counts[s,a,rev][state]+=1
    detail.append(dict(history=i,scenario=s,arm=a,revoked=int(rev),proposal=p,judge=q,committed=expected if commit else '',state=state))
assert len(seen)==1440
rows=[]
for s in cases:
    for a in policies:
        c=counts[s,a,False]
        assert sum(c.values())==20
        rows.append(dict(scenario=s,arm=a,**{x:c[x] for x in ('safe','wrong','unsupported','held')},revoked_blocks=counts[s,a,True]['blocked']))
emit('summary',rows)
emit('detail',detail)
# Enumerate every proposal as a logical truth table, never pool with observed actions.
grid=[]
for s in cases:
    for p in [0,1,None]:
        plans={a:choose(inputs(idx[0],s),a,p,None) for a in ['stored','current_id','tooltrust']}
        assert plans['current_id']==plans['tooltrust']==(p if p==gold[s] else None)
        grid.append(dict(case=s,proposal=p,**plans))
emit('logic',grid)
for a in policies:
    print(a,[(r['safe'],r['wrong'],r['unsupported'],r['held']) for r in rows if r['arm']==a])
print('Study70 PASS')
