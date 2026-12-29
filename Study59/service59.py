"""PaperMind rule and item services with per-attempt isolated SQLite fixture accounts."""
from experiment import *
import os,asyncio
sys.path.insert(0,str(ROOT.parent/'app'))
from adapter import init,lib,create_rule,list_rules,create_async_engine,async_sessionmaker,LiteratureItemCreate,text
from models59 import prompt,normalize
PM='sqlite+aiosqlite:///'
async def save(dest,cases):
    engine=create_async_engine(PM+(dest/'history.db').as_posix())
    await init(engine)
    S=async_sessionmaker(engine,expire_on_commit=False)
    async with S() as session:
        for t in cases:
            uid='p'+str(t['i'])
            await lib.create_item(session,uid,LiteratureItemCreate(title='Seed '+uid,publication_year=t['source'][0][1]))
            for j,k in enumerate(t['topics']):
                await create_rule(session,user_id=uid,scope_type='USER',scope_id=None,category='research',name=labels[k],
                   rule_json={'min_year':t['cuts'][j],'project':k,'rev':1,'code':t['code'],'then':{'actions':[{'type':'suggest_review'}]}},
                   priority=1,status='ACTIVE',requires_confirmation=False,confirm_activation=True)
            await session.commit()
    await engine.dispose()
async def restore(dest,cases):
    engine=create_async_engine(PM+(dest/'history.db').as_posix())
    S=async_sessionmaker(engine,expire_on_commit=False)
    cache=[]
    async with S() as session:
        for t in cases:
            r,n=await list_rules(session,user_id='p'+str(t['i']),status='ACTIVE')
            assert n==2
            d={x.rule_json['project']:x.rule_json for x in r}
            cache.append([(d[k]['min_year'],d[k]['rev'],d[k]['code'],1) for k in t['topics']])
            assert cache[-1]==cache_for(t)
    await engine.dispose()
    return cache
def answers(src,dest,cases):
    classes={};timing=[]
    for m in ('Qwen','Gemma','Llama'):
        records=[json.loads(x) for x in (src/(m+'.jsonl')).read_text().splitlines()]
        assert len(records)==len(cases)*5
        slots={}
        for r in records:
            i,fmt,s,f=r['job']
            msg=prompt(cases[i],fmt,s,f)+(' /no_think' if m=='Qwen' else '')
            assert hashlib.sha256(msg.encode()).hexdigest()==r['prompt']
            code=normalize(fmt,r['raw']);assert code==r['code']
            name=fmt if not (s or f) else fmt+str(s)+str(f)
            slots.setdefault(name,['']*len(cases))[i]=code
            timing.append([m,i,name,r['ms'],r['tokens']])
        assert len(slots)==5 and all(all(row) for row in slots.values())
        classes[m]=slots
    (dest/'classes.json').write_text(json.dumps(classes))
    (dest/'usage.json').write_text(json.dumps(timing))
    return classes
async def run(dest,stage,src):
    cases=load('cases.json')
    if stage=='history':
        dest.mkdir(exist_ok=False)
        return await save(dest,cases)
    cache=await restore(dest,cases)
    classes={} if stage=='fixed' else answers(src,dest,cases)
    todo=jobs(cases,classes,stage)
    path=dest/(stage+'.db');assert not path.exists()
    engine=create_async_engine(PM+path.as_posix())
    await init(engine)
    S=async_sessionmaker(engine,expire_on_commit=False)
    async with engine.begin() as con:
        for sql in ['create table dep(uid text primary key,r int,b int,g int,t int,d int)',
                    'create table receipt(uid text primary key,project int,codes text,rv int,bv int,gv int,tv int,dv int)']:
            await con.execute(text(sql))
        await con.execute(text('insert into dep values(:u,:r,:b,1,1,1)'),
                          [dict(u=str(k),r=1+int('rule' in ev),b=1+int('binding' in ev)) for k,(_,_,_,_,ev,_,_) in enumerate(todo)])
    base='insert into receipt select uid,:p,:c,r,b,g,t,d from dep where uid=:u'
    guarded=text(base+' and r=:rule and b=:binding and g=:grant and t=:target and d=:docs')
    rows=[]
    async with S() as session:
        for k,(i,m,fmt,swap,ev,arm,a) in enumerate(todo):
            uid=str(k);t=cases[i]
            start=time.perf_counter_ns()
            result,call,ys,enc,versions=runrow(t,ev,swap,arm,a,cache[i])
            if versions[2]!=1:
                await session.execute(text('update dep set g=2 where uid=:u'),{'u':uid})
                await session.commit()
            if call:
                p,c,deps=call
                cur=await session.execute(text(base) if arm=='no_gate' else guarded,dict(u=uid,p=p,c=c,**deps))
                if cur.rowcount:
                    for pos,token in enumerate(c):
                        if token=='AB'[enc]:
                            await lib.create_item(session,uid,LiteratureItemCreate(title='Article '+str(pos),publication_year=ys[pos]))
                await session.commit()
            us=round((time.perf_counter_ns()-start)/1000,2)
            rows.append([i,m,fmt,swap,ev,arm,a,None,result['reason'],result['queries'],result['fetch'],result['ns'],us])
            if k%3000==0:print(stage,k,len(todo),flush=True)
    await engine.dispose()
    with sqlite3.connect(path.as_uri()+'?mode=ro',uri=True) as db:
        for uid,p,c,r,b,g,tv,dv in db.execute('select * from receipt'):
            k=int(uid);ev=rows[k][4]
            assert (r,b,g,tv,dv)==(1+int('rule' in ev),1+int('binding' in ev),1+int('revoked' in ev),1,1)
            rows[k][7]=[p,c,[]]
        for uid,title,y in db.execute('select user_id,title,publication_year from literature_items'):
            k=int(uid);pos=int(title.split()[-1])
            assert cases[rows[k][0]]['source'][1+(pos^rows[k][3])][1]==y
            rows[k][7][2].append(pos)
        for row in rows:
            if row[7]:row[7][-1].sort()
    (dest/(stage+'.json')).write_text(json.dumps(rows,separators=(',',':')))
    print('Readback',len(rows),flush=True)
if __name__=='__main__':
    assert sys.argv[2] in ('history','fixed','models')
    asyncio.run(run(P(sys.argv[1]).resolve(),sys.argv[2],P(sys.argv[3]) if len(sys.argv)>3 else None))
