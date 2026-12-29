from solve65 import *
import history63
from history63 import engine,asyncio,async_sessionmaker,lib,LiteratureItemCreate,text
from adapter import list_rules
import shutil,subprocess,os
def policy(arm,proposal,cached,rev,bind,manifest,read,confirm):
 d=dict(reason='invalid',pages=[],fields=0,meta=0,bind=0,ask=0,cost=None,plan_us=0,flags=None,p=None)
 if proposal in ('ASK','-'):return d
 p=int(proposal[0])-1;d['p']=p
 rule=cached[p]
 if (rule['rev'],rev[1])!=rev or rule['project']!=p:return dict(d,reason='revision')
 cut=rule['min_year']
 current=bind();d['bind']=1
 if current!='B' or rev[1]!=2:return dict(d,reason='encoding')
 rows=manifest();d['meta']=1
 ps=v.pages({'doi':[a for a,b in rows]});ms=v.masks(ps);lo=[b for a,b in rows]
 ts=clock()
 chosen=choose(arm,ms,[1]*48,v.missing(lo,cut))
 d.update(plan_us=us(ts),cost=len(chosen))
 if len(chosen)>16:return dict(d,reason='cap')
 if confirm is not None:
    d['ask']=1
    if not confirm(p):return dict(d,reason='intent')
 d.update(pages=chosen,fields=4*len(chosen))
 flags=v.reconstruct(lo,cut,chosen,ps,lambda j:read(ps[j]))
 assert flags and len(flags)==96
 return dict(d,reason='ready',flags=flags)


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
    proposals=get_calls(jobs,event)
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
            confirm=(lambda p:p==t['goal']) if event.endswith('_veto') else None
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
                if arm in ('dualorder','leaf','fast'):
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
 if not (d/'history.db').exists():raise ValueError('Supply a copy of the original history')
 if not (d/'dictionary.db').exists():prepare(d,items)
 pairs=[(a,e) for e,a in scenarios(fresh) if not (d/(a+'_'+e+'.json')).exists()]
 random.Random(65019).shuffle(pairs)
 with ProcessPoolExecutor(max_workers=4) as pool:
    fs=[pool.submit(worker,d,[x],fresh) for x in pairs]
    for f in fs:f.result()
