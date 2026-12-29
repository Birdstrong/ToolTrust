from common63 import *
import os,asyncio
from adapter import init,create_rule,lib,create_async_engine,async_sessionmaker,LiteratureItemCreate
from app.models.literature import Collection
from sqlalchemy import text
def engine(p):return create_async_engine('sqlite+aiosqlite:///'+p.resolve().as_posix())
async def main(d):
 d.mkdir(exist_ok=False)
 db=engine(d/'history.db')
 await init(db)
 async with db.begin() as con:
    await con.run_sync(lambda c:Collection.__table__.create(c,checkfirst=True))
    for sql in ['create table current63(u text primary key,rv,bv,gr,tv,dv,inc)','create table receipt63(u text primary key,p,f,rv,bv,gr,tv,dv)','create table registry63(u,p,folder,title,yr,primary key (u,p))']:
        await con.execute(text(sql))
 times=[]
 async with async_sessionmaker(db,expire_on_commit=False)() as s:
    for t in jobs:
        mark=clock();u=uid(t)
        for p,topic in enumerate(t['topics']):
            name=topics[topic];yr=t['cut'] if p==t['goal'] else {2021:2023,2023:2025,2025:2021}[t['cut']]
            folder=await lib.create_collection(s,u,name,None,None,None)
            await create_rule(s,user_id=u,scope_type='USER',scope_id=None,category='research',name=name,rule_json={'min_year':yr,'project':p,'rev':1,'code':'A','then':{'actions':[{'type':'suggest_review'}]}},priority=1,status='ACTIVE',requires_confirmation=False,confirm_activation=True)
            await lib.create_item(s,u,LiteratureItemCreate(title='Seed '+str(p),publication_year=2025,collection_ids=[folder.id]))
            await s.execute(text('insert into registry63 values(:u,:p,:c,:n,:y)'),dict(u=u,p=p,c=folder.id,n=name,y=yr))
        await s.execute(text("insert into current63 values(:u,1,1,1,1,1,'A')"),dict(u=u))
        await s.commit();times.append(us(mark))
 await db.dispose()
 write(d/'history_time.json',times)
 print('Saved histories',len(times),flush=True)
if __name__=='__main__':asyncio.run(main(P(sys.argv[1])))

