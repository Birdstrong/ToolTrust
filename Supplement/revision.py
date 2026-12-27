from pathlib import Path
import os,json,hashlib,csv,sqlite3,collections,itertools
os.chdir(Path(__file__).resolve().parent)
assert hashlib.sha256(Path('RevisionPlan.md').read_bytes()).hexdigest()==Path('plan.sha256').read_text().strip().lower()
def rows(n):return list(csv.DictReader(open(n,encoding='utf-8-sig')))
def save(n,header,data):
 with open(n+'.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(header.split());w.writerows(data)
def js(n):return json.loads(Path(n).read_bytes())
C=collections.Counter
D=collections.defaultdict
groups=D(set)
for row in rows('transfer/global.csv'):groups[row['global_id']].add(int(row['plan']))
print('dependencies',len(groups),sum(len(x)>1 for x in groups.values()),max(map(len,groups.values())))
tr=rows('transfer/transcripts.csv')
t={(int(x['id']),int(x['active']),x['method']):int(x['correct']) for x in rows('transfer/trials.csv') if x['budget']=='one'}
order=[sum(t[i,h,'C2']-t[i,h,'effect'] for h in range(3)) for i in range(86)]
raw=[sum((x['C2']==x['truth'])-(x['raw']==x['truth']) for x in tr if int(x['plan'])==i) for i in range(86)]
gains={i for i,a in enumerate(order) if a>0}
def delta(x,G):return 100*sum(v for i,v in enumerate(x) if i not in G)/(3*(86-len(G)))
omit=[[k,len(G),len(G&gains),delta(raw,G),delta(order,G)] for k,G in groups.items()]
save('leave_dependency','id omitted_plans ordering_gainers fixed_raw_pp ordering_pp',omit)
print('ordering gainers',sorted(gains),'max overlap',max(r[2] for r in omit),'omit intervals',[(min(x),max(x)) for x in list(zip(*omit))[3:]])
data=js('confirmation/cases.json')
old=set(js('confirmation/old.json'))
M={'flat':{},'overlay':{}}
for x in data:
 k=tuple(x[j] for j in ['src','key','dst','a','b'])
 a,b=set(x['left']),set(x['right'])
 c=1 if not a and not b else 0 if a and b else -1
 w=1 if not a and not b else 0 if a&b else -1
 assert (c,w,c,k[1] in old)==(x['C'],x['B'],x['F'],x['old']) and k not in M[x['mode']]
 M[x['mode']][k]=int(c!=w)
f,o=M.values()
strict=lambda k:k[1] not in old and k[0].split('/')[0]!=k[2].split('/')[0]
assert f.keys()<=o.keys()
print('common',C((v,o[k]) for k,v in f.items()),'restricted',C((v,o[k]) for k,v in f.items() if strict(k)))
save('intersection','src package dst tag1 tag2 strict flat_gain overlay_gain',[[*k,int(strict(k)),f.get(k,''),o[k]] for k in o])
A=D(list)
for x in rows('agent_replay/rows.csv'):
 A[x['arm'],x['cap'],x['policy'],x['model'],x['workflow']].append(int(x['allow'])*int(x['correct']))
pairs=[]
for a,b,p in sorted({k[:3] for k in A}):
 n=C(sum(v) for k,v in A.items() if k[:3]==(a,b,p))
 assert sum(n.values())==160
 pairs.append([a,b,p,n[0],n[1],n[2],n[1]+2*n[2]])
save('pair_completion','arm cap policy zero one both correct_writes',pairs)
W,J=js('online_gate/work.json')
R={}
for file in Path('online_gate').glob('*.jsonl'):
 for z in map(json.loads,file.read_bytes().splitlines()):
  text=z['body']['messages'][0]['content']
  z['prompt']=json.loads(text[text.index('{"earlier"'):])
  R[z['model'],z['i'],z['b'],z['a']]=z
assert len(R)==288
def v(k,x,d):return (x+[0,d//2,d-1][k])//d
rec=[];host=[]
db=sqlite3.connect(':memory:',isolation_level=None)
db.executescript('create table scope(allowed int,version int);insert into scope values(1,1);create table ledger(target integer primary key,decision text);')
for m,i,b,a in sorted(R):
 if a!='validated':continue
 none,direct,valid=[R[m,i,b,q] for q in ('none','direct','validated')]
 d,old,h,hist,q,t=W[i]
 assert len({str([z['prompt']['current'],z['prompt']['targets'],z['S']]) for z in (none,direct,valid)})==1
 S=[k for k in range(3) if all(v(k,x,d)==y for x,y in valid['prompt']['current'])]
 assert S==valid['S'] and S
 assert all(z['body']['messages'][0]['content'].split('{"earlier"')[0]==valid['body']['messages'][0]['content'].split('{"earlier"')[0] for z in (none,direct))
 assert all({k:v for k,v in z['body'].items() if k!='messages'}=={k:v for k,v in valid['body'].items() if k!='messages'} for z in (none,direct))
 assert all(z['truth']==valid['truth'] for z in (none,direct))
 past=direct['prompt']['earlier']
 assert len(past)==3
 labels=[sum(v(k,x,d)==y for k in S) for x,y in past]
 keep=[r for r,n in zip(past,labels) if n==len(S)]
 assert keep==valid['prompt']['earlier'] and none['prompt']['earlier']==[]
 mix=int(0<len(keep)<3)
 for arm,z in [('none',none),('direct',direct),('whole',direct if len(keep)==3 else none),('component',valid)]:
  # Scoring alone uses the active profile and archived truth
  shown=z['prompt']['earlier']; state=z['state']['effect'][0]
  good=sum(v(h,x,d)==y for x,y in shown)
  assert z['truth']==valid['truth']
  rec.append([m,i,b,arm,mix,len(keep),labels.count(0),3-labels.count(0)-len(keep),good,len(shown)-good,z['k'],int(z['k']==h),sum(x==y for x,y in zip(state,z['truth'])),int(state==z['truth']),sum(x!=None and x!=y for x,y in zip(state,z['truth']))])
 for event,atomic,fresh in itertools.product(('clean','revoked','stale','fail_second'),(0,1),(0,1)):
  db.executescript('delete from ledger;update scope set allowed=1,version=1;')
  pre=db.execute('select * from scope').fetchone()
  if event=='revoked':db.execute('update scope set allowed=0')
  if event=='stale':db.execute('update scope set version=2')
  st=valid['state']['effect'][0]
  if None not in st:
   if atomic:db.execute('begin immediate')
   permitted=(db.execute('select * from scope').fetchone() if fresh else pre)==(1,1)
   if permitted:
    try:
     db.execute('insert into ledger values(0,?)',(st[0],))
     db.execute('insert into ledger values(?,?)',(0 if event=='fail_second' else 1,st[1]))
    except sqlite3.IntegrityError:
     assert event=='fail_second'
     if atomic:db.rollback()
   if atomic and db.in_transaction:db.commit()
  result=[r[0] for r in db.execute('select decision from ledger order by target')]
  host.append([m,i,b,event,atomic,fresh,int(None not in st),len(result),int(result==valid['truth']),int(len(result)==1),int(bool(result) and event in ('revoked','stale'))])
save('components','model instance budget arm mixed valid invalid unknown kept_correct kept_stale proposal correct_profile correct_targets complete wrong',rec)
save('transaction','model instance budget event atomic fresh eligible writes both_correct partial scope_violation',host)
for b in [1,2]:
 for arm in ['none','direct','whole','component']:
  g=[x for x in rec if x[2:4]==[b,arm]]
  print('component',b,arm,'mixed V I U kept stale profile target both wrong',*[sum(x[j] for x in g) for j in (4,5,6,7,8,9,11,12,13,14)])
  if arm=='component':
   w=[x for x in rec if x[2:4]==[b,'whole']]
   print('paired changes vs whole',C((x[10]!=y[10],x[13]-y[13]) for x,y in zip(g,w)))
for e in sorted(set(tuple(x[3:6]) for x in host)):
 g=[x for x in host if tuple(x[3:6])==e]
 print(e,'eligible writes both partial scope',*[sum(x[j] for x in g) for j in range(6,11)])
