import json,sqlite3,itertools,collections,time,statistics,sys
from pathlib import Path as P
# Count distinct retained Python objects including reused small ints and list slots.
for n in (3,10,30,100):
 a=[(j,k,(int(j>=n//2),int(k>=n//2))) for j in range(n) for k in range(n)]
 seen=set()
 def deep(x):
  if id(x) in seen:return 0
  seen.add(id(x))
  return sys.getsizeof(x)+(sum(deep(z) for z in x) if type(x) in [list,tuple] else 0)
 print(n,deep(a))
# Isolated SQL audit of already validated reports under four commit predicates
v=[r for r in json.load(open('events.json')) if r['arm']=='joint' and r['condition']=='live' and r['commit']]
assert len(v)==44
db=sqlite3.connect(':memory:')
db.executescript('create table destination(id int primary key,rev int,body text); create table grant54(id int primary key,epoch int);')
with open('recomputed.csv','w') as out:
 print('i,arm,schedule,written',file=out)
 for k,(r,a,s) in enumerate(itertools.product(v,['target','reread','atomic','hold'],['stable','target','grant'])):
  with db:
   db.execute('insert into destination values(?,1,null)',(k,));db.execute('insert into grant54 values(?,1)',(k,))
  active=db.execute('select epoch from grant54 where id=?',(k,)).fetchone()[0]
  with db:
   if s=='target':db.execute('update destination set rev=2 where id=?',(k,))
   if s=='grant':db.execute('update grant54 set epoch=2 where id=?',(k,))
  with db:
   if a!='hold' and active==1:
    sql='update destination set body=? where id=? and rev=1'
    if a=='atomic':sql+=' and (select epoch from grant54 where id=destination.id)=1'
    if a=='reread':sql='update destination set body=? where id=?'
    db.execute(sql,(json.dumps(r['counts']),k))
  written=int(db.execute('select body from destination where id=?',(k,)).fetchone()[0]!=None)
  print(r['i'],a,s,written,sep=',',file=out)
