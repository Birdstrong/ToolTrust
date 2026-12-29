"""Public revision metadata. No checkout, no row filtering on results."""
from common71 import *
import subprocess as sp,time
def collect(dir,n,rev):
    data=sp.check_output(['git','-C',str(dir/n),'log','--first-parent','--diff-merges=first-parent','--no-renames','--no-ext-diff','--no-textconv','--format=%x1e%H','--numstat','-z','-n','256',rev,'--'])
    commits=[]
    for block in data.split(b'\x1e')[1:]:
        sha=block[:40].decode()
        files=[]
        for line in block[40:].strip(b'\0\n').split(b'\0'):
            if not line:continue
            a,b,path=line.split(b'\t',2)
            if path.endswith(b'.py') and a!=b'-':
                files.append([digest(path)[:16],int(a)+int(b)])
        commits.append([sha,files])
    assert len(commits)==256
    return [dict(repo=n,window=k,commits=[s for s,f in commits[k*16:k*16+16]],
             rows=[[j,p,x] for j,(_,ff) in enumerate(commits[k*16:k*16+16]) for p,x in ff][:64]) for k in range(16)]
if __name__=='__main__':
    d=P(sys.argv[1]); assert load(d/'lock.json')==lock()
    start=time.perf_counter_ns()
    rows=[w for n,v in refs.items() if v for w in collect(d/'repos',n,v)]
    save(d/'input.json',rows)
    print(len(rows),'windows',time.perf_counter_ns()-start,'ns')

