from engine import *
import csv,gc
from time import perf_counter_ns as tick
arms=['fixed','full','no_history','no_cache','serial4','serial','leaf','portfolio','general','tt','id','open']
lit=['fixed','serial4','serial','leaf','portfolio','general','tt']
def inputs():
    records=load(P('git.json'));mem=load(P('mem.json'));calls={}
    for name in ['Qwen','Gemma']:
        for line in P(name+'.jsonl').read_text().splitlines():
            x=json.loads(line)
            key=i,t,j=x['i'],x['t'],x['j']
            assert key not in calls and x['prompt']==ask(i,t,j,records[i])
            assert x['model']==name==('Gemma' if i%2 else 'Qwen')
            calls[key]=x['answer']
    assert len(calls)==936
    return records,mem,calls
def fingerprint():
    src=[here/a for a in ['collect74.py','protocol.md','engine.py','score.py','analysis74.py','faults.py']]
    src+=[root/p for p in ('Study65/solve65.py','Study69/weighted.py','Study61/variable.py','Study71/cli71.py','Study71/policy71.py','Study69/cohort.json','Study71/common71.py')]
    return {**{p.relative_to(root).as_posix():digest(p.read_bytes()) for p in src},**{n:digest(P(n).read_bytes()) for n in ('git.json','mem.json','Qwen.jsonl','Gemma.jsonl','design.json')}}
def run(env):
    assert __debug__
    for n,h in load(P('design.json')).items():assert digest((here/n if (here/n).exists() else root/('Study71' if n=='refs.json' else 'Study56')/n).read_bytes())==h
    save(P('scorelock.json'),fingerprint())
    records,mem,calls=inputs()
    cmd=install(env,'new')
    page=sqlite3.connect('pages.db')
    page.execute('create table payload (kind,i,t,h,body blob,primary key(kind,i,t,h)) without rowid')
    aux=['rev_tt','rev_portfolio','stale']
    path=P('writes.db')
    prepare(path,(len(arms)+len(aux))*936)
    with sqlite3.connect(path) as c:c.execute("update grants set epoch=2 where cast(substr(id,1,instr(id,'/')-1) as integer) between ? and ?",(len(arms)*936,(len(arms)+2)*936-1))
    rnd=random.Random(74019)
    with open('trial.jsonl','x') as file:
        for kind,cohort,policies in [('git',records,arms),('lit',load(root/'Study69/cohort.json'),lit)]:
            for i,r in enumerate(cohort):
                caches={a:{} for a in policies}
                for t in range(3):
                    start=tick()
                    pg,bodies,meta=pack(kind,r,t);w=list(map(len,bodies))
                    with page:page.executemany('insert into payload values(?,?,?,?,?)',[(kind,i,t,h,b) for h,b in enumerate(bodies)])
                    build=tick()-start
                    def fetch(h):return page.execute('select body from payload where kind=? and i=? and t=? and h=?',(kind,i,t,h)).fetchone()[0]
                    for arm in rnd.sample(policies,len(policies)):
                        start=tick()
                        out,stats=decision(arm,kind,i,r,t,mem[i] if kind=='git' else {},[calls[i,t,j] for j in range(3)] if kind=='git' else [],caches[arm],pg,w,fetch)
                        key=arms.index(arm)*936+i*9+t*3
                        if kind=='git':
                            for j,(q,sel) in out.items():assert cmd(path,key+j,q,sel,False)=='ok'
                        total=tick()-start
                        if kind=='git' and arm in ('tt','portfolio'):
                            for j,(q,sel) in out.items():
                                assert cmd(path,(arms+aux).index('rev_'+arm)*936+i*9+t*3+j,q,sel,False)=='blocked'
                                if arm=='tt':assert cmd(path,(len(arms)+2)*936+i*9+t*3+j,q,sel,True)=='ok'
                        print(json.dumps(dict(kind=kind,i=i,t=t,arm=arm,out=out,build_ns=build,meta=len(meta),total_ns=total,**stats)),file=file)
                if i%20==0:print(kind,i,flush=True);file.flush();gc.collect()
    page.close()
    with sqlite3.connect(path) as c:
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        save(P('readback.json'),[read(c,k) for k in range((len(arms)+len(aux))*936)])
if __name__=='__main__':run(P(sys.argv[1]))

