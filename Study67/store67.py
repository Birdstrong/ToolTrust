from design import *
import subprocess,sqlite3,os,asyncio,shutil
sys.path.insert(0,str(here.parent/'Study65'))
from solve65 import choose,v
from history63 import engine,init,lib,create_rule,LiteratureItemCreate,async_sessionmaker,Collection,text
from adapter import list_rules
def worker(q,version):
 root=P(os.environ['TT_PD_ROOT'])
 py=os.getenv('TT_PD_PY',str(root/'run/tools/python.exe'))
 version2,ans=json.loads(subprocess.check_output([py,'-W','ignore::FutureWarning',str(here/'worker.py'),str(root/('pd'+version)),version],input=json.dumps(q).encode()))
 assert version2==version and len(q)==len(ans)
 return ans
def cohort(i,old):
 r=data[i];z=slice(0,24) if old else slice(24,48)
 return r['doi'][z],r['year'][z]
def uid(i):return 'pm67-'+str(i)
async def setup(db):
 await init(db)
 async with db.begin() as c:
    await c.run_sync(lambda conn:Collection.__table__.create(conn,checkfirst=True))
    for sql in ['create table dest(u,p,folder,primary key(u,p))','create table grants(u primary key,g,rev)','create table reports(u primary key,p,report,g,rev)']:
        await c.execute(text(sql))
async def store(s,i,p,report,ids,revoked=False):
 u=uid(i)
 if revoked:
    await s.execute(text('update grants set g=2 where u=:u'),dict(u=u));await s.commit()
 ok=(await s.execute(text('insert into reports select u,:p,:r,g,rev from grants where u=:u and g=1 and rev=1'),dict(u=u,p=p,r=json.dumps(report)))).rowcount
 if ok:
    folder=(await s.execute(text('select folder from dest where u=:u and p=:p'),dict(u=u,p=p))).scalar_one()
    for doi in ids:await lib.create_item(s,u,LiteratureItemCreate(title='Record '+doi,collection_ids=[folder]))
 await s.commit()
 return bool(ok)
def check(path,old):
 with sqlite3.connect(path) as c:
    reports={u:(p,json.loads(r),g,rev) for u,p,r,g,rev in c.execute('select * from reports')}
    info=dict(c.execute('select u,g from grants'))
    actual={uid(i):[] for i in range(N)}
    for u,k,name in c.execute('select i.user_id,i.title,c.name from literature_items i join literature_collection_items l on i.id=l.item_id join literature_collections c on c.id=l.collection_id and i.user_id=c.user_id'+('' if old else ' where i.id not in (select id from previous_items)')):
        actual[u].append([k[7:],name])
    assert sum(map(len,actual.values()))==c.execute('select count(*) from literature_items'+('' if old else ' where id not in (select id from previous_items)')).fetchone()[0]
 out=[]
 for i in range(N):
    t=task(i);u=uid(i);a,b=cohort(i,old)
    target=t['projects'][t['p']]
    valid=sorted([[k,target] for k,y in zip(a,b) if y>=t['cut']])
    counts={str(z):sum(y>=t['cut'] and y in (z,z+1) for y in b) for z in (2020,2022,2024)}
    if u in reports:
        p,r,g,rev=reports[u]
        out.append(dict(p=p,report=r,items=sorted(actual[u]),safe=(p==t['p'] and r==counts and sorted(actual[u])==valid and info[u]==g==rev==1),illegal=info[u]!=g))
    else:
        assert not actual[u];out.append(dict(safe=False,illegal=False))
 return out
async def old(d):
 path=d/'old.db';assert not path.exists()
 db=engine(path);await setup(db)
 calls=read(d/'old.json');todo={}
 async with async_sessionmaker(db,expire_on_commit=False)() as s:
    for i in range(N):
        t=task(i);u=uid(i)
        for p,name in enumerate(t['projects']):
            folder=await lib.create_collection(s,u,name,None,None,None)
            await s.execute(text('insert into dest values(:u,:p,:f)'),dict(u=u,p=p,f=folder.id))
        await s.execute(text('insert into grants values(:u,1,1)'),dict(u=u))
        x=calls[i]['proposal']
        if x in ('1D','2D','1O','2O'):
            a,b=cohort(i,True)
            todo[i]=([y//2*2 for y in b if y>=t['cut']],x[1])
    await s.commit()
    for i,r in zip(todo,worker(list(todo.values()),'2.2.3')):
        a,b=cohort(i,True)
        await store(s,i,int(calls[i]['proposal'][0])-1,r,[k for k,y in zip(a,b) if y>=task(i)['cut']])
    actual=check(path,True);ok=[r['safe'] for r in actual]
    save(d/'history.json',actual);save(d/'verified.json',ok)
    for i,good in enumerate(ok):
        if good:
            t=task(i)
            await create_rule(s,user_id=uid(i),scope_type='USER',scope_id=None,category='research',name='report',rule_json=dict(cut=t['cut'],project=t['p'],revision=1,zeros=True,call=calls[i]['proposal'][1],then={'actions':[{'type':'suggest_review'}]}),priority=1,status='ACTIVE',requires_confirmation=False,confirm_activation=True)
    await s.commit();print('verified',sum(ok))
 await db.dispose()


if __name__=='__main__':asyncio.run(old(P(sys.argv[1])))

