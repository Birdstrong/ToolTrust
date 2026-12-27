import json,csv,sys,hashlib,urllib.request,shutil,subprocess,tempfile
from pathlib import Path
import numpy as np
def load(n):return json.loads(Path(n+'.json').read_bytes())
W=load('workflows');B=load('new17');A=load('old17')
assert A==B
def project(d,v):
 if d in ('django','flask'):return v
 return 'review' if (v>=2 if d=='pandas' else v>1) else 'accept'
ref={(i,t,m):(v,y,n,k) for i,c,m,t,n,v,y,k in load('mechanism') if c=='coherent'}
res=[]
for i,w in enumerate(W):
 p=B[i];h=w['h'];d=w['d']
 for m in ['select','full','shared']:
  root=(h+1)%len(p) if m=='shared' else h
  ks=list(range(len(p)));reads=0
  for j in range(6):
   if m!='full' and len(ks)<=1:break
   ks=[k for k in ks if p[k][j]==p[root][j]];reads+=1
  for t in [6,7]:
   y=project(d,A[i][h][t]);z={project(d,p[k][t]) for k in ks}
   v=next(iter(z)) if len(z)==1 else None
   assert (v,y,reads if t==6 else 0,ks)==ref[i,t,m]
   res.append([i,d,t,m,len(ks),len(z),v,y,int(v==y),int(v!=None and v!=y),reads if t==6 else 0])
with open('paired.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow('index domain target policy profiles outcomes proposal expected correct wrong reads'.split());w.writerows(res)
for m in ['select','full','shared']:
 a=[x for x in res if x[3]==m]
 print(m,'correct wrong reads',np.sum([x[-3:] for x in a],axis=0),'unique-only correct',sum(x[8] for x in a if x[4]==1))
print('unresolved',[(z[0],z[1],z[2],z[5],z[8]) for z in res if z[3]=='select' and z[4]>1])
G=np.zeros((80,4),int)
for z in csv.DictReader(open('gate.csv')):G[int(z['i']),2*int(z['correct'])+int(z['allowed'])]+=1
assert (G.sum(1)==4).all()
H=G[np.random.default_rng(18).integers(0,80,(20000,80))].sum(1)
print('blocked incorrect, allowed incorrect, blocked correct, allowed correct',G.sum(0),'retention interval',np.quantile(H[:,3]/H[:,2:].sum(1),[.025,.975]))
if len(sys.argv)>1:
 with tempfile.TemporaryDirectory() as tmp:
  t=Path(tmp)
  for n,(url,h) in load('inputs').items():
   if sys.argv[1]=='--download':urllib.request.urlretrieve(url,t/n)
   else:shutil.copy(Path(sys.argv[1])/n,t)
   assert hashlib.sha256((t/n).read_bytes()).hexdigest()==h
  subprocess.run([sys.executable,str(Path('external.py').resolve())],cwd=t,check=True)
  for n in ['personas.csv','time_audit.csv']:shutil.copy(t/n,n)
