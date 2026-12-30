"""Independent check of raw database rows after a live replay."""
from pathlib import Path
import sys,sqlite3,json
if not __debug__:raise RuntimeError('enable assertions')
work=Path(sys.argv[1])
for v in ('old','new','repair'):
    data=(work/(v+'.json')).read_bytes()
    assert data==(Path(__file__).parent/(v+'.json')).read_bytes()
    rows=json.loads(data)
    db=sqlite3.connect((work/(v+'.db')).resolve().as_uri()+'?mode=ro',uri=True)
    assert db.execute('pragma integrity_check').fetchone()==('ok',)
    assert db.execute('select count(*) from reports').fetchone()==(14976,)
    notes=0
    for j,(key,states) in enumerate(rows):
        for pos,expected in enumerate(states):
            rid=str(j)+'/'+str(pos)
            row=db.execute('select selection,note from reports where id=?',(rid,)).fetchone()
            grant=db.execute('select epoch from grants where id=?',(rid,)).fetchone()
            assert list(row+grant)==expected
            if row[0]!='previous':notes+=1
    db.close()
    print(v,len(rows),'trials',notes,'written reports, PASS')
