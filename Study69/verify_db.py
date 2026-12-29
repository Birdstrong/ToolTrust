"""Reopen both closed SQLite databases read-only. Do not trust planner flags."""
from pathlib import Path
import json,sqlite3,sys,hashlib
here = Path(__file__).resolve().parent
src = Path(sys.argv[1])
def database(name):
    return sqlite3.connect((src/name).resolve().as_uri()+'?mode=ro',uri=True)
batches = json.loads((here/'cohort.json').read_bytes())
data = json.loads((src/'raw.json').read_bytes())
db = database('pages.db')
assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
assert db.execute('SELECT count(*) FROM pages').fetchone()[0]==len(batches)*48
for i,r in enumerate(batches):
    articles = list(zip(r['doi'],r['year']))
    for j,payload in db.execute('SELECT j,body FROM pages WHERE b=?',(i,)):
        offset = (j%24)*4
        view = articles if j<24 else sorted(articles)
        assert [tuple(k) for k in json.loads(payload)]==view[offset:offset+4]
db.close()
db = database('receipts.db')
assert db.execute('PRAGMA integrity_check').fetchone()==('ok',)
assert list(db.execute('SELECT * FROM grants ORDER BY project'))==[(i,1,1) for i in range(len(batches))]
verified = []
for b,c,a,p,blob in db.execute('SELECT * FROM receipts ORDER BY b,c,a'):
    r = batches[b]
    assert p==b
    assert json.loads(blob)==[d for d,y in zip(r['doi'],r['year']) if y>=c]
    verified.append([b,c,a,p,hashlib.sha256(blob).hexdigest()])
assert verified==data['receipts']
db.close()
print('SQLite audit passed:',len(batches)*48,'pages and',len(verified),'receipts')
