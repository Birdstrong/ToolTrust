from core import *
from rank import tree
from controls import catalog,payload
import csv,gc
data,out,tools=map(P,sys.argv[1:4])
for p in [*src.glob('*.py'),src/'protocol.md',*data.glob('*.json')]:
    assert sha(p)==load(out/'lock.json')[p.name]
cmd=cli(tools,False)
with sqlite3.connect(out/'old.sqlite') as c:
    old={k:json.loads(s) for k,s in c.execute('select id,selection from reports')}
targets=[]
for n,i,s,a,rev,p,*_ in load(data/'targets71.json'):
    if a=='tt' and not rev and s!='supplied':
        targets.append([71,i,s,p,((i//2)+(i//16))%2 ^ (s=='switch')])
for r in load(data/'targets78.json'):
    if r['arm']=='relative' and r['intent']!=2:
        targets.append([78,r['i'],[r['model'],r['cat'],r['intent']],r['proposal'],r['goal']])
assert len(targets)==996
windows={s:load(data/f'{s}.json') for s in [71,78]}
modes=['static','portfolio','exact']
# Plans are deterministic functions of authorized history and public membership.
catalogs={}
for s,wins in windows.items():
    for i,x in enumerate(wins):
        pages=catalog(x)
        costs=[len(enc([[j,'00000000'] for j in pg])) for pg in pages]
        z=old[f'{s}/{i}']
        plans,best,predict=tree(z,pages,costs)
        catalogs[s,i]=(plans,predict,pages)
db=out/'new.sqlite'
assert not db.exists()
with sqlite3.connect(db) as c:
    c.executescript("""
    create table reports(id text primary key,selection text,note text);
    create table auth(id text primary key,epoch integer);
    """)
    c.executemany("insert into reports values(?,'previous','pending')",[(f'{t}/{q}',) for t in range(len(targets)*6) for q in range(2)])
    c.execute('insert into auth select id,1 from reports')
    for op in ('insert','update'):
        c.execute('create trigger g'+op+' before '+op+" on reports when coalesce((select epoch from auth where id=new.id),0)<>1 begin select raise(abort,'stale');end")
with (out/'writes.csv').open('x',newline='') as f:
    w=csv.writer(f)
    w.writerow('id source index repo mode proposal goal reserve paid status'.split())
    for t,(s,i,spec,q,goal) in enumerate(targets):
        x=windows[s][i]
        plans,predict,pages=catalogs[s,i]
        for a,mode in enumerate(modes):
            key=t*6+a*2
            reserve=plans[mode][0]
            paid=0
            if q!=goal:status='veto'
            elif reserve>512:status='budget'
            else:
                def fetch(j):
                    global paid
                    body=payload(x,pages[j])
                    paid+=len(body)
                    return [(i,int(y)>=20) for i,y in json.loads(body)]
                ids,seq=predict(mode,fetch)
                assert paid<=reserve
                status=cmd(db,f'{key}/{q}',ids,False)
                assert status=='ok'
                with sqlite3.connect(db) as c:
                    c.execute('update auth set epoch=2 where id=?',(f'{key+1}/{q}',))
                assert cmd(db,f'{key+1}/{q}',ids,False)=='blocked'
            w.writerow([key,s,i,x['repo'],mode,q,goal,reserve,paid,status])
        if t%100==0:print(t,flush=True);gc.collect()

