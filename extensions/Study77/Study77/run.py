"""Controlled Git metadata replay, using no repository code."""
import hashlib,json,sqlite3,sys,csv,time
from pathlib import Path as P
from online import ARMS,choose,test
enc=lambda x:json.dumps(x,separators=(',',':')).encode()
here=P(__file__).resolve().parent
src=P(sys.argv[1])
out=P(sys.argv[2])
out.mkdir(exist_ok=False,parents=True)
paths=[here/'refine-logs/EXPERIMENT_PLAN.md',here/'weighted.py',here/'online.py',here/'run.py',here/'audit.py',src]
lock={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in paths}
assert lock[src.name]=='7c02a79b224eaf5198190601c9a3319e3a3f2509c7c21bee360a83cb8147efa7'
(out/'lock.json').write_bytes(enc(lock))
test()
db=sqlite3.connect(out/'runs.sqlite')
db.executescript("""
create table queue(k integer primary key, rev int, active int, value blob);
create table guard(k integer, kind text, changed int, primary key(k,kind));
create table history(repo text,ep int,flags blob,primary key(repo,ep));
""")
def commit(k,t,val,mirror):
    db.execute('insert into queue values (?,?,1,null)',(k,t))
    def write():
        return db.execute('update queue set value=? where k=? and active=1 and rev=?',(enc(val),k,t)).rowcount
    if mirror:
        for kind,setter in [('revoked','active=0'),('revision','rev=rev+1')]:
            db.execute('update queue set '+setter+' where k=?',(k,))
            count=write()
            assert count==0
            db.execute('insert into guard values(?,?,?)',(k,kind,count))
            db.execute('update queue set rev=?, active=1 where k=?',(t,k))
    assert write()==1
def views(rev):
    path={}
    rows=[]
    for age,(h,files) in enumerate(rev):
        for name,x in files:
            rows.append((h,name,x,age,path.setdefault(name,len(path))))
    n=max(16,len(path))
    blocks=[[] for _ in range(2*n)]
    for i,(h,p,x,a,j) in enumerate(rows):
        blocks[a].append(i)
        blocks[n+j].append(i)
    ms=[sum(1<<i for i in ids) for ids in blocks]
    # Eight-digit counts allow computing prices without reading a label.
    w=[1+sum(14+len(str(i)) for i in ids) if ids else 2 for ids in blocks]
    meta=len(enc([[h,p,j] for h,p,x,a,j in rows]))+len(enc(w))
    return rows,blocks,ms,w,meta
data=json.loads(src.read_bytes())
assert len(data)==13
k=0
with (out/'trials.csv').open('w',newline='') as log:
    wr=csv.writer(log)
    wr.writerow('k repo episode step arm cap threshold rows history_hit cached pending optimum eligible spent metadata pages start_idx plan_us'.split())
    for repo,allrev in data.items():
        assert len(allrev)==384
        for ep in range(6):
            rev=allrev[64*ep:64*(ep+1)]
            flags=[[h,p,x>=10] for h,ls in rev[:16] for p,x in ls]
            db.execute('insert into history values (?,?,?)',(repo,ep,enc(flags)))
            readback=json.loads(db.execute('select flags from history where repo=? and ep=?',(repo,ep)).fetchone()[0])
            assert readback==flags
            old={(h,p) for h,p,flag in readback if not flag}
            cache={(cap,arm):{} for cap in [512,128,256,1024,2048] for arm in ARMS}
            for t in range(49):
                cut=(20,15,25,20)[t//16]
                rows,blocks,ms,w,meta=views(rev[t:t+16])
                keys=[(h,p) for h,p,*_ in rows]
                live=set(keys)
                assert len(live)==len(keys)
                for (cap,arm),past in cache.items():
                    k+=1
                    for key in past.keys()-live:del past[key]
                    pending=sum(1<<i for i,z in enumerate(keys) if z not in past and z not in old)
                    hits=len(past)
                    before=time.perf_counter_ns()
                    pages,opt,start=choose(ms,w,pending,cap,arm)
                    tm=(time.perf_counter_ns()-before)/1000
                    spent=0
                    for j in pages:
                        payload=enc([[i,f'{rows[i][2]:08d}'] for i in blocks[j]])
                        assert len(payload)==w[j]
                        spent+=len(payload)
                        for i,x in json.loads(payload):past[keys[i]]=int(x)
                    assert spent<=cap
                    complete=all(z in old or z in past for z in keys)
                    assert complete==(opt<=cap)
                    if complete:
                        selected=[i for i,z in enumerate(keys) if z not in old and past[z]>=cut]
                        commit(k,t,selected,cap==512)
                    wr.writerow([k,repo,ep,t,arm,cap,cut,len(rows),len(live&old),hits,pending.bit_count(),opt,int(complete),spent,meta,json.dumps(pages),start,round(tm,3)])
            db.commit()
        print(repo,k,flush=True)
db.close()


