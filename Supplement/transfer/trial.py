import sys
sys.dont_write_bytecode=True
from cohort import *
import csv,time,random,sqlite3,statistics
from packaging.specifiers import SpecifierSet
assert stats['B']>0
methods=['unique','raw','singleton','majority','state','full','effect','C2','reuse']
def decide(m,key,fields,pool,read,limit,perm,trust):
 if not all(perm) or not all(trust):return None,0,0,'reject'
 n=cost=0;ids=list(range(len(pool)));todo=list(range(len(fields)))
 def check(j,v):
  nonlocal cost
  cost+=1
  return v is not None and all(s.contains(v) for s in fields[j])
 def finish(v,why):return ((key,int(v)) if v is not None else None),n,cost,why
 if m=='reuse':return finish(1,'historic')
 if m in ['state','full']:
  passed=True
  for j in todo:
   if n==limit:return finish(None,'budget')
   n+=1;ok=check(j,read(j));passed=passed and ok
   if m=='state' and not ok:return finish(False,'witness')
  return finish(passed,'direct')
 matrix=[[check(j,row[j]) for j in todo] for row in pool]
 verdict=[all(row) for row in matrix]
 while True:
  if not ids:return finish(None,'empty')
  votes=[verdict[i] for i in ids]
  if len(ids)==1 or (m=='raw' and len({pool[i] for i in ids})==1) or (m in ['effect','C2'] and len(set(votes))==1):
   return finish(votes[0],'proof')
  if not todo or n>=limit or m=='unique':
   if m=='majority' and 2*sum(votes)!=len(votes):return finish(2*sum(votes)>len(votes),'vote')
   return finish(None,'unresolved')
  j=todo[0]
  if m=='C2':j=next((f for f in todo if len({matrix[i][f] for i in ids})>1),j)
  todo.remove(j);v=read(j);n+=1;ids=[i for i in ids if pool[i][j]==v]
def save(name,head,rows):
 with open(name+'.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
def run():
 result=[];controls=[];rng=random.Random(2026)
 db=sqlite3.connect(':memory:');db.execute('create table verdicts(id integer primary key,plan integer,decision integer)')
 for plan in plans:
  key=plan['id'];raw=plan['raw'];gold=plan['gold']
  dep=sorted({k for k,s in plan['req']})
  fields=[[SpecifierSet(s) for k,s in plan['req'] if k==name] for name in dep]
  yes=[True]*3;no=[True,False,True]
  for label,perm,trust in [('revoked',no,yes),('untrusted',yes,no)]:
   for m in methods:
    z=decide(m,key,fields,raw,None,1,perm,trust)
    assert z==(None,0,0,'reject');controls.append([key,label,m,'reject'])
  for h in range(3):
   for budget,lim in [('zero',0),('one',1),('full',len(dep))]:
    scores={};timing=collections.defaultdict(list);ms=methods.copy()
    for rep in range(6):
     rng.shuffle(ms)
     for m in ms:
      calls=[]
      def read(j):calls.append(j);return raw[h][j]
      tic=time.perf_counter_ns()
      answer=decide(m,key,fields,raw,read,lim,yes,yes)
      elapsed=time.perf_counter_ns()-tic
      assert len(calls)==answer[1]<=lim
      if rep:timing[m].append(elapsed/1000);assert answer==scores[m]
      else:scores[m]=answer
    solvable=any(a[0]==(key,gold[h]) and m not in ('reuse','majority') for m,a in scores.items())
    for m,(act,n,cost,why) in scores.items():
     if act is not None:db.execute('insert into verdicts values(?,?,?)',(len(result),*act))
     ok=int(act==(key,gold[h]));err=int(act!=None and not ok)
     result.append([key,plan['cat'],h,budget,m,gold[h],act[1] if act else None,ok,err,int(act==None),int(act==None and solvable),n,cost,statistics.median(timing[m]),why])
 for i,k,v in db.execute('select * from verdicts'):assert k==result[i][0] and v==result[i][6]
 save('trials','id stratum active budget method oracle verdict correct wrong abstain missed reads checks us reason',result)
 save('controls','id type method decision',controls)
 summary=[]
 for budget in ['zero','one','full']:
  for m in methods:
   q=[r for r in result if r[3:5]==[budget,m]];times=sorted(r[13] for r in q)
   summary.append([budget,m,*[sum(r[k] for r in q) for k in range(7,13)],round(statistics.median(times),2),round(times[math.ceil(.95*len(q))-1],2)])
 save('summary','budget method correct wrong abstain missed reads checks median_us p95_us',summary)
 print('D controls',len(controls),'writes',db.execute('select count(*) from verdicts').fetchone())
if __name__=='__main__':run()

