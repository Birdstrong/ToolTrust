import ast,sys,collections
from pathlib import Path
from packaging.specifiers import SpecifierSet
import json,csv
# Run only the original policy definition. No cohort module, reference values or active identifier in its globals.
node=next(x for x in ast.parse(Path('trial.py').read_text(encoding='utf-8-sig')).body if isinstance(x,ast.FunctionDef) and x.name=='decide')
scope={'__builtins__':{k:getattr(__import__('builtins'),k) for k in ['list','all','len','range','set','int','next','sum']}}
exec(compile(ast.Module(body=[node],type_ignores=[]),'policy','exec'),scope)
D=json.loads(Path('vectors.json').read_bytes())
r=list(csv.DictReader(open('trials.csv')))
idx={(int(x['id']),int(x['active']),x['method']):x['verdict'] for x in r if x['budget']=='one'}
counts=collections.Counter();seen=0
recheck=[]
for x in D:
 i=x['id'];p=list(map(tuple,x['raw']));f=[[SpecifierSet(s) for n,s in x['req'] if int(n[1:])==j] for j in range(len(p[0]))]
 for omit in [-1,0,1,2]:
  for h in range(3):
   if omit==h:continue
   for a in ['C2','effect','raw','singleton','majority','state','full']:
    pool=[v for k,v in enumerate(p) if k!=omit][::-1]
    obs=iter([p[h]]);valid=[True]*len(pool)
    action,n,c,why=scope['decide'](a,'masked',f,pool,lambda j:next(obs)[j],1,valid,valid)
    y='' if action is None else str(action[1])
    if omit<0 and a=='C2':
     matrix=[[all(v is not None and s.contains(v) for s in f[j]) for j,v in enumerate(row)] for row in p]
     verdict=list(map(all,matrix))
     left=list(range(3))
     if n:
      field=next(j for j in range(len(f)) if len({r[j] for r in matrix})>1)
      left=[k for k in left if p[k][field]==p[h][field]]
     assert y==(str(int(verdict[left[0]])) if len({verdict[k] for k in left})==1 else '')
     recheck.append([i,h,str(left),y if len(left)==1 else '',y if len({p[k] for k in left})==1 else '',y])
    if omit<0:assert y==idx[i,h,a];seen+=1
    else:counts[omit,a,int(not y)]+=1
print('masked and reversed replay',seen)
with open('reduced.csv','w',newline='') as fp:
 w=csv.writer(fp);w.writerow(['removed','method','decided','abstain'])
 for om,a in sorted({k[:2] for k in counts}):w.writerow([om,a,counts[om,a,0],counts[om,a,1]])

with open('transcripts.csv') as f:
 ref=[[int(z['plan']),int(z['env']),z['ids'],z['unique'],z['raw'],z['C2']] for z in csv.DictReader(f)]
assert recheck==ref
print('matched policy transcripts verified',len(ref))
