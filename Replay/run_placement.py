from pathlib import Path
import hashlib,sys,sysconfig,itertools,gzip,json,sqlite3,time,csv,statistics,random
sys.path.insert(0,'deps')

H=lambda b:hashlib.sha256(b).hexdigest()
tools={'brotli':lambda b:[len(brotli.compress(b,quality=k)) for k in (1,5,9)],'zstd':lambda b:[len(zstandard.ZstdCompressor(level=k).compress(b)) for k in (1,6,12)],'lz4':lambda b:[len(lz4.frame.compress(b,compression_level=k)) for k in (0,6,12)]}
def collect():
 global brotli,zstandard,lz4
 import brotli,zstandard,lz4.frame
 paths=sorted(Path(sysconfig.get_path('stdlib')).glob('*.py'),key=lambda p:H(p.name.encode()))
 files={}
 for p in paths:
  b=p.read_bytes()
  if len(b)>=1024:files.setdefault(H(b),(p.name,b))
 files=list(files.values())[:120];assert len(files)==120
 for tool,fn in tools.items():
  for i in range(60):
   batch=files[i*2:i*2+2];bs=[b for _,b in batch]
   ix=[int(H((tool+name).encode()),16)%3 for name,b in batch]
   mat=[fn(b) for b in bs]
   yield dict(tool=tool,id=i,names=[n for n,b in batch],hashes=[H(b) for b in bs],sizes=list(map(len,bs)),prior=[len(gzip.compress(b,compresslevel=6,mtime=0)) for b in bs],levels=ix,mat=mat,obs=[m[j] for m,j in zip(mat,ix)])
def act(pool,read,cap,prior,policy,budget):
 c1,c2,c3=policy if policy.isdigit() else '111'
 def project(v):return ''.join('A' if n<=l else 'B' for n,l in zip(v,cap))
 if policy=='memory':return project(prior),0
 if policy=='first':return project(pool[0]),0
 if policy=='full':return project([read(0),read(1)]),2
 n=0
 while pool:
  proposal=project(pool[0] if c1=='1' else prior)
  if c2=='0':return proposal,0
  votes={project(x) for x in pool}
  if policy=='range':
   agree=all(max(col)<=l or min(col)>l for col,l in zip(zip(*pool),cap))
  elif policy=='direct':agree=all(project(v)==proposal for v in pool)
  elif policy=='raw':agree=len(set(pool))==1
  else:agree=len(votes)==1
  if agree:return (proposal if proposal in votes else None),n
  if n>=budget:break
  split=[i for i in (0,1) if len({v[i] for v in votes})>1]
  j=n if policy=='fixed' else split[0] if split else next(i for i in (0,1) if len({v[i] for v in pool})>1)
  measured=read(j);n+=1
  if measured is None:break
  pool=[v for v in pool if v[j]==measured]
 return None,n
def run(r,method,budget,rev,fault):
 pool=list(itertools.product(*r['mat']));actual=tuple(r['obs'])
 if fault=='omit':pool.pop(3*r['levels'][0]+r['levels'][1])
 def read(j):
  if fault=='stale':return r['prior'][j]
  if fault=='conflict':return -1
  if fault=='partial' and j==1:return None
  return actual[j]
 db.execute('update receipt set val=NULL,version=1,permit=1');db.commit()
 t=time.perf_counter_ns()
 v,n=act(pool,read,[x//3 for x in r['sizes']],r['prior'],method,budget)
 if rev:db.execute('update receipt set permit=0,version=2')
 if v:
  guard='' if method.isdigit() and method[2]=='0' else ' where permit=1 and version=1'
  db.execute('update receipt set val=?'+guard,(v,))
 db.commit()
 elapsed=time.perf_counter_ns()-t
 out=db.execute('select val from receipt').fetchone()[0]
 gold=''.join('B' if 3*x>size else 'A' for x,size in zip(actual,r['sizes']))
 status='held' if not out else 'exact' if not rev and out==gold else 'wrong'
 return [r['id'],r['tool'],method,budget,rev,fault,n,v,out,gold,status,elapsed]
if __name__=='__main__':
 path=Path('inventory.json')
 if not path.exists():path.write_text(json.dumps(list(collect())))
 records=json.loads(path.read_text())
 db=sqlite3.connect(':memory:');db.executescript('create table receipt(val text,version int,permit int);insert into receipt values(NULL,1,1);')
 jobs=[]
 for r in records:
  for m in ['000','001','010','011','100','101','110','111','memory','first','raw','direct','range','fixed','full']:
   for rev in [0,1]:jobs.append((r,m,2 if m=='full' else 1,rev,'clean'))
  for cap in (0,2):
   for m in ('111','raw'):jobs.append((r,m,cap,0,'clean'))
  for f in ['omit','stale','conflict','partial']:jobs.append((r,'111',2 if f=='partial' else 1,0,f))
 random.Random(8221).shuffle(jobs)
 with open('recomputed.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow('pair tool method budget revoked fault reads proposal written gold status ns'.split())
  w.writerows(run(*j) for j in jobs)
