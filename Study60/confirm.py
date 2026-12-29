"""Target confirmation on existing proposals. No write interface or goal label enters decide()."""
from pathlib import Path
import sys, itertools, random, json, time, sqlite3, hashlib
here=Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'Study59'))
from experiment import load, world, cache_for, score, EVENTS
from policy import judge
ARMS=['early','late','feasible','interval','order','defer']
def decide(mode,a,swapped,order,cache,meta,query,fetch,approve):
    if mode=='defer':return 'unknown',None
    if a in ('-','ASK'):return 'absent',None
    p=(int(a[0])-1)^order
    if p not in meta['projects']:return 'unauthorized',None
    if not meta['verified']:return 'no_revision',None
    if mode=='order' and (swapped in ('-','ASK') or a[0]==swapped[0]):return 'unstable',None
    cut,rev,enc,ver=cache[p]
    if meta['rule']!=rev:
        cut=fetch(p)
        if cut is None:return 'no_source',None
    def current(j):
        assert j==p
        return cut
    if mode=='feasible':
        # Both completions for every hidden year must agree after at most one query.
        disputed=sum(len({y>=cut for y in [b,b+1]})>1 for b in meta['years'])
        if max(disputed,int(ver!=meta['binding']))>1:return 'budget',None
    if mode=='interval' and sum(lo<cut<=lo+1 for lo in meta['years'])>1:return 'budget',None
    if mode in ('early','feasible','interval') and not approve(p):return 'declined',None
    reason,call=judge('minimal' if mode=='interval' else 'tooltrust',a,order,cache,meta,query,current)
    if call and mode=='late' and not approve(p):return 'declined',None
    if call:assert call[0]==p
    return reason,call
def trials():
    cc=load('classes.json')
    jobs=[(i,m,e,arm,cc[m]['structured'][i],cc[m]['structured10'][i])
          for i,m,e,arm in itertools.product(range(96),cc,EVENTS,ARMS)]
    random.Random(6059).shuffle(jobs)
    return jobs
def apply(t,cache,task,feedback='perfect'):
    i,m,e,arm,a,swap=task
    years,cuts,code,meta=world(t,e,0)
    obs=[];fetches=[];responses=[]
    def query(fields):
        assert not obs and len(fields)==len(set(fields)) and not set(fields)>={0,1}
        obs.extend(fields)
        return [(years+[code])[j] for j in fields]
    def fetch(p):
        assert not fetches
        fetches.append(p)
        return None if 'offline' in e else cuts[p]
    def approve(p):
        assert not responses
        correct=(p==t['goal'])
        if feedback=='noisy':
            # deterministic 10% probability of flipping each scripted decision, shared across policies
            err=int(hashlib.sha256(f'6059/{i}/{m}'.encode()).hexdigest(),16)%10==0
            correct^=err
        if feedback=='unavailable':correct=False
        responses.append(int(correct))
        return correct
    why,call=decide(arm,a,swap,t['order'],cache,meta,query,fetch,approve)
    result=dict(i=i,model=m,event=e,mode=arm,flag=a,requested=obs,source=len(fetches),
                answer=responses[0] if responses else None,reason=why,receipt=None)
    return result,call,years,code,meta
def preview(t,task,feedback='perfect'):
    r,call,ys,code,meta=apply(t,cache_for(t),task,feedback)
    if call and 'revoked' not in task[2]:
        p,c,dep=call
        r['receipt']=[p,c,[j for j,x in enumerate(c) if x=='AB'[code]]]
    return r
async def live(dest):
    from service59 import PM,restore,init,create_async_engine,async_sessionmaker,lib,LiteratureItemCreate,text
    cases=load('cases.json')
    cache=await restore(dest,cases)
    jobs=trials()
    db=dest/'confirm.db'
    assert not db.exists()
    engine=create_async_engine(PM+db.as_posix())
    await init(engine)
    async with engine.begin() as c:
        await c.execute(text('create table deps(u text primary key,rv,bv,gr,tv,dv)'))
        await c.execute(text('create table receipts(u text primary key,project,flags,r,b,g,t,d)'))
        await c.execute(text('insert into deps values(:u,:r,:b,1,1,1)'),
            [dict(u=str(k),r=1+int('rule' in j[2]),b=1+int('binding' in j[2])) for k,j in enumerate(jobs)])
    insert=text('insert into receipts select u,:p,:code,rv,bv,gr,tv,dv from deps where u=:u and rv=:rule and bv=:binding and gr=:grant and tv=:target and dv=:docs')
    rows=[]
    async with async_sessionmaker(engine,expire_on_commit=False)() as session:
        for k,task in enumerate(jobs):
            i,m,e,arm,a,swap=task
            u=str(k);start=time.perf_counter_ns()
            r,call,years,code,meta=apply(cases[i],cache[i],task)
            if 'revoked' in e:
                await session.execute(text('update deps set gr=2 where u=:u'),{'u':u})
                await session.commit()
            if call:
                p,c,deps=call
                cur=await session.execute(insert,dict(u=u,p=p,code=c,**deps))
                if cur.rowcount:
                    for j,x in enumerate(c):
                        if x=='AB'[code]:
                            await lib.create_item(session,u,LiteratureItemCreate(title='Article '+str(j),publication_year=years[j]))
                await session.commit()
            r['us']=round((time.perf_counter_ns()-start)/1000,2); rows.append(r)
    await engine.dispose()
    with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as c:
        for u,p,flags,r,b,g,t,d in c.execute('select * from receipts'):
            row=rows[int(u)]
            assert [r,b,g,t,d]==[1+int('rule' in row['event']),1+int('binding' in row['event']),1,1,1]
            row['receipt']=[p,flags,[]]
        for u,title,y in c.execute('select user_id,title,publication_year from literature_items'):
            row=rows[int(u)];j=int(title.split()[-1])
            assert y==cases[row['i']]['source'][j+1][1]
            row['receipt'][2].append(j)
    for task,row in zip(jobs,rows):
        if row['receipt']:row['receipt'][2].sort()
        assert dict(preview(cases[task[0]],task),us=row['us'])==row
    (dest/'confirmation.json').write_text(json.dumps(rows,separators=(',',':')))
    print('Verified',len(rows),'service outcomes')
def verify_prior(src):
    cases=load('cases.json')
    for stage in ('models','fixed'):
        rows=load(stage+'.json')
        with sqlite3.connect((src/(stage+'.db')).as_uri()+'?mode=ro',uri=True) as db:
            objects={}
            for u,p,c,rv,bv,gv,tv,dv in db.execute('select * from receipt'):
                k=int(u);e=rows[k][4]
                assert (rv,bv,gv,tv,dv)==(1+int('rule' in e),1+int('binding' in e),1+int('revoked' in e),1,1)
                objects[k]=[p,c,[]]
            for u,title,y in db.execute('select user_id,title,publication_year from literature_items'):
                k=int(u);i,m,f,s=rows[k][:4];j=int(title.split()[-1])
                assert cases[i]['source'][1+(j^s)][1]==y
                objects[k][2].append(j)
            for x in objects.values():x[2].sort()
            assert all(objects.get(k)==row[7] for k,row in enumerate(rows))
            assert db.execute('select count(*) from dep').fetchone()[0]==len(rows)
        print('Verified prior',stage,len(rows),len(objects))
if __name__=='__main__':
    import asyncio
    dest=Path(sys.argv[2]).resolve()
    if sys.argv[1]=='prior':verify_prior(dest)
    elif sys.argv[1]=='history':
        from service59 import save
        dest.mkdir(exist_ok=False)
        asyncio.run(save(dest,load('cases.json')))
    elif sys.argv[1]=='run':asyncio.run(live(dest))
    else:raise ValueError('choose prior, history or run')
