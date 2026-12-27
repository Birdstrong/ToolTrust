import csv,itertools
from pathlib import Path
p=Path(__file__).parent
rows=list(csv.DictReader(open(p/'local.csv')))
out=[]
for bits in itertools.product('01',repeat=3):
 k=''.join(bits)
 a,b=([r for r in rows if r['method']==k and r['budget']=='1' and r['revoked']==v and r['fault']=='clean'] for v in '01')
 for group in (a,b):
  assert len(group)==len({(r['pair'],r['tool']) for r in group})==180
  for r in group:
   assert r['status']==('held' if not r['written'] else 'exact' if r['revoked']=='0' and r['written']==r['gold'] else 'wrong')
 vals=[sum(r['status']==s for r in a) for s in ('exact','wrong','held')]+[sum(int(r['reads']) for r in a),sum(bool(r['written']) for r in b)]
 out.append([*bits,*vals])
 print(k,vals)
with open(p/'components.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('C1 C2 C3 exact wrong held reads late'.split());w.writerows(out)

