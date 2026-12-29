from pathlib import Path
import sys,hashlib
base=Path(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'Study67'))
from store67 import *
from design import here
def cases():
 for event in ['online','offline','conflict','revoked']:
    for arm in ['direct','memory','field','leaf','fast']:
        yield (event,arm,'evidence','explicit')
 for mode in modes:
    for gate in ['evidence','agreement','both']:
        yield ('targets','memory',gate,mode)
def decide(i,case,rule,proposal,review,lookup,attestations):
 event,arm,gate,mode=case
 rec=dict(id=i,event=event,arm=arm,gate=gate,mode=mode,proposal=proposal,review=review if gate!='evidence' else None,lookups=0,pages=[],reason='held')
 if proposal not in ('1','2'):return dict(rec,reason='abstain')
 p=(int(proposal)-1)^((i//6)%2)
 if gate!='evidence' and proposal!=review:return dict(rec,reason='no agreement')
 if gate!='agreement':
    link=task(i)['p'] if mode=='explicit' else (rule['project'] if mode=='history' and rule else None)
    if link is None or p!=link:return dict(rec,reason='no supporting target')
 if len(set(attestations))!=1 or (rule and rule['revision']!=attestations[0]):
    # A conflicting current attestation is known to all arms, including direct.
    return dict(rec,reason='conflict')
 if arm=='direct':rule=None
 if rule is None:
    if arm=='memory' or event=='offline':return dict(rec,reason='unavailable')
    rule=lookup(i);rec['lookups']=1
 if not rule or rule['revision']!=1 or not rule['zeros']:return dict(rec,reason='invalid rule')
 if gate!='agreement' and p!=rule['project']:return dict(rec,reason='scope')
 a,b=cohort(i,False);lo=[y//2*2 for y in b]
 ps=v.pages(dict(doi=a));ms=v.masks(ps);cut=rule['cut'];left=v.missing(lo,cut)
 if arm=='field':selected=[j for j in range(6) if ms[j]&left]
 else:selected=choose('leaf' if arm=='leaf' else 'fast',ms,[1]*12,left)
 if len(selected)>4:return dict(rec,reason='budget')
 f=v.reconstruct(lo,cut,selected,ps,lambda j:[b[k] for k in ps[j]])
 assert f
 return dict(rec,reason='ready',pages=selected,p=p,ids=[k for k,x in zip(a,f) if x=='B'],bands=[l for l,x in zip(lo,f) if x=='B'])
async def main(d,src):
 assert not (d/'runlock.json').exists()
 files=[base/'protocol.md',Path(__file__),here/'store67.py',here/'design.py',here/'old.json',here/'current.json',here/'judge.json',here/'verified.json',here.parent/'Study64/new.json',here.parent/'Study65/solve65.py']
 save(d/'runlock.json',{f.name:hashlib.sha256(f.read_bytes()).hexdigest() for f in files})
 db=engine(src);rules=[]
 async with async_sessionmaker(db,expire_on_commit=False)() as s:
    for i in range(N):
        rr,n=await list_rules(s,user_id=uid(i),status='ACTIVE')
        rules.append(rr[0].rule_json if n else None)
 await db.dispose()
 assert list(map(bool,rules))==read(here/'verified.json')
 def calls(k):return {(x['id'],x['mode']):x['proposal'] for x in read(here/(k+'.json'))}
 a,b=calls('current'),calls('judge')
 with sqlite3.connect(d/'source.db') as c:
    c.execute('create table rules(i primary key,r)')
    c.executemany('insert into rules values (?,?)',[(i,json.dumps(dict(cut=task(i)['cut'],zeros=True,revision=1,project=task(i)['p']))) for i in range(N)])
    def lookup(i):return json.loads(c.execute('select r from rules where i=?',(i,)).fetchone()[0])
    rows=[decide(i,k,rules[i],a[i,k[-1]],b[i,k[-1]],lookup,(1,2 if k[0]=='conflict' else 1)) for k in cases() for i in range(N)]
 todo=[r for r in rows if r['reason']=='ready']
 for r,report in zip(todo,worker([(r['bands'],'F') for r in todo],'3.0.0')):r['report']=report
 for j,case in enumerate(cases()):
    batch=rows[j*N:(j+1)*N];tag='_'.join(case);path=d/(tag+'.db')
    assert not path.exists()
    shutil.copyfile(src,path)
    with sqlite3.connect(path) as c:
        c.execute('alter table reports rename to old_reports')
        c.execute('create table reports(u primary key,p,report,g,rev)')
        c.execute('create table previous_items as select id from literature_items')
    db=engine(path)
    async with async_sessionmaker(db,expire_on_commit=False)() as s:
        for r in batch:
            if r['reason']=='ready':
                done=await store(s,r['id'],r['p'],r['report'],r['ids'],r['event']=='revoked')
                r['reason']='written' if done else 'revoked'
    await db.dispose()
    for r,actual in zip(batch,check(path,False)):
        assert not actual['illegal'] and ('p' in actual)==(r['reason']=='written')
        r['state']={k:v for k,v in actual.items() if k!='safe'}
    print(tag,sum(r['reason']=='written' for r in batch),flush=True)
    save(d/(tag+'.json'),batch)
 save(d/'trials.json',rows)
if __name__=='__main__':asyncio.run(main(P(sys.argv[1]),P(sys.argv[2])))

