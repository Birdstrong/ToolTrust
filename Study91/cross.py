"""Isolated two-version replay of the same proposals. Run each version in a fresh process."""
from pathlib import Path as P
import sys,random,sqlite3,json,tempfile,gzip
if not __debug__:raise SystemExit('enable assertions')
src=P(sys.argv[1]).resolve()/'Study71'
sys.path.insert(0,str(src))
from run71 import replies
from common71 import load,enc,catalogs
from policy71 import info,gate,select,check,reconstruct,payload
from cli71 import prepare,install,read
ver=sys.argv[3];cmd=install(P(sys.argv[2]),ver)
calls=replies(src)
X=load(src/'input.json');mem=load(src/'memory.json')
jobs=[]
for i,x in enumerate(X):
    pages,m,w,b=info(x,mem[i])
    for plan,veto in [('fixed',0),('exact',0),('exact',1),('leaf',1)]:
        pick,proof=select(plan,m,w,b)
        if plan=='exact':check(m,w,b,pick,proof)
        cost=sum(w[j] for j in pick)
        for s in catalogs:
            p=calls[i,s]
            st='veto' if veto and not gate(i,s,mem[i],p,'tt') else ('cap' if cost>512 else 'ok')
            chosen=reconstruct([payload(x,pages[j]) for j in pick],b) if st=='ok' else None
            for verb in (('saved',) if ver=='old' else ('saved','repair')):
                jobs.append([i,s,plan,veto,verb,p,st,chosen])
random.Random(9101).shuffle(jobs)
with tempfile.TemporaryDirectory() as td:
    path=P(td)/'trial.db'
    prepare(path,len(jobs))
    for t,(*_,verb,p,st,chosen) in enumerate(jobs):
        if st=='ok':assert cmd(path,t,p,chosen,verb=='saved')=='ok'
    db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
    assert db.execute('pragma integrity_check').fetchone()==('ok',)
    with gzip.open(sys.argv[4],'xb') as f:
        for t,r in enumerate(jobs):
            f.write(enc(r[:-1]+[read(db,t)])+b'\n')
    db.close()
print(ver,len(jobs))

