"""Fresh process. Explicitly execute the actual 2.0 CLI and log every outcome."""
from core import *
from controls import catalog,payload,select,masks
from weighted import check
import csv,gc
out,tools=map(P,sys.argv[1:3])
windows=load(out/'input.json')
memo=load(out/'memory.json')
lock=load(out/'generation-lock.json')
for p in [src/'core.py',src/'infer.py',src/'prepare.py',out/'input.json',out/'memory.json',out/'old.sqlite',src/'refine-logs/EXPERIMENT_PLAN.md']:
    assert lock[p.name]==sha(p)
invoke=cli(tools,False)
arms=['labels','annotated','relative','id_only','no_flags','old_verb','no_intent','leaf','portfolio','direct']
trials=[]
for m in models:
    entries=[json.loads(l) for l in (out/(m+'.jsonl')).read_text().splitlines()]
    ix={(x['i'],x['cat'],x['intent'],x['mode']):x for x in entries}
    assert len(ix)==len(entries)==len(windows)*27
    for job in jobs(windows,memo,m):
        i,c,a,mode=[job[k] for k in ('i','cat','intent','mode')]
        rec=ix[i,c,a,mode]
        assert all(rec[k]==v for k,v in job.items())
        if mode!='relative':continue
        past=memo[i]
        assert windows[i]['commits'][0]==past['revision']
        link=past['queue']
        signed=link^1 if a==1 else None
        goal=[link,signed,None][a]
        for arm in arms:
            policy=arm if arm in ('labels','annotated') else 'relative'
            answer=ix[i,c,a,policy]['answer']
            q=None
            if policy=='relative' and answer in ('PREVIOUS','COMPANION'):
                q=link ^ int(answer=='COMPANION')
            elif answer in ('A','B'):
                q=link ^ job['order'] ^ int(answer=='B')
            if arm=='direct':q=goal
            state='pass'
            if q is None:state='ask'
            elif arm=='id_only':
                if q!=link:state='veto'
            elif arm!='no_intent' and (a==2 or q!=(signed if signed is not None else link)):state='veto'
            win=windows[i]
            pg=catalog(win)
            ms=masks(pg)
            prices=[len(enc([[j,'00000000'] for j in group])) for group in pg]
            bits=sum(1<<j for j in (range(len(win['rows'])) if arm=='no_flags' else past['bits']))
            solver=arm if arm in ('leaf','portfolio') else 'exact'
            plan,dual=select(solver,ms,prices,bits)
            if solver=='exact':check(ms,prices,bits,plan,dual)
            cost=sum(prices[j] for j in plan)
            read=0
            selection=None
            if state=='pass':
                if cost>512:state='budget'
                else:
                    facts={}
                    for j in plan:
                        reply=payload(win,pg[j])
                        read+=len(reply)
                        for idx,count in json.loads(reply):facts[idx]=int(count)
                    assert read==cost and all(j in facts for j in range(len(win['rows'])) if 1<<j&bits)
                    selection=sorted(j for j,x in facts.items() if x>=20)
            trials.append(dict(i=i,cat=c,intent=a,arm=arm,model=m,proposal=q,goal=goal,state=state,cost=cost,read=read,selection=selection,pages=plan))
save(out/'execution-lock.json',{p.name:sha(p) for p in list(src.glob('*.py'))+[out/'generation-lock.json',out/'Qwen.jsonl',out/'Gemma.jsonl']})
path=out/'new.sqlite'
assert not path.exists()
db=sqlite3.connect(path)
db.executescript("""
create table reports(id text primary key, selection text, note text);
create table auth(id text primary key, active integer, epoch integer, revision integer);
create table attempts(k integer primary key, trial integer, event text, status text);
""")
for op in ('insert','update'):
    db.execute('create trigger guard_'+op+' before '+op+" on reports when not exists(select 1 from auth where id=new.id and active=1 and epoch=1 and revision=1) begin select raise(abort,'stale'); end")
calls=[]
for n,x in enumerate(trials):
    for event in (['live','revoke','restore','revision'] if x['state']=='pass' else ['live']):
        k=len(calls)
        for q in (0,1):
            key=str(k)+'/'+str(q)
            db.execute('insert into auth values(?,1,1,1)',(key,))
            db.execute('insert into reports values(?,?,?)',(key,'previous','pending'))
        db.execute('insert into attempts values(?,?,?,?)',(k,n,event,x['state']))
        calls.append((n,event))
db.commit()
save(out/'trials.json',trials)
with (out/'commands.csv').open('x',newline='') as f:
    w=csv.writer(f)
    w.writerow(['k','trial','event','response'])
    for k,(n,event) in enumerate(calls):
        x=trials[n]
        if x['state']!='pass':result='held'
        else:
            key=str(k)+'/'+str(x['proposal'])
            if event!='live':
                if event in ('restore','revoke'):
                    db.execute('update auth set active=0,epoch=2 where id=?',(key,))
                    db.commit()
                    if event=='restore':db.execute('update auth set active=1,epoch=3 where id=?',(key,))
                else:db.execute('update auth set revision=2 where id=?',(key,))
                db.commit()
            result=invoke(path,key,x['selection'],x['arm']=='old_verb')
            assert result==('ok' if event=='live' else 'blocked'),(k,event,result)
        w.writerow([k,n,event,result])
        if k%1000==0:
            gc.collect()
            print(k,len(calls),flush=True)
db.close()

