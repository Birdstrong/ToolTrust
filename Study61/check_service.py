"""Direct read-only test on the service host. Do not include databases in releases."""
from pathlib import Path
import sqlite3,json,sys
from memory import load
import pages
def check(folder):
    for tag in ('reuse','page','scale'):
        saved=json.loads((folder/(tag+'.json')).read_bytes())
        frozen=json.loads((pages.ROOT/(tag+'.json')).read_bytes())
        ignore=lambda row:{k:v for k,v in row.items() if k not in ('ns','us')}
        assert list(map(ignore,saved))==list(map(ignore,frozen))
        db=sqlite3.connect((folder/(tag+'.db')).as_uri()+'?mode=ro',uri=True)
        assert db.execute('pragma integrity_check').fetchone()==('ok',)
        if tag=='scale':
            assert [json.loads(x) for x, in db.execute('select json from trial order by id')]==saved
            print(tag,len(saved),'planning rows')
        else:
            assert db.execute('select count(*) from deps').fetchone()[0]==len(saved)
            h=pages.read() if tag=='page' else load('cases.json')
            actual={}
            for uid,p,code,r,b,g,t,d in db.execute('select * from receipts'):
                u=int(uid);ev=saved[u].get('event','binding')
                assert (r,b,g,t,d)==(1+int('rule' in ev),1+int('binding' in ev),1,1,1)
                assert 'revoked' not in ev
                actual[u]=[p,code,[]]
            for uid,title,year in db.execute('select user_id,title,publication_year from literature_items'):
                u=int(uid);j=int(title.split()[-1]);row=saved[u]
                if tag=='page':
                    x=h[row['batch']]
                    assert year==x['year'][j] and year>=row['cut']
                else:
                    assert year==h[row['i']]['source'][1+(j^row['swap'])][1]
                actual[u][2].append(j)
            for v in actual.values():v[2].sort()
            assert all(x['receipt']==actual.get(k) for k,x in enumerate(saved))
            print(tag,len(saved),'trials',len(actual),'receipts',sum(len(x[2]) for x in actual.values()),'items')
        db.close()
if __name__=='__main__':check(Path(sys.argv[1]).resolve())

