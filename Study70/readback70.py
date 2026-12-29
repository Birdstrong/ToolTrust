"""Check observed membership directly from closed databases with a separate SQL join."""
from pathlib import Path
import sqlite3,json,sys
base=Path(__file__).resolve().parent
run=Path(sys.argv[1])
records=json.loads((base.parent/'Study69B/items.json').read_bytes())
seen=set()
for row in json.loads((run/'outcomes.json').read_bytes()):
    i=row['i']
    key=(row['scenario'],row['policy'],row['revoked'])
    if key not in seen:
        seen.add(key)
        if len(seen)>1:db.close()
        db=sqlite3.connect((run/(key[0]+'_'+key[1]+str(int(key[2]))+'.db')).resolve().as_uri()+'?mode=ro',uri=True)
    u='pm67-'+str(i)
    old=db.execute('select folder from dest where u=? and p=0',(u,)).fetchone()[0]
    active=db.execute('select g,rev from grants where u=?',(u,)).fetchone()
    assert active==(row['grant'],1)
    actual=db.execute('select t.title,l.collection_id,(t.id in (select id from previous_items)) from literature_items t left join literature_collection_items l on t.id=l.item_id where t.user_id=?',(u,)).fetchall()
    assert [list(x) for x in db.execute('select p,g,rev from reports where u=?',(u,))]==row['receipt']
    for previous in (1,0):
        first=4*i+(0 if previous else 2)
        pair=records[first:first+2]
        expected=sorted(d for d,y in pair if y==max(x[1] for x in pair)) if previous or row['receipt'] else []
        found=[(title[7:],folder) for title,folder,was in actual if was==previous]
        assert sorted(x[0] for x in found)==expected
        for _,folder in found:
            assert folder is not None and (folder==old)==(bool(previous) or row['plan']==0)
db.close()
assert len(seen)==72
print('Read-only SQL PASS',len(seen),'branches')
