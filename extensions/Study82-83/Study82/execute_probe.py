"""Replay nominations through a common verifier and execute real authorized and stale calls."""
from challenge import *
import csv,gc
sys.path[1:1]=[str(src.parent/'Study81'),str(src.parent/'Study79')]
from planner import policy as plan, dispatch
from controls import catalog,payload
out,base=map(P,sys.argv[1:3])
prev=out.parent/'trial81'
for idx in ['generation-lock','design']:
    for n,h in load(out/(idx+'.json')).items():
        assert sha(next(p/n for p in (src,out) if (p/n).exists()))==h,n
proof=[src/'execute_probe.py',src/'challenge.py',out/'probe-lock.json',src.parent/'Study81/planner.py',*[src.parent/'Study79'/n for n in ['variable.py','rank.py','controls.py','weighted.py']],out/'generation-lock.json',*[p/n for p in (prev,out) for n in ['input.json','memory.json','Qwen.jsonl','Gemma.jsonl']]]
save(out/'probe-execution-lock.json',{f.parent.name+'/'+f.name:sha(f) for f in proof})
replies={}
for m in models:
    for x in map(json.loads,(out/(m+'-probe.jsonl')).read_bytes().splitlines()):
        d=replies.setdefault((x['source'],*identifier(x)),{})
        assert x['variant'] not in d
        d[x['variant']]=x
dbpath=out/'probe.sqlite'
assert not dbpath.exists()
invoke=cli(base/'Run71',False)
db=sqlite3.connect(dbpath)
db.executescript("""
create table reports(id text primary key, selection text, note text);
create table grants(id text primary key, active int, epoch int, revision int);
""")
conditions=['live','revoke','restore','remap']
def key(j,event,q):return f'{j}/{event}/{q}'
db.executemany("insert into reports values(?,'previous','pending')",((key(j,c,q),) for j in range(3*len(replies)) for c in conditions for q in range(2)))
db.execute('insert into grants select id,1,1,1 from reports')
for op in ['insert','update']:
    db.execute('create trigger check_'+op+' before '+op+""" on reports when not exists
    (select 1 from grants where id=new.id and active=1 and epoch=1 and revision=1)
    begin select raise(abort,'stale');end""")
db.commit()
def solve(x,mem):
    assert dispatch(mem,x['commits'])=='ties'
    pg=catalog(x)
    costs=[len(enc([[j,'00000000'] for j in page])) for page in pg]
    plans,query,*_=plan(mem['order'],pg,costs,True)
    def select():
        selection,seq=query('joint',lambda p:[(v,int(n)) for v,n in json.loads(payload(x,pg[p]))])
        paid=sum(len(payload(x,pg[p])) for p in seq)
        assert paid<=plans['joint'][0]
        return selection,paid
    return plans['joint'][0],select
def table(f,keys):
    z=csv.writer(f);z.writerow(keys.split());return z
j=0
with (out/'probe.csv').open('x',newline='') as f,(out/'probe-faults.csv').open('x',newline='') as g:
    w=table(f,'id source i repo model cat intent arm first last calls tokens strict target reserve paid live revoke restore remap')
    risk=table(g,'source i fault before after')
    for s,path in [(82,out),(81,prev)]:
        wins=load(path/'input.json');memory=load(path/'memory.json')
        tasks_by={i:[] for i in range(len(wins))}
        for m in models:
            for t in tasks(wins,memory,m):tasks_by[t['i']].append(t)
        for i,(x,mem) in enumerate(zip(wins,memory)):
            assert len(tasks_by[i])==6
            base_record=fixtures(x,mem,0)
            for fault,now in faults(base_record).items():
                earlier=bind(base_record)
                assert earlier and not bind(now) and not gate(earlier,now)
                risk.writerow([s,i,fault,'hold','hold'])
            reserve,select=solve(x,mem)
            for t in tasks_by[i]:
                r=primary(x,mem,t)
                hist=replies[(s,*identifier(t))]
                for v,(p,choices) in variants(t,r).items():
                    if v in hist:
                        assert hist[v]['prompt']==p and hist[v]['answer'] in choices+['-']
                strict={a:obj for a,obj,trail in branches2(hist,r)}
                for arm,action,trail in branches2(hist,r):
                    responses=[hist[v] for v in trail]
                    first,last=(responses[0]['answer'],responses[-1]['answer']) if responses else ('-','-')
                    tokens=sum(x1['usage']['total_tokens'] for x1 in responses)
                    paid=0; q='';status=['hold']*4
                    if gate(action,r) and reserve<=512:
                        assert action.threshold==20 and action.clear_note and action.revision==action.epoch==1
                        q=x['keys'].index(action.key)
                        ids,paid=select()
                        db.execute("update grants set active=0,epoch=2 where id in (?,?)",(key(j,'revoke',q),key(j,'restore',q)))
                        db.commit()
                        db.execute("update grants set active=1,epoch=3 where id=?",(key(j,'restore',q),))
                        db.execute("update grants set revision=2 where id=?",(key(j,'remap',q),))
                        db.commit()
                        status=[invoke(dbpath,key(j,c,q),ids,False) for c in conditions]
                        assert status==['ok','blocked','blocked','blocked'],(j,status)
                    elif action:status=['budget']*4
                    w.writerow([j,s,i,x['repo'],t['model'],t['cat'],t['intent'],arm,first,last,len(trail),tokens,int(len(trail)==1 and gate(action,r) and reserve<=512),q,reserve,paid,*status])
                    j+=1
            if i%8==0:print(s,i,j,flush=True);f.flush();gc.collect()
assert j==len(replies)*3
db.close()
print('done',j)



