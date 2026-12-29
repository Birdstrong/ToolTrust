"""Private service runner. Lab-only SQLite, actual PaperMind rule and item services."""
from memory import *
import pages,asyncio,time,json,sqlite3
from service59 import PM,init,save,restore,create_async_engine,async_sessionmaker,lib,LiteratureItemCreate,text
async def execute(dest,mode):
    db=dest/(mode+'.db')
    assert not db.exists()
    cases=load('cases.json')
    if mode=='reuse':
        cache=await restore(dest,cases);tasks=jobs()
    elif mode=='page':
        batch=pages.read()
        tasks=list(itertools.product(range(len(batch)),[2021,2023,2025],pages.ARMS))
        random.Random(61041).shuffle(tasks)
    else:raise ValueError(mode)
    engine=create_async_engine(PM+db.as_posix())
    await init(engine)
    async with engine.begin() as c:
        await c.execute(text('create table deps(u text primary key,rv,bv,gr,tv,dv)'))
        await c.execute(text('create table receipts(u text primary key,project,flags,r,b,g,t,d)'))
        await c.execute(text('insert into deps values(:u,:r,:b,1,1,1)'),
            [dict(u=str(k),r=1+int(mode=='reuse' and 'rule' in j[2]),
                  b=2 if mode=='page' else 1+int('binding' in j[2])) for k,j in enumerate(tasks)])
    insert=text('insert into receipts select u,:p,:code,rv,bv,gr,tv,dv from deps where u=:u and rv=:rule and bv=:binding and gr=:grant and tv=:target and dv=:docs')
    rows=[]
    async with async_sessionmaker(engine,expire_on_commit=False)() as session:
        for k,task in enumerate(tasks):
            u=str(k);start=time.perf_counter_ns()
            if mode=='reuse':
                row,call,years,enc=attempt(cases[task[0]],task,cache[task[0]])
                if 'revoked' in task[2]:
                    await session.execute(text('update deps set gr=2 where u=:u'),dict(u=u))
                    await session.commit()
            else:
                i,c,arm=task
                row=pages.propose(batch[i],c,arm)
                row['receipt']=None
                years=batch[i]['year'];enc=1
                call=(i,row['flags'],dict(rule=1,binding=2,grant=1,target=1,docs=1)) if row['flags'] else None
            if call:
                p,flags,deps=call
                cur=await session.execute(insert,dict(u=u,p=p,code=flags,**deps))
                if cur.rowcount:
                    for j,x in enumerate(flags):
                        if x=='AB'[enc]:
                            await lib.create_item(session,u,LiteratureItemCreate(title='Article '+str(j),publication_year=years[j]))
                await session.commit()
            row['us']=round((time.perf_counter_ns()-start)/1000,2);rows.append(row)
            if k%500==0:print(mode,k,len(tasks),flush=True)
    await engine.dispose()
    with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as c:
        for u,p,flags,r,b,g,t,d in c.execute('select * from receipts'):
            row=rows[int(u)];e=row.get('event','binding')
            assert [r,b,g,t,d]==[1+int('rule' in e),1+int('binding' in e),1,1,1]
            row['receipt']=[p,flags,[]]
        for u,title,y in c.execute('select user_id,title,publication_year from literature_items'):
            row=rows[int(u)];j=int(title.split()[-1])
            assert y==(batch[row['batch']]['year'][j] if mode=='page' else cases[row['i']]['source'][(j^row['swap'])+1][1])
            row['receipt'][2].append(j)
    for task,row in zip(tasks,rows):
        if row['receipt']:row['receipt'][2].sort()
        if mode=='page':
            gold=[j for j,y in enumerate(batch[row['batch']]['year']) if y>=row['cut']]
            assert (not row['receipt'] and row['price']>4) or row['receipt']==[row['batch'],row['flags'],gold]
        else:assert dict(preview(cases[task[0]],task),us=row['us'])==row
    (dest/(mode+'.json')).write_text(json.dumps(rows,separators=(',',':')),encoding='utf8')
    print('Verified',mode,len(rows),flush=True)
if __name__=='__main__':
    mode=sys.argv[1];dest=Path(sys.argv[2]).resolve()
    if mode=='history':
        dest.mkdir(exist_ok=False)
        asyncio.run(save(dest,load('cases.json')))
    else:asyncio.run(execute(dest,mode))

