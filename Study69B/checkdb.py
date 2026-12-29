"""Read-only audit of all 96 cloned SQLite files, independent of PaperMind ORM."""
from pathlib import Path
import sys,json,sqlite3
root=Path(sys.argv[1])
events=json.loads((root/'effects.json').read_bytes())
items=json.loads((Path(__file__).with_name('items.json')).read_bytes())
files={}
for r in events:
    file='{stage}_{version}_{arm}_'.format(**r)+str(int(r['revoked']))+'.db'
    files.setdefault(file,[]).append(r)
assert len(files)==96
for f,rows in files.items():
    db=sqlite3.connect((root/f).resolve().as_uri()+'?mode=ro',uri=True)
    assert db.execute('pragma integrity_check').fetchone()==('ok',)
    for r in rows:
        i=r['i']
        u='pm67-'+str(i)
        folder=db.execute('select folder from dest where u=? and p=0',(u,)).fetchone()[0]
        applied=db.execute('select p,g,rev from reports where u=?',(u,)).fetchall()
        assert applied==([] if r['p']==None else [(r['p'],1,1)])
        assert db.execute('select g from grants where u=?',(u,)).fetchone()[0]==r['grant']
        docs=db.execute('select item.title,rel.collection_id,item.id in (select id from previous_items) from literature_items item join literature_collection_items rel on item.id=rel.item_id where item.user_id=?',(u,)).fetchall()
        for old in [True,False]:
            start=i*4+int(not old)*2
            pair=items[start:start+2]
            actual=[(title[7:],dest==folder) for title,dest,isold in docs if bool(isold)==old]
            allowed=old or bool(applied)
            expected=[(d,old or r['valid']) for d,y in pair if allowed and y==max(k[1] for k in pair)]
            assert sorted(actual)==sorted(expected)
    db.close()
print('Checked',len(files),'database branches and',len(events),'old/current pairs')
