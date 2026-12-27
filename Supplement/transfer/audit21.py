import csv,json,re,operator,math,collections
from pathlib import Path
import numpy as np
def read(n):return list(csv.DictReader(open(n+'.csv',encoding='utf-8-sig')))
def save(name,rows):
 with open(name+'.csv','w',newline='') as f:
  w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
# Independent comparator only for observed releases and clauses.
def number(s):
 a=re.fullmatch(r'(\d+(?:\.\d+)*)(?:\.post(\d+))?',s);assert a,s
 v=list(map(int,a[1].split('.')));assert len(v)<=5
 return tuple(v+[0]*(5-len(v))+[int(a[2] or -1)])
def test(v,s):
 op,b,w=re.fullmatch(r'([<>=!~]+)(\d+(?:\.\d+)*)(\.\*)?',s).groups()
 if v is None:return False
 x,y=number(v),number(b)
 if w:
  k=len(b.split('.'));assert op in ['==','!=']
  return (x[:k]==y[:k])==(op=='==')
 if op=='~=':
  k=len(b.split('.'))-1;return x>=y and x[:k]==y[:k]
 return {'==':operator.eq,'!=':operator.ne,'>':operator.gt,'>=':operator.ge,'<':operator.lt,'<=':operator.le}[op](x,y)
V=json.loads(Path('vectors.json').read_bytes())
T=read('trials');assert len(T)==6966
M={};gold={}
for z in V:
 i=z['id'];p=z['raw'];req=z['req']
 m=[[all([test(v,c) for n,s in req if int(n[1:])==j for c in s.split(',')]) for j,v in enumerate(row)] for row in p]
 M[i]=m
 for j,x in enumerate(m):gold[i,j]=int(all(x))
def score(y,v):
 return np.array([int(v==y),int(v!=None and v!=y),int(v==None)])
R={};details=[]
for z in T:
 i,h=int(z['id']),int(z['active']);y=gold[i,h];v=int(z['verdict']) if z['verdict'] else None
 assert y==int(z['oracle']) and list(score(y,v))==[int(z[k]) for k in ['correct','wrong','abstain']]
 if z['budget']=='one':R[z['method'],i,h]=v
 if z['method']=='C2':
  p=V[i]['raw'];ids=list(range(3));todo=list(range(len(p[0])));cap={'zero':0,'one':1,'full':len(todo)}[z['budget']]
  reads=0
  while reads<cap and len({gold[i,k] for k in ids})>1:
   j=next(j for j in todo if len({M[i][k][j] for k in ids})>1)
   todo.remove(j);reads+=1;obs=p[h][j];ids=[k for k in ids if p[k][j]==obs]
  assert reads==int(z['reads']) and v==(gold[i,ids[0]] if len({gold[i,k] for k in ids})==1 else None)
  if z['budget']=='one':
   for a,release in [('matched_unique',len(ids)==1),('matched_raw',len({tuple(p[k]) for k in ids})==1)]:
    R[a,i,h]=gold[i,ids[0]] if release else None
   details.append(dict(plan=i,env=h,ids=str(ids),truth=y,unique=R['matched_unique',i,h],raw=R['matched_raw',i,h],C2=v))
save('transcripts',details)
assert len(R)==11*258
agg=[];comp=[];rng=np.random.default_rng(2101);I=rng.integers(86,size=(20000,86))
def exact(x):
 counts={0:1}
 for u in x:
  d=collections.Counter()
  for k,n in counts.items():d[k+int(u)]+=n;d[k-int(u)]+=n
  counts=d
 return sum(n for k,n in counts.items() if abs(k)>=abs(sum(x)))/2**len(x)
for a in sorted(set(q[0] for q in R)):
 for group,envs in [('all',[0,1,2]),('E0',[0]),('E1',[1]),('E2',[2]),('omit0',[1,2]),('omit1',[0,2]),('omit2',[0,1])]:
  c=collections.Counter((gold[i,h],R[a,i,h]) for i in range(86) for h in envs)
  agg.append(dict(method=a,group=group,correct=c[1,1]+c[0,0],wrong=c[0,1]+c[1,0],abstain=c[0,None]+c[1,None],pass_pass=c[1,1],pass_hold=c[1,0],pass_defer=c[1,None],hold_pass=c[0,1],hold_hold=c[0,0],hold_defer=c[0,None]))
 if a=='C2':continue
 dif=np.array([[score(gold[i,h],R['C2',i,h])-score(gold[i,h],R[a,i,h]) for h in range(3)] for i in range(86)])
 for j,metric in enumerate(['correct','wrong','defer']):
  x=dif[:,:,j].sum(1);lo,hi=np.percentile(100*x[I].sum(1)/258,[2.5,97.5])
  comp.append(dict(reference=a,metric=metric,delta=int(x.sum()),pp=x.sum()*100/258,lo=lo,hi=hi,plus=int((x>0).sum()),minus=int((x<0).sum()),ties=int((x==0).sum()),p=exact(x),holm=''))
for keys in [['state','majority','effect'],['matched_raw','matched_unique']]:
 group=sorted([z for z in comp if z['metric']=='correct' and z['reference'] in keys],key=lambda x:x['p'])
 v=0
 for j,z in enumerate(group):v=max(v,min(1,z['p']*(len(group)-j)));z['holm']=v
save('strata',agg);save('comparisons',comp)
print('258 labels, 6966 outcomes and 774 C2 paths checked')

