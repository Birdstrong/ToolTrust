"""Isolated factorial replay, with sqlite-utils 2.0 in RUN/new. No remote services."""
from pathlib import Path
import sys,sqlite3,random,importlib.metadata as md,csv
if not __debug__: raise SystemExit('Run with checks enabled')
src=Path(sys.argv[1]).resolve()/'Study71'
run=Path(sys.argv[2]).resolve()
out=Path(sys.argv[3]).resolve()
out.mkdir(parents=True,exist_ok=False)
sys.path.insert(0,str(src))
from run71 import replies
from cli71 import prepare,read,install
from common71 import load,enc,digest,catalogs
from policy71 import info,payload,select,check,gate,reconstruct
w,mem=load(src/'input.json'),load(src/'memory.json')
cmd=install(run,'new')
assert len(w)==len(mem)==208
calls=replies(src)
assert len(calls)==624
db=sqlite3.connect(':memory:')
db.execute('create table page(win,num,body,primary key(win,num)) without rowid')
plans=[]
for i,x in enumerate(w):
    assert digest(enc(x))==mem[i]['source']
    pages,ms,prices,bits=info(x,mem[i])
    plans.append((ms,prices,bits))
    db.executemany('insert into page values (?,?,?)',[(i,j,payload(x,p)) for j,p in enumerate(pages) if p])
db.commit()
jobs=[(i,s,r,v) for i in range(208) for s in catalogs for r in (0,1) for v in (0,1)]
random.Random(8901).shuffle(jobs)
path=out/'reports.db'
prepare(path,len(jobs))
rows=[]
for tid,(i,s,r,v) in enumerate(jobs):
    p=calls[i,s]
    state='intent';price=charged=0
    if p is not None and (not v or gate(i,s,mem[i],p,'tt')):
        ms,pr,bits=plans[i]
        if not r:bits=(1<<len(w[i]['rows']))-1
        pick,proof=select('exact',ms,pr,bits)
        check(ms,pr,bits,pick,proof)
        price=sum(pr[k] for k in pick)
        state='budget'
        if price<=512:
            items=[db.execute('select body from page where win=? and num=?',(i,k)).fetchone()[0] for k in pick]
            charged=sum(map(len,items));assert charged==price
            sel=reconstruct(items,bits)
            state=cmd(path,tid,p,sel,False)
            assert state=='ok'
    rows.append([tid,i,s,r,v,p,state,price,charged])
db.close()
conn=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
assert conn.execute('pragma integrity_check').fetchone()[0]=='ok'
assert conn.execute('select count(*) from reports').fetchone()[0]==2*len(rows)
with (out/'trials.csv').open('w',newline='',encoding='utf8') as f:
    writer=csv.writer(f)
    writer.writerow('trial window scenario reuse veto proposed status planned charged rows'.split())
    for row in rows:
        writer.writerow(row+[enc(read(conn,row[0])).decode()])
conn.close()
print(sys.version.split()[0],sqlite3.sqlite_version,[(n,md.version(n)) for n in ['sqlite-utils','click','click-default-group','tabulate']])
print('Read back both queues for',len(rows),'policy trials')

