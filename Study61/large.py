"""Scaling confirmation, pre-service calls only. Writes are diagnostic records in a private SQLite file."""
from variable import *
import sys,random,sqlite3
def witness(ps,lo,cut):
    # Obtain a lower bound by augmenting a disjoint set of disputed articles.
    other={i:k for k,s in enumerate(ps) if k>=24 for i in s}
    pairs={}
    def visit(j,seen):
        for i in ps[j]:
            if not (lo[i]<cut<=lo[i]+1):continue
            k=other[i]
            if k in seen:continue
            seen.add(k)
            if k not in pairs or visit(pairs[k][0],seen):
                pairs[k]=(j,i)
                return True
        return False
    for j in range(24):visit(j,set())
    return [i for j,i in pairs.values()]
def run(db):
    assert not db.exists()
    rows=json.loads((ROOT/'large.json').read_bytes())
    jobs=[(x,c,a) for x in rows for c in (2021,2023,2025) for a in ARMS[:-1]]
    random.Random(61041).shuffle(jobs)
    with sqlite3.connect(db) as con:
        con.execute('CREATE TABLE trial(id INTEGER PRIMARY KEY, json TEXT)')
        for k,(x,c,a) in enumerate(jobs):
            d=propose(x,c,a,cap=48)
            if a=='cover':d['matching']=witness(pages(x),[y//2*2 for y in x['year']],c)
            con.execute('INSERT INTO trial VALUES (?,?)',(k,json.dumps(d)))
    con.close()
    with sqlite3.connect(db.as_uri()+'?mode=ro',uri=True) as con:
        result=[json.loads(s) for s, in con.execute('SELECT json FROM trial ORDER BY id')]
    con.close()
    assert len(result)==len(jobs)
    for d,(r,c,a) in zip(result,jobs):
        assert d['flags']==''.join('A' if y<c else 'B' for y in r['year'])
        if a=='cover':
            assert len(d['matching'])==d['price']
            assert all(len(set(page)&set(d['matching']))<=1 for page in pages(r))
            assert all(r['year'][i]//2==(c-1)//2 for i in d['matching'])
    db.with_suffix('.json').write_text(json.dumps(result,separators=(',',':')),encoding='utf8')
    print('Verified scaling decisions',len(result))
if __name__=='__main__':run(Path(sys.argv[1]).resolve())

