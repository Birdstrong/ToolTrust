"""Verify private SQLite copies without importing any service or decision code."""
from labels68 import root
from design import read,here,task,N
from pathlib import Path
import sqlite3,sys
def verify(d):
 rows=read(d/'trials.json')
 old=read(here/'history.json')
 assert len(rows)==29*N
 for j in range(0,len(rows),N):
    batch=rows[j:j+N];path=d/('_'.join(batch[0][k] for k in ('event','arm','gate','mode'))+'.db')
    assert path.is_file()
    with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as c:
        assert c.execute('pragma integrity_check').fetchone()==('ok',)
        assert c.execute('select count(*) from reports').fetchone()[0]==sum(r['reason']=='written' for r in batch)
        assert c.execute('select count(*) from literature_items').fetchone()[0]==sum(len(r['state'].get('items',[]))+len(o.get('items',[])) for r,o in zip(batch,old))
        for i,r in enumerate(batch):
            u='pm67-'+str(i);s=r['state']
            for table,z in [('old_reports',old[i]),('reports',s)]:
                x=c.execute('select p,report,g,rev from '+table+' where u=?',(u,)).fetchall()
                assert [(p,__import__('json').loads(v),g,rv) for p,v,g,rv in x]==([(z['p'],z['report'],1,1)] if 'p' in z else [])
            assert c.execute('select g,rev from grants where u=?',(u,)).fetchone()==(1+int(r['reason']=='revoked'),1)
            pairs=c.execute('select i.title,c.name from literature_items i join literature_collection_items j on j.item_id=i.id join literature_collections c on c.id=j.collection_id where i.user_id=? and c.user_id=? and i.id not in (select id from previous_items)',(u,u))
            assert sorted([[k[7:],p] for k,p in pairs])==s.get('items',[])
 print('29 SQLite snapshots and 1,740 repeated task outcomes verified')
if __name__=='__main__':verify(Path(sys.argv[1]))
