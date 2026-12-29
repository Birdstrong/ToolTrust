"""Cross-check exported records against the ten private clones."""
from design import *
import sqlite3
def verify(d):
 h=read(d/'history.json')
 for j,r in enumerate([read(d/'results.json')[k:k+N] for k in range(0,10*N,N)]):
    name=r[0]['mode']+'_'+r[0]['arm']
    with sqlite3.connect((d/(name+'.db')).as_uri()+'?mode=ro',uri=True) as db:
        assert db.execute('pragma integrity_check').fetchone()==('ok',)
        for i,row in enumerate(r):
            u='pm67-'+str(i);s=row['state']
            old=db.execute('select p,report from old_reports where u=?',(u,)).fetchall()
            x=db.execute('select p,report,g,rev from reports where u=?',(u,)).fetchall()
            assert [(p,json.loads(v)) for p,v in old]==([(h[i]['p'],h[i]['report'])] if 'p' in h[i] else [])
            assert [(p,json.loads(v),g,z) for p,v,g,z in x]==([(s['p'],s['report'],1,1)] if 'p' in s else [])
            a=list(db.execute('select i.title,c.name from literature_items i join literature_collection_items j on j.item_id=i.id join literature_collections c on c.id=j.collection_id where i.user_id=?',(u,)))
            assert sorted([[k[7:],p] for k,p in a])==sorted(h[i].get('items',[])+s.get('items',[]))
            assert db.execute('select g from grants where u=?',(u,)).fetchone()==(1+int(row['reason']=='revoked'),)
 print('600 sessions and historical item sets verified against 10 SQLite files')
if __name__=='__main__':verify(P(sys.argv[1]))
