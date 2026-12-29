from common64 import *
import history63
from history63 import engine,asyncio,async_sessionmaker,lib,LiteratureItemCreate,text
from adapter import list_rules
import shutil,subprocess,os
def prepare(d,items):
    assert (d/'history.db').exists()
    with sqlite3.connect(d/'dictionary.db') as c:
        c.execute('create table catalog(b int,j int,doi text,lo int,year int,primary key(b,j))')
        c.executemany('insert into catalog values(?,?,?,?,?)',[(r['batch'],j,k,y//2*2,y) for r in items for j,(k,y) in enumerate(zip(r['doi'],r['year']))])
def readonly(path):return sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True)
def getrows(con,b,js):
    assert len(js)==4
    subj=dict(con.execute('select j,year from catalog where b=? and j in (?,?,?,?)',(b,*js)))
    return [subj[j] for j in js]
async def run(d,arm,event,fresh):
    items,jobs,_=setup(fresh)
    stem=arm+'_'+event
    target=d/(stem+'.db')
    assert not target.exists()
    shutil.copyfile(d/'history.db',target)
    proposals=input_calls(jobs,event,json.loads((d.parent/'swap/proposals.json').read_bytes()) if event=='swap' else None)
    with sqlite3.connect(target) as c:
        c.execute("update current63 set bv=2,inc='B'")
    restore=readonly(target)
    cat=readonly(d/'dictionary.db')
    db=engine(target)
    rows=[];order=jobs.copy();random.Random(seed).shuffle(order)
    async with async_sessionmaker(db,expire_on_commit=False)() as s:
        for t in order:
            u=uid(t);b=t['batch'];i=t['id'];a=proposals[i]
            assert i==a['id']
            start=clock()
            rules,n=await list_rules(s,user_id=u,status='ACTIVE')
            assert n==2
            cached={r.rule_json['project']:r.rule_json for r in rules}
            rv,bv,gr,tv,dv=restore.execute('select rv,bv,gr,tv,dv from current63 where u=?',(u,)).fetchone()
            restore_us=us(start)
            confirm=None if event in ('known','revoked') else lambda p:(p==t['goal'])^(event=='noisy' and flip(i))
            row=policy(arm,a['proposal'],cached,(rv,bv),
             lambda:restore.execute('select inc from current63 where u=?',(u,)).fetchone()[0],
             lambda:list(cat.execute('select doi,lo from catalog where b=? order by j',(b,))),
             lambda js:getrows(cat,b,js),confirm)
            await s.rollback()
            host=us(start)
            if event=='revoked':
                await s.execute(text('update current63 set gr=gr+1 where u=:u'),dict(u=u))
                await s.commit()
            mark=clock()
            if row['reason']=='ready':
                sql='insert into receipt63 select u,:p,:f,rv,bv,gr,tv,dv from current63 where u=:u'
                opts=dict(p=row['p'],f=row['flags'],u=u)
                if arm in arms:
                    sql+=' and rv=:r and bv=:b and gr=:g and tv=:t and dv=:d'
                    opts.update(r=rv,b=bv,g=gr,t=tv,d=dv)
                ok=(await s.execute(text(sql),opts)).rowcount
                if ok:
                    folder=restore.execute('select folder from registry63 where u=? and p=?',(u,row['p'])).fetchone()[0]
                    for j,f in enumerate(row['flags']):
                        if f=='B':
                            doi,year=cat.execute('select doi,year from catalog where b=? and j=?',(b,j)).fetchone()
                            await lib.create_item(s,u,LiteratureItemCreate(title='Record '+doi,publication_year=year,collection_ids=[folder]))
                await s.commit()
                row['reason']='written' if ok else 'gate'
            commit_us=us(mark)
            rows.append(dict(row,id=i,arm=arm,event=event,restore_us=restore_us,host_us=host,commit_us=commit_us,total_us=round(host+commit_us+a['us'],2)))
    restore.close();cat.close();await db.dispose()
    write(d/(stem+'.json'),sorted(rows,key=lambda x:x['id']))
    print('done',stem,flush=True)
def worker(d,pairs,fresh):
    for a,e in pairs:asyncio.run(run(d,a,e,fresh))
if __name__=='__main__':
 from concurrent.futures import ProcessPoolExecutor
 d=P(sys.argv[1]).resolve()
 fresh=sys.argv[2]=='fresh'
 items,jobs,topics=setup(fresh)
 events=['known'] if fresh else ['known','early','noisy','revoked','swap']
 if not d.exists():
    history63.jobs=jobs;history63.topics=topics
    asyncio.run(history63.main(d))
 if not (d/'dictionary.db').exists():prepare(d,items)
 pairs=[(a,e) for a in arms for e in events if not (d/(a+'_'+e+'.json')).exists()]
 random.Random(64019).shuffle(pairs)
 with ProcessPoolExecutor(max_workers=4) as pool:
    fs=[pool.submit(worker,d,[x],fresh) for x in pairs]
    for f in fs:f.result()
