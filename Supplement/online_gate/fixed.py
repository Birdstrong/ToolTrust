import json,collections,csv
from pathlib import Path
W,J=json.load(open('work.json'))
rows=[]
for p in Path('.').glob('*.jsonl'):
 for z in map(json.loads,p.read_text().splitlines()):
  i=z['i'];d,old,h,hist,q,t=W[i]
  def v(k,x):return [x//d,(2*x+d)//(2*d),-(-x//d)][k]
  S=[k for k in range(3) if all(v(k,x)==v(h,x) for x in q[:z['b']])]
  assert S==z['S']
  for mode in ['effect','raw']:
   a=[]
   for x in t:
    val=v(1,x)
    ok=all(((v(S[0],x)==v(k,x) and (val>=5)==(v(k,x)>=5)) if mode=='raw' else (val>=5)==(v(k,x)>=5)) for k in S)
    a.append(('review' if val>=5 else 'accept') if ok else None)
   rows.append([z['model'],z['j'],i,z['a'],z['b'],mode,z['k'],a==z['state'][mode][0],a==z['truth'],len(S)])
print(collections.Counter((x[5],x[7]) for x in rows))
print(collections.Counter((x[4],x[5],x[8]) for x in rows))
with open('fixedB.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('model job workflow arm cap rule profile same_state fixed_complete survivors'.split());w.writerows(rows)

