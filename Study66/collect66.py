"""Read only public objects in pinned, no-checkout research clones. No source text in exports."""
from common66 import *
from concurrent.futures import ThreadPoolExecutor
def read(r,span,mode,tail=()):
 a=time.perf_counter_ns()
 raw=git(r,'log','--first-parent','--no-merges','--full-history','--no-renames','--no-ext-diff','--no-textconv','--format=%x1e%H','-z','--'+mode,span,'--',*tail)
 t=time.perf_counter_ns()-a
 out={}
 for el in raw.split(b'\x1e')[1:]:
    c=el[:40].decode();assert len(c)==40
    for line in el[40:].strip(b'\0\n').split(b'\0'):
        if not line:continue
        if mode=='name-only':s=line;n=None
        else:
            a,b,s=line.split(b'\t',2);n=-1 if a==b'-' else int(a)+int(b)
        key=(c,s.decode('utf8'))
        assert key not in out
        out[key]=n
 return out,t
def window(d,name,idx):
 r=d/'repos'/name
 revs=git(r,'rev-list','--first-parent','--no-merges','--max-count=409',repos[name]).decode().split()
 assert len(revs)==409
 a,b=revs[24*idx+24],revs[24*idx]
 span=a+'..'+b
 meta,ms=read(r,span,'name-only')
 oracle,bulk=read(r,span,'numstat')
 assert set(meta)==set(oracle),(name,idx)
 filtered,bt=read(r,span,'numstat',(':(glob)**/*.py',))
 assert filtered=={k:v for k,v in oracle.items() if k[1].endswith('.py')}
 keys=sorted(meta)
 rows=[[c,f,oracle[c,f]] for c,f in keys]
 def one(q):
    i,k=q
    x,t=read(r,k+'^..'+k,'numstat') if not i else read(r,span,'numstat',(':(literal)'+k,))
    assert x=={a:v for a,v in oracle.items() if a[i]==k},(name,idx,q)
    return t
 checks=[(i,k) for i in range(2) for k in sorted({a[i] for a in keys if a[1].endswith('.py')})]
 ticks=[one(q) for q in checks] if idx<16 else []
 save(d/(name+str(idx)+'.json'),dict(repo=name,window=idx,span=span,rows=rows,manifest_ns=ms,bulk_ns=bulk,filter_ns=bt,ticks=ticks))
 print(name,idx,len(rows),len(ticks),flush=True)
if __name__=='__main__':
 d=P(sys.argv[1]);jobs=[(n,j) for j in range(16,-1,-1) for n in repos]
 with ThreadPoolExecutor(max_workers=5) as pool:
    pending=[pool.submit(window,d,n,j) for n,j in jobs if not (d/(n+str(j)+'.json')).exists()]
    for f in pending:f.result()
 save(d/'windows.json',[load(d/(n+str(j)+'.json')) for n,j in jobs])

