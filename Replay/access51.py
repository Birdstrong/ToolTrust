"""Paired source-access sensitivity on saved simulated filters. No outages were observed."""
import json,sqlite3,time,statistics
from pathlib import Path

db=sqlite3.connect(':memory:')
db.execute('create table rules(i integer primary key,cut integer,rev integer)')
data=json.loads(Path('years.json').read_bytes())
db.executemany('insert into rules values(?,?,1)',[(i,x[0]) for i,x in enumerate(data)])
cache={i:(c,1) for i,(c,ys) in enumerate(data)}
for condition in ['current','unavailable','changed','unknown']:
 for method in ['direct','cache','scoped']:
  ok=bad=held=reads=0
  for i,(old,ys) in enumerate(data):
   new=4049-old if condition=='changed' else old
   rev=None if condition=='unknown' else 1+int(condition=='changed')
   db.execute('update rules set cut=?,rev=? where i=?',(new,rev,i))
   if method=='cache' or (method=='scoped' and rev==cache[i][1]):cut=cache[i][0]
   else:
    reads+=1
    cut=None if condition=='unavailable' else db.execute('select cut from rules where i=?',(i,)).fetchone()[0]
   if cut is None:held+=1;continue
   got={k:ys.count(k) if k>=cut else 0 for k in [2024,2025]}
   ref={k:sum(y==k and y>=new for y in ys) for k in [2024,2025]}
   ok+=int(got==ref);bad+=int(got!=ref)
  print(condition,method,ok,bad,held,reads)


# Rebuild one nine-configuration registry and its projected destinations per pair.
import itertools
cases=json.loads(Path('placement.json').read_bytes())
def rebuild():
 return [{v:tuple(3*b<=s for b,s in zip(v,x['sizes'])) for v in itertools.product(*x['mat'])} for x in cases]
reg=rebuild()
samples=[]
for _ in range(101):
 start=time.perf_counter_ns();rebuild();samples.append((time.perf_counter_ns()-start)/1e6)
print('registry',sum(map(len,reg)),len(json.dumps([x['mat'] for x in cases],separators=(',',':')).encode()),statistics.median(samples),sorted(samples)[95])
