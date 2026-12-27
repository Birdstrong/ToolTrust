from adapter import *
import json,itertools,time,re,shutil,random
from decision import arms,schedules,act
import decision
tasks=decision.tasks=json.loads(P('tasks.json').read_bytes())
cards=decision.cards=json.loads(P('cards.json').read_bytes())
async def apply(model,branch,arm,answers):
    p=P('runs')/f'{model}_{branch}_{arm}.db'
    assert not p.exists()
    shutil.copyfile('history.db',p)
    e=create_async_engine('sqlite+aiosqlite:///'+p.as_posix())
    S=async_sessionmaker(e,expire_on_commit=False)
    rows=[]
    # Separate account per history, isolated database per branch/arm/model.
    for t in tasks:
        i=t['i'];uid='u'+str(i)
        start=time.perf_counter()
        out=act(t,model,branch,arm,answers[4*i]);rows.append(out)
        if out['attempt']:
            if branch=='revoked':
                async with e.begin() as db:await db.execute(text('update access56 set epoch=2 where uid=:u'),dict(u=uid))
            async with S() as s:
                w=await s.execute(text('insert into receipt56 select uid,:pr,:rev,:code from access56 where uid=:u and epoch=1'),dict(pr=out['project'],rev=out['revision'],code=out['codes'],u=uid))
                if w.rowcount==1:
                    # Service interprets the submitted code using the active interface.
                    keep='B' if bool(t['bind'])!=(branch=='interface_off') else 'A'
                    for j,letter in enumerate(out['codes']):
                        if letter==keep:
                            x=t['pair'][j];await lib.create_item(s,uid,LiteratureItemCreate(title=x[1],publication_year=x[2]))
                    await s.commit();out.update(commit=1,reason='submitted')
                else:out.update(blocked=1,reason='revoked')
        out['ms']=1000*(time.perf_counter()-start)
    await e.dispose()
    return rows
async def main():
    P('runs').mkdir(exist_ok=True)

    for model,answers in json.loads(P('classes.json').read_bytes()).items():
        conditions=list(itertools.product(schedules,arms))
        random.Random(56128).shuffle(conditions)
        for b,a in conditions:
            result=await apply(model,b,a,dict(enumerate(answers)))
            P('runs',f'{model}_{b}_{a}.json').write_text(json.dumps(result))
if __name__=='__main__':asyncio.run(main())
