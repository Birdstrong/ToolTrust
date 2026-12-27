from pathlib import Path
import csv,json
base=Path(__file__).parent
for name,want in [('clock',(96,39,90,6,2)),('git',(45,36,36,9,3))]:
 cases=json.loads((base/(name+'cases.json')).read_text())
 raw=effect=miss=0
 for i,r in enumerate(cases):
  m=r['mat'];active=i%3 if name=='clock' else (i//3)%3
  assert len(m)==3 and r['obs']==m[active]
  def classify(v):
   if name=='clock':return ''.join('A' if 9<=x<17 else 'B' for x in v)
   return ''.join('B' if x=='set' else 'A' for x in v)
  assert classify(r['obs'])==r['gold']
  raw+=len(set(map(tuple,m)))==1
  effect+=len(set(map(classify,m)))==1
  other={classify(x) for j,x in enumerate(m) if j!=active}
  miss+=len(other)==1 and r['gold'] not in other
 with (base/(name+'_results.csv')).open() as f:
  runs=[r for r in csv.DictReader(f) if r['model']=='Host']
 for policy in ('fixed','target'):
  rows=[r for r in runs if r['policy']==policy]
  assert len(rows)==len(cases) and all(r['status']=='exact' and int(r['reads'])<=1 for r in rows)
  result=len(rows),raw,effect,sum(int(r['reads']) for r in rows),miss
  print(name,policy,result)
  assert result==want


# Time-zone stress test. Each entry is three historical hours, one active hour and multiplicity.
H=json.loads((base/'hours.json').read_bytes())
n=errors=0
for *old,current,count in H:
    n+=count
    classes={9<=h<17 for h in old}
    errors+=count*int(len(classes)==1 and (9<=current<17) not in classes)
print('Timezone stress test',n,errors)
assert n==56352 and errors==4
