from core import *
from rank import tree
import csv,time,gc
from controls import catalog,payload
data,out,tools=map(P,sys.argv[1:4])
out.mkdir()
save(out/'lock.json',{x.name:sha(x) for x in [*src.glob('*.py'),src/'protocol.md',*data.glob('*.json')]})
cli_old=cli(tools,True)
db=out/'old.sqlite'
win={(s,i):r for s in [71,74,78] for i,r in enumerate(load(data/f'{s}.json'))}
with sqlite3.connect(db) as conn:
    conn.execute('create table reports(id text primary key,selection text,note text)')
    conn.executemany("insert into reports values(?,'old','pending')",[(f'{s}/{i}',) for s,i in win])
for (s,i),x in win.items():
    # Independent stable tie ordering is not part of the inference contract.
    z=sorted((j for j,row in enumerate(x['rows']) if row[2]>=10),key=lambda j:-x['rows'][j][2])
    assert len(enc(z))==len(enc(sorted(z)))
    assert cli_old(db,f'{s}/{i}',z,True)=='ok'
gc.collect()
with sqlite3.connect(db) as conn:
    history={key:json.loads(value) for key,value,note in conn.execute('select * from reports') if note is None}
assert len(history)==len(win)
with (out/'plans.csv').open('x',newline='') as f,(out/'paths.jsonl').open('x') as fp:
    w=csv.writer(f)
    w.writerow('source index repo mode count eligible maximum total observed portfolio'.split())
    cases=0
    for (s,i),x in win.items():
        z=history[f'{s}/{i}']
        rows=x['rows']
        assert sorted(z)==[j for j,row in enumerate(rows) if row[2]>=10]
        assert all(rows[a][2]>=rows[b][2] for a,b in zip(z,z[1:]))
        pages=catalog(x)
        prices=[len(enc([[j,'00000000'] for j in pg])) for pg in pages]
        plans,best,predict=tree(z,pages,prices)
        r={a:b for b,a in enumerate(z)}
        for mode,(mx,total) in plans.items():
            costs=[]
            for b in range(len(z)+1):
                ids,seq=predict(mode,lambda j:((i,r.get(i,len(z))<b) for i in pages[j]))
                assert ids==sorted(z[:b]) and len(seq)==len(set(seq))
                costs.append(sum(prices[j] for j in seq))
            assert (max(costs),sum(costs))==(mx,total)
            ids,seq=predict(mode,lambda j:((i,int(y)>=20) for i,y in json.loads(payload(x,pages[j]))))
            assert ids==[j for j,a in enumerate(rows) if a[-1]>=20]
            cost=sum(len(payload(x,pages[j])) for j in seq)
            assert costs[len(ids)]==cost
            w.writerow([s,i,x['repo'],mode,len(z),len(ids),mx,total,cost,best])
            print(json.dumps([s,i,mode,seq,costs]),file=fp)
        cases+=len(z)+1
        if i%50==0:print(s,i,cases,flush=True);gc.collect()
print('boundaries',cases)

