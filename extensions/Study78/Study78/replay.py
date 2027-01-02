"""Rerun actual historical and current CLI from archived nominations without model calls.
Create a fresh work directory. This produces a separate replay manifest.
"""
from core import *
import shutil,subprocess as sp
def past(archive,out,tools):
    old=cli(tools,True)
    out.mkdir(parents=True)
    for f in ['input.json','prior-commits.json','Qwen.jsonl','Gemma.jsonl']:
        shutil.copyfile(archive/f,out/f)
    wins=load(out/'input.json')
    db=out/'old.sqlite'
    with sqlite3.connect(db) as c:
        c.execute('create table reports(id text primary key, selection text, note text)')
        c.executemany('insert into reports values(?,?,?)',[(str(i)+'/'+str(k),'previous','pending') for i in range(len(wins)) for k in [0,1]])
    mem=[]
    for i,w in enumerate(wins):
        key=f'{i}/{i%2}'
        ids=[j for j,row in enumerate(w['rows']) if row[2]>=10]
        assert old(db,key,ids,True)=='ok'
        with sqlite3.connect(db) as c:
            answer,note=c.execute('select selection,note from reports where id=?',(key,)).fetchone()
        assert note==None and json.loads(answer)==ids
        mem.append(dict(label=w['repo']+' release '+str(w['block']+1),queue=i%2,rule=10,bits=ids,revision=w['commits'][0]))
    assert mem==load(archive/'memory.json')
    save(out/'memory.json',mem)
    save(out/'generation-lock.json',{p.name:sha(p) for p in list(src.glob('*.py'))+[src/'refine-logs/EXPERIMENT_PLAN.md',src/'runtime.json',out/'input.json',out/'memory.json',out/'old.sqlite']})
if __name__=='__main__':
    archive,out,tools=map(P,sys.argv[1:4])
    past(archive,out,tools)
    sp.run([sys.executable,'-B',str(src/'execute.py'),str(out),str(tools)],check=True)
    for f in ('commands.csv','trials.json'):
        assert sha(out/f)==sha(archive/f),f
    for f in ('old.sqlite','new.sqlite'):
        with sqlite3.connect(archive/f) as a,sqlite3.connect(out/f) as b:
            for table, in a.execute("select name from sqlite_master where type='table'"):
                assert table in ('reports','auth','attempts')
                query='select * from '+table+' order by 1'
                assert list(a.execute(query))==list(b.execute(query))
    print('Both databases and all decisions match.')

