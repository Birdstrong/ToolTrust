"""Replay only recorded proposals. No inference required. sqlite-utils 2.0 installed under RUN/new."""
import sys,sqlite3,random,json,gzip,tempfile
from pathlib import Path as P
if not __debug__:raise RuntimeError('assertions required')
core=P(sys.argv[1]).resolve()/'Study71'
sys.path.insert(0,str(core))
from common71 import load,enc,catalogs,digest
from policy71 import info,payload,select,check,gate,reconstruct,oldpos
from run71 import replies
from cli71 import prepare,install
install(P(sys.argv[2]),'new')
from sqlite_utils.cli import cli
from click.testing import CliRunner
runner=CliRunner()
calls=replies(core)
wins,mem=load(core/'input.json'),load(core/'memory.json')
assert len(calls)==624 and len(wins)==len(mem)==208
rank=list(range(208));random.Random(9001).shuffle(rank)
# The plan depends only on the window. Cache the checked plan, not its fetched contents.
plans=[]
for i,x in enumerate(wins):
    assert digest(enc(x))==mem[i]['source']
    pages,m,w,b=info(x,mem[i])
    pick,proof=select('exact',m,w,b)
    check(m,w,b,pick,proof)
    plans.append((sum(w[j] for j in pick),[payload(x,pages[j]) for j in pick],b))
def execute(path,pct,t):
    prepare(path,1248)
    writes=[]; log=[]
    for i in range(208):
        flip=(rank[i]+t)%100<pct
        modified=dict(mem[i],queue=mem[i]['queue']^int(flip))
        price,pages,b=plans[i]
        for s in catalogs:
            p=calls[i,s]
            ok=gate(i,s,modified,p,'tt')
            for ask in [0,1]:
                tid=len(log)
                question=ask and not ok
                allow=ok or (question and p==oldpos(i)^int(s=='switch'))
                status='hold';paid=0
                if allow:
                    status='budget'
                    if price<=512:
                        paid=sum(map(len,pages));assert paid==price
                        sel=reconstruct(pages,b)
                        writes.append(dict(id=f'{tid}/{p}',selection=enc(sel).decode()))
                        status='ok'
                log.append([pct,t,i,s,ask,int(flip),p,int(question),paid,status])
    # Each branch has its own two physical rows. A single CLI invocation amortizes startup.
    response=runner.invoke(cli,['insert',str(path),'reports','-','--pk','id','--replace'],input=enc(writes))
    if response.exit_code:raise RuntimeError(response.exception)
    db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
    try:
        data={k:[v,n,e] for k,v,n,e in db.execute('select id,selection,note,epoch from reports join grants using(id)')}
        assert len(data)==2496
        for tid,r in enumerate(log):
            yield enc(r+[data[f'{tid}/0'],data[f'{tid}/1']])+b'\n'
    finally:db.close()
with gzip.open(sys.argv[3],'xb',compresslevel=5) as out:
    for pct in (0,1,5,10,20):
        for t in range(100):
            with tempfile.TemporaryDirectory() as d:
                out.writelines(execute(P(d)/'out.db',pct,t))
        print(pct,'done',flush=True)

