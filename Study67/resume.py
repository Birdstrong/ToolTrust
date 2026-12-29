from store67 import *
def decide(arm,mode,i,rule,proposal,judge):
 t=task(i)
 row=dict(id=i,arm=arm,mode=mode,choice=proposal,review=judge,reason='hold',pages=[],plan=None,requests=0)
 if proposal not in ('1','2'):return dict(row,reason='abstain')
 if mode!='primary' and proposal!=judge:return dict(row,reason='veto')
 p=(int(proposal)-1)^((i//6)%2)
 if mode=='unclear':return dict(row,reason='clarify')
 if mode=='history':
    if not rule or p!=rule['project']:return dict(row,reason='no link')
 elif p!=t['p']:return dict(row,reason='mismatch')
 if arm=='fresh':
    rule=dict(cut=t['cut'],zeros=True,revision=1)
    row['requests']=1
 if not rule or rule['revision']!=1:return dict(row,reason='no rule')
 a,b=cohort(i,False)
 lo=[y//2*2 for y in b];ps=v.pages(dict(doi=a))
 cut=rule['cut'];pend=v.missing(lo,cut)
 if arm=='full':pages=list(range(6))
 elif arm=='replay' or arm=='field':pages=[j for j in range(6) if pend&v.masks(ps)[j]]
 else:pages=choose('leaf' if arm=='leaf' else 'fast',v.masks(ps),[1]*12,pend)
 row['plan']=len(pages)
 if len(pages)>4 and arm!='full':return dict(row,reason='budget')
 f=v.reconstruct(lo,cut,pages,ps,lambda ids:[b[j] for j in ps[ids]])
 assert f
 return dict(row,reason='ready',pages=pages,p=p,ids=[k for k,x in zip(a,f) if x=='B'],bands=[l for l,x in zip(lo,f) if x=='B'],call=rule['call'] if arm=='replay' else ('F' if rule['zeros'] else 'O'))
async def main(d):
 src=d/'old.db';db=engine(src);rules=[]
 async with async_sessionmaker(db,expire_on_commit=False)() as s:
    for i in range(N):
        rr,n=await list_rules(s,user_id=uid(i),status='ACTIVE')
        rules.append(rr[0].rule_json if n else None)
 await db.dispose()
 assert list(map(bool,rules))==read(d/'verified.json')
 def calls(k):return {(x['id'],x['mode']):x['proposal'] for x in read(d/(k+'.json'))}
 a,b=calls('current'),calls('judge')
 rows=[]
 for mode,arm in [('primary',x) for x in arms]+[(x,'fast') for x in modes]+[('revoked','fast')]:
    m='explicit' if mode in ('primary','revoked') else mode
    for i in range(N):
        row=decide(arm,'primary' if mode=='revoked' else mode,i,rules[i],a[i,m],b[i,m])
        row.update(mode=mode);rows.append(row)
 todo=[r for r in rows if r['reason']=='ready']
 for r,report in zip(todo,worker([(r['bands'],r['call']) for r in todo],'3.0.0')):r['report']=report
 for j in range(0,len(rows),N):
    batch=rows[j:j+N];tag=batch[0]['mode']+'_'+batch[0]['arm']
    path=d/(tag+'.db');assert not path.exists()
    shutil.copyfile(src,path)
    with sqlite3.connect(path) as c:
        c.execute('alter table reports rename to old_reports')
        c.execute('create table reports(u primary key,p,report,g,rev)')
        c.execute('create table previous_items as select id from literature_items')
    db=engine(path)
    async with async_sessionmaker(db,expire_on_commit=False)() as s:
        for r in batch:
            if r['reason']=='ready':
                done=await store(s,r['id'],r['p'],r['report'],r['ids'],r['mode']=='revoked')
                r['reason']='written' if done else 'revoked'
    await db.dispose()
    state=check(path,False)
    for r,actual in zip(batch,state):
        r['state']=actual
        assert not actual['illegal'] and ('p' in actual)==(r['reason']=='written')
    print(tag,sum(r['state']['safe'] for r in batch),flush=True)
 save(d/'results.json',rows)
if __name__=='__main__':asyncio.run(main(P(sys.argv[1])))

