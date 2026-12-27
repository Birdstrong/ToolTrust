from cohort import plans
from packaging.specifiers import SpecifierSet
import numpy as np,csv,json
rng=np.random.default_rng(821)
data=[]
with open('field_pairs.csv','w',newline='') as f:
 w=csv.writer(f)
 w.writerow('plan snapshot field gold raw witness verdict'.split())
 for p in plans:
  x=p['raw']
  n=len(x[0])
  M=[[v is not None and all(SpecifierSet(s).contains(v) for k,s in p['req'] if int(k[1:])==j) for j,v in enumerate(row)] for row in x]
  V=list(map(all,M))
  rows=[]
  for h,row in enumerate(x):
   for j,val in enumerate(row):
    ids=[i for i,r in enumerate(x) if r[j]==val]
    y=int(V[ids[0]])
    a=[y if len({x[i] for i in ids})==1 else -1,
       1 if all(V[i] for i in ids) else 0 if any(all(not M[i][k] for i in ids) for k in range(n)) else -1,
       y if len({V[i] for i in ids})==1 else -1]
    g=p['gold'][h]
    w.writerow([p['id'],h,j,g,*a])
    rows.append([[int(z==g),int(z>=0 and z!=g),int(z<0)] for z in a])
  data.append((len(set(V))>1,n,np.mean(rows,axis=0)))
out={}
for name,k in [('all',0),('discordant',1),('multi',2)]:
 X=np.array([r for flag,n,r in data if not k or flag and n>=k])
 D=X[:,2,0,None]-X[:,:2,0]
 B=D[rng.integers(len(X),size=(20000,len(X)))].mean(1)
 out[name]=[len(X),X.mean(0).round(6).tolist(),D.mean(0).tolist(),np.percentile(B,[2.5,97.5],axis=0).tolist()]
print(out)
open('sensitivity.json','w').write(json.dumps(out,indent=2))
with open('witness.csv','w',newline='') as f:
 w=csv.writer(f)
 w.writerow(['plan','env','witness','C2','truth'])
 for r in csv.DictReader(open('transcripts.csv')):
  p=plans[int(r['plan'])]
  rows=[p['raw'][i] for i in json.loads(r['ids'])]
  cols=[[x[int(k[1:])] is not None and SpecifierSet(s).contains(x[int(k[1:])]) for x in rows] for k,s in p['req']]
  v=1 if all(map(all,cols)) else 0 if not all(map(any,cols)) else -1
  w.writerow([r['plan'],r['env'],v,r['C2'],r['truth']])
from collections import Counter
print(Counter((r['witness'],r['C2']) for r in csv.DictReader(open('witness.csv'))))
print(Counter((r['verdict'],r['witness']) for r in csv.DictReader(open('field_pairs.csv'))))
