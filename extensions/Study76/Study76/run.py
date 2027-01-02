from pathlib import Path
import sys,sqlite3,json,csv,hashlib,itertools,time
from planner import nested,controls,union
here=Path(__file__).resolve().parent
root=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else here.parent
out=Path(sys.argv[2]) if len(sys.argv)>2 else root/'output/76'
out.mkdir(parents=True,exist_ok=True)
sys.path[:0]=[str(root/'Study65'),str(root/'Study69')]
from solve65 import choose,v
from weighted import solve
files=['Study64/new.json','Study69/cohort.json','Study61/variable.py','Study65/solve65.py','Study69/weighted.py']
manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in [here/k for k in ['protocol.md','run.py','planner.py']]+[root/k for k in files]}
(out/'inputs.json').write_text(json.dumps(manifest,indent=2))
db=sqlite3.connect(out/'reports.sqlite')
db.execute('create table outputs(k text primary key,cut int,selection text)')
db.execute('create table grants(project int primary key, rev int, active int)')
db.execute('insert into grants values(1,1,1)')
db.commit()
log=open(out/'pairs.csv','w',newline='')
writer=csv.writer(log)
writer.writerow('source batch topic first next arm k1 k2 total pooled n_done read actual_ms first_plan next_plan fallback'.split())
def check_case(ms,a,b,f,h,k,lower):
    assert len(set(f)|set(h))==len(f)+len(h)>=lower
    assert len(f)==k and not a&~union(ms,f)
    remain=b&~union(ms,f)
    assert not remain&~union(ms,h) and len(h)==len(v.plan('cover',ms,[1]*len(ms),remain))
def screen(key,cut,pages,db,cache):
    assert len(pages)<=16
    for p in pages:
        for i in ps[p]:cache[i]=years[i]
    assert all(lo[i]!=cut-1 or i in cache for i in range(len(lo)))
    selection=[i for i,l in enumerate(lo) if cache.get(i,l)>=cut]
    db.execute('insert into outputs select ?,?,? where exists (select 1 from grants where project=1 and active=1 and rev=1)',(key,cut,json.dumps(selection)))
expected={}
counts={}
for source,path in zip([64,69],files[:2]):
    rows=json.loads((root/path).read_bytes())
    for batch,r in enumerate(rows):
        ps=v.pages({'doi':r['doi']})
        ms=v.masks(ps)
        years=r['year']
        lo=[y//2*2 for y in years]
        for c,d in itertools.permutations([2021,2023,2025],2):
            a,b=map(lambda t:v.missing(lo,t),(c,d))
            k=len(v.plan('cover',ms,[1]*48,a))
            pooled=len(v.plan('cover',ms,[1]*48,a|b))
            start=time.perf_counter_ns()
            pair=nested(ms,a,b)
            elapsed=(time.perf_counter_ns()-start)/1e6
            plans={}
            gen=controls(ms,a,b,choose,solve)
            start=time.perf_counter_ns()
            for arm,p in gen:
                plans[arm]=(p,(time.perf_counter_ns()-start)/1e6)
            plans['nested']=(pair,elapsed)
            for arm,((f,h),tm) in plans.items():
                check_case(ms,a,b,f,h,k,pooled)
                assert len(pair[1])<=len(h)
                name=arm.split('_fallback')[0]
                key=f'{source}-{batch}-{c}-{d}-{name}'
                reads=done=0
                cache={}
                for cut,pages in ((c,f),(d,h)):
                    if len(pages)>16:break
                    reads+=len(pages)
                    done+=1
                    tag=key+'-'+str(cut)
                    screen(tag,cut,pages,db,cache)
                    expected[tag]=(cut,[i for i,x in enumerate(years) if x>=cut])
                writer.writerow([source,batch,r['topic'],c,d,name,len(f),len(h),len(f)+len(h),pooled,done,reads,round(tm,6),json.dumps(f),json.dumps(h),int(name!=arm)])
        db.commit()
        if batch%30==0:print(source,batch,flush=True)
log.close()
db.close()
db=sqlite3.connect((out/'reports.sqlite').resolve().as_uri()+'?mode=ro',uri=True)
actual={k:(c,json.loads(a)) for k,c,a in db.execute('select * from outputs')}
assert expected==actual
print('Verified stored reports',len(expected))

