from policies import *
import asyncio,sqlite3,shutil
sys.path.insert(0,str(here.parent/'Study67'))
import store67 as app
def verify(path,old):
    with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as db:
        rows={}
        sql='select t.user_id,t.title,d.p from literature_items t join literature_collection_items l on t.id=l.item_id join dest d on t.user_id=d.u and l.collection_id=d.folder'
        if not old:sql+=' where t.id not in (select id from previous_items)'
        for u,title,project in db.execute(sql):
            rows.setdefault(u,[]).append((project,title[7:]))
        rev=dict(db.execute('select u,g from grants'))
        receipts=dict((u,(p,g)) for u,p,g in db.execute('select u,p,g from reports'))
        assert set(rows)==set(receipts)
        assert sum(len(v) for v in rows.values())==db.execute('select count(*) from literature_items'+('' if old else ' where id not in (select id from previous_items)')).fetchone()[0]
        result=[]
        for i in range(N):
            u=app.uid(i)
            p,g=receipts.get(u,(None,None))
            assert g is None or rev[u]==g
            entries=rows.get(u,[])
            if p is not None:
                pair=records(i,old)
                assert sorted(entries)==sorted((p,d) for d,y in pair if y==max(a[1] for a in pair))
            result.append(dict(p=p,valid=p==0,items=sorted(d for _,d in entries),grant=rev[u]))
        return result
async def historical(d):
    path=d/'old.db'
    assert not path.exists()
    model=replies(d,'old')
    old=read(d/'resolver.json')['2.13.7']
    db=app.engine(path)
    await app.setup(db)
    async with app.async_sessionmaker(db,expire_on_commit=False)() as session:
        for i in range(N):
            u=app.uid(i)
            for p,label in enumerate(names(i,'old')):
                folder=await app.lib.create_collection(session,u,label,None,None,None)
                await session.execute(app.text('insert into dest values(:u,:p,:f)'),dict(u=u,p=p,f=folder.id))
            await session.execute(app.text('insert into grants values(:u,1,1)'),dict(u=u))
            await session.commit()
            p=parse(i,'old',model.get((i,'old',providers[i%2]),'-'))
            if p is not None and old[i]['old']==[p]:
                await app.store(session,i,p,dict(version='2.13.7'),contents(i,True))
    await db.dispose()
    data=verify(path,True)
    with sqlite3.connect(path) as db:
        db.execute('create table memory(i primary key, original, stable, rule)')
        for i,r in enumerate(data):
            if r['valid']:
                db.execute('insert into memory values(?,?,?,?)',(i,names(i,'old')[r['p']],key(i,r['p']) if linked(i) else None,'latest'))
        db.execute('create table previous_items as select id from literature_items')
        db.execute('delete from reports')
    save(d/'history.json',data)
    print('verified historical imports',sum(r['valid'] for r in data),flush=True)
async def current(d):
    replies_now=replies(d,'current')
    out=[]
    for s in states:
        for ver,hits in read(d/'resolver.json').items():
            for arm in arms:
                for revoked in [False,True]:
                    path=d/(s+'_'+ver+'_'+arm+'_'+str(int(revoked))+'.db')
                    assert not path.exists()
                    shutil.copyfile(d/'old.db',path)
                    with sqlite3.connect(path) as conn:
                        for i in range(N):
                            for p,label in enumerate(names(i,s)):
                                conn.execute('update literature_collections set name=? where id=(select folder from dest where u=? and p=?)',(label,app.uid(i),p))
                        mem={i:(name,stable,rule) for i,name,stable,rule in conn.execute('select * from memory')}
                        active={i:[x[0] for x in conn.execute('select c.name from literature_collections c join dest d on c.id=d.folder where d.u=? order by d.p',(app.uid(i),))] for i in range(N)}
                    db=app.engine(path)
                    plans=[None]*N
                    async with app.async_sessionmaker(db,expire_on_commit=False)() as session:
                        for i,(original,stable,rule) in mem.items():
                            assert active[i]==names(i,s) and rule=='latest' and original==names(i,'old')[0]
                            p=decision(i,s,arm,original,active[i],hits[i][s],replies_now.get((i,s,providers[i%2]),'-'),replies_now.get((i,s,providers[1-i%2]),'-'),stable)
                            plans[i]=p
                            if p is not None:
                                assert (await app.store(session,i,p,dict(version=ver),contents(i,False),revoked))== (not revoked)
                    await db.dispose()
                    for i,r in enumerate(verify(path,False)):
                        assert r['p']==(None if revoked else plans[i])
                        out.append(dict(i=i,stage=s,version=ver,arm=arm,revoked=revoked,plan=plans[i],**r))
        print('read back',s,len(out),flush=True)
    save(d/'effects.json',out)
if __name__=='__main__':
    d=Path(sys.argv[1])
    assert freeze()==read(d/'fixed.json')
    asyncio.run((historical if sys.argv[2]=='old' else current)(d))
