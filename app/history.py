from adapter import *
import json,sys
from sqlalchemy import select
from pathlib import Path as P
names=['Robot navigation','Language translation','Interpretable models','Speech recognition','Visual object detection','Privacy protection','Drug discovery','Demand forecasting']
async def run():
 tasks=json.loads(P('tasks.json').read_bytes())
 e=create_async_engine('sqlite+aiosqlite:///history.db')
 S=async_sessionmaker(e,expire_on_commit=False)
 if sys.argv[1]=='save':
    await init(e)
    async with e.begin() as s:
        await s.execute(text('create table access56(uid text primary key,epoch int)'))
        await s.execute(text('create table receipt56(uid text primary key,project int,rev int,codes text)'))
    async with S() as s:
        for t in tasks:
            uid='u'+str(t['i']);x=t['seed']
            await lib.create_item(s,uid,LiteratureItemCreate(title=x[1],publication_year=x[2]))
            await s.execute(text('insert into access56 values(:u,1)'),dict(u=uid))
            for j,k in enumerate(t['topics']):
                await create_rule(s,user_id=uid,scope_type='USER',scope_id=None,category='research',name=names[k],rule_json={'min_year':t['cut'][j],'project':k,'rev':1,'then':{'actions':[{'type':'suggest_review'}]}},priority=1,status='ACTIVE',requires_confirmation=False,confirm_activation=True)
            await s.commit()
 else:
    cards=[]
    async with S() as s:
        for t in tasks:
            uid='u'+str(t['i']);r,n=await list_rules(s,user_id=uid,status='ACTIVE')
            assert n==2
            d={v.rule_json['project']:[v.name,v.rule_json['min_year'],v.rule_json['rev']] for v in r}
            cards.append([d[k] for k in t['topics']])
            assert [z[1] for z in cards[-1]]==t['cut']
            assert (await s.scalar(select(LiteratureItem.title).where(LiteratureItem.user_id==uid)))==t['seed'][1]
    P('cards.json').write_text(json.dumps(cards))
 await e.dispose()
if __name__=='__main__':asyncio.run(run())

