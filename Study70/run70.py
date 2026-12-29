from spec70 import *
import sqlite3,asyncio,shutil
def resolve(d):
    sys.path.insert(0,str(d.parent/'Run68/rf3'))
    import rapidfuzz as rf
    assert rf.__version__=='3.0.0'
    checks=[]
    for i in idx:
        for s in cases:
            t=inputs(i,s)
            hits=rf.process.extract(t['name'],t['labels'],scorer=rf.fuzz.ratio,score_cutoff=100,limit=None)
            plan=hits[0][2] if len(hits)==1 else None
            assert plan==choose(t,'name',None,None)
            checks.append([i,s,plan])
    save(d/'matches.json',checks)
async def run(d):
    sys.path.insert(0,str(root.parent/'Study67'))
    import store67 as app
    replies={(r['i'],r['case'],r['model']):parse(r['i'],r['answer']) for m in models70 for r in map(json.loads,(d/(m+'.jsonl')).read_bytes().splitlines())}
    matches={(i,s):x for i,s,x in read(d/'matches.json')}
    rows=[]
    for s in cases:
        for arm in policies:
            for rev in (False,True):
                path=d/(s+'_'+arm+str(int(rev))+'.db')
                assert not path.exists()
                shutil.copyfile(d.parent/'Run69B/old.db',path)
                plans={}
                with sqlite3.connect(path) as db:
                    for i in idx:
                        t=inputs(i,s)
                        assert db.execute('select original,stable,rule from memory where i=?',(i,)).fetchone()==(t['name'],t['saved'],'latest')
                        u=app.uid(i)
                        for p,label in enumerate(t['labels']):
                            db.execute('update literature_collections set name=? where id=(select folder from dest where u=? and p=?)',(label,u,p))
                        assert [r[0] for r in db.execute('select c.name from literature_collections c join dest d on d.folder=c.id where d.u=? order by d.p',(u,))]==t['labels']
                        a=primary(i)
                        plans[i]=matches[i,s] if arm=='name' else choose(t,arm,replies[i,s,models70[a]],replies[i,s,models70[1-a]])
                engine=app.engine(path)
                async with app.async_sessionmaker(engine,expire_on_commit=False)() as session:
                    for i,p in plans.items():
                        if p is not None:
                            assert await app.store(session,i,p,dict(phase=s),contents(i,False),rev)==(not rev)
                await engine.dispose()
                with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as db:
                    assert db.execute('pragma integrity_check').fetchone()==('ok',)
                    for i,p in plans.items():
                        u=app.uid(i)
                        rec=db.execute('select p,g,rev from reports where u=?',(u,)).fetchall()
                        grant=db.execute('select g from grants where u=?',(u,)).fetchone()[0]
                        docs=db.execute('select x.title,d.p from literature_items x join literature_collection_items l on l.item_id=x.id join dest d on d.u=x.user_id and d.folder=l.collection_id where x.user_id=? and x.id not in (select id from previous_items) order by x.title',(u,)).fetchall()
                        rows.append(dict(i=i,scenario=s,policy=arm,revoked=rev,plan=p,grant=grant,receipt=rec,items=docs))
        print('Checked',s,len(rows),flush=True)
    assert lock()==read(d/'lock.json')
    save(d/'outcomes.json',rows)
if __name__=='__main__':
    d=Path(sys.argv[1])
    assert lock()==read(d/'lock.json')
    if len(sys.argv)>2:resolve(d)
    else:asyncio.run(run(d))
