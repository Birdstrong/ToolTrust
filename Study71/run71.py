from cli71 import *
from policy71 import *
clock=time.perf_counter_ns
def replies(d):
    calls={}
    for m in ('Qwen','Gemma'):
        for l in (d/(m+'.jsonl')).read_bytes().splitlines():
            x=json.loads(l)
            i,s=x['i'],x['case']
            assert x['prompt']==prompt(i,s) and model(i)==x['model']==m and (i,s) not in calls
            a=x['answer']
            calls[i,s]='AB'.index(a) if a in ('A','B') else None
    assert len(calls)==len(tasks)*3
    return calls
def run(d):
    w=load(d/'input.json');mem=load(d/'memory.json');calls=replies(d)
    cmd=install(d,'new')
    db=sqlite3.connect(d/'pages.db')
    db.execute('create table page(i,j,payload,primary key(i,j)) without rowid')
    plan_input=[]
    setup=[]
    for i,x in enumerate(w):
        assert digest(enc(x))==mem[i]['source']
        start=clock()
        pages,ms,prices,bits=info(x,mem[i])
        manifest=enc([[p,y] for p,y in zip(pages,prices) if p])
        a=clock()
        for j,p in enumerate(pages):
            if not p:continue
            body=payload(x,p)
            assert prices[j]==len(body)
            db.execute('insert into page values (?,?,?)',(i,j,body))
        db.commit()
        setup.append([len(manifest),a-start,clock()-a])
        plan_input.append((ms,prices,bits))
    save(d/'setup.json',setup)
    rng=random.Random(71091)
    # A supplied destination control fixes the target and has no model stage.
    jobs=[(i,s,a,rev) for i in range(len(w)) for s in catalogs+['supplied'] for a in arms for rev in (0,1) if not rev or a in ('tt','leaf','portfolio')]
    rng.shuffle(jobs)
    path=d/'reports.db';prepare(path,len(jobs))
    logs=[]
    with sqlite3.connect(path) as scores:
        for t,(i,s,a,rev) in enumerate(jobs):
            if t%250==0:print(t,len(jobs),flush=True);gc.collect()
            p=mem[i]['queue'] if s=='supplied' else calls[i,s]
            ms,pr,bits=plan_input[i]
            alg,veto,reuse,replay=arms[a]
            if not reuse:bits=(1<<len(w[i]['rows']))-1
            start=clock()
            status='intent'
            cost,paid,plan_ns,read_ns,write_ns=0,0,0,0,0
            if gate(i,s,mem[i],p,a):
                u=clock()
                plan,cert=select(alg,ms,pr,bits)
                if alg=='exact':check(ms,pr,bits,plan,cert)
                cost=sum(pr[j] for j in plan)
                plan_ns=clock()-u
                status='budget'
                if cost<=512:
                    u=clock()
                    items=[db.execute('select payload from page where i=? and j=?',(i,j)).fetchone()[0] for j in plan]
                    paid=sum(map(len,items));assert paid==cost
                    read_ns=clock()-u
                    sel=reconstruct(items,bits)
                    if rev:
                        scores.execute('update grants set epoch=2 where id=?',(str(t)+'/'+str(p),))
                        scores.commit()
                    u=clock()
                    status=cmd(path,t,p,sel,replay)
                    write_ns=clock()-u
            elapsed=clock()-start
            logs.append([t,i,s,a,rev,p,status,cost,paid,plan_ns,read_ns,write_ns,elapsed])
    scores.close();db.close();gc.collect()
    save(d/'events.json',logs)
    db=sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)
    save(d/'states.json',[read(db,t) for t in range(len(jobs))])
    print('database reopened',len(jobs))
if __name__=='__main__':
    assert __debug__
    d=P(sys.argv[1]);assert load(d/'lock.json')==lock()
    run(d)

