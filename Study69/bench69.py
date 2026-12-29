import gc, hashlib, json, platform, random, sqlite3, statistics as st, sys, time
from pathlib import Path
from weighted import solve, check
here = Path(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'Study65'))
from solve65 import choose, v
arms = ['leaf','cover','hybrid','sparse']
def sha(b):
    return hashlib.sha256(b).hexdigest()
def freeze():
    files = ['Study69/'+f for f in ['protocol.md','sample.py','sources.json','cohort.json',
                                     'bench69.py','weighted.py','stats69.py']]
    files += ['Study65/solve65.py','Study64/common64.py','Study63/common63.py','Study61/variable.py']
    return {f:sha((here.parent/f).read_bytes()) for f in files}
def compact(x):
    return json.dumps(x,ensure_ascii=False,separators=(',',':')).encode()
def body(r,p,known=False):
    return compact([[r['doi'][k],2000 if known else r['year'][k]] for k in p])
def select(arm,m,w,bits):
    if arm=='sparse':
        return solve(m,w,bits)
    if arm!='hybrid':
        return choose(arm,m,w,bits),[]
    # Follow exactly the Study65 Leaf reductions, then solve the residual exactly.
    picked = []
    n = len(m)//2
    while bits:
        for i,mask in enumerate(m):
            edge = mask & bits
            if edge.bit_count()!=1: continue
            other = range(n,2*n) if i<n else range(n)
            j = next(k for k in other if m[k]&edge)
            if w[j]<=w[i]: break
        else: break
        picked.append(j)
        bits &= ~m[j]
    return picked+(solve(m,w,bits)[0] if bits else []),[]
def prepare(r,cut):
    ps = v.pages(r)
    lo = [y//2*2 for y in r['year']]
    m = v.masks(ps)
    w = [len(body(r,p,True)) for p in ps]
    return ps,lo,m,w,v.missing(lo,cut)
def oracle(r,cut):
    return ''.join('B' if y>=cut else 'A' for y in r['year'])
def measure(out,cohort):
    conn = sqlite3.connect(out/'pages.db')
    conn.execute('CREATE TABLE pages(b,j,body BLOB, PRIMARY KEY(b,j)) WITHOUT ROWID')
    with conn:
        for b,r in enumerate(cohort):
            for j,p in enumerate(v.pages(r)):
                payload = body(r,p)
                assert len(payload)==len(body(r,p,True))
                conn.execute('INSERT INTO pages VALUES (?,?,?)',(b,j,payload))
    conn.execute('PRAGMA query_only=ON')
    rng = random.Random(69019)
    tasks = [(i,c) for i in range(len(cohort)) for c in (2021,2023,2025)]
    rng.shuffle(tasks)
    clock = time.perf_counter_ns
    trials = []
    gc.disable()
    try:
        for b,cut in tasks:
            r = cohort[b]
            ps,lo,m,w,bits = prepare(r,cut)
            expected = oracle(r,cut)
            def read(j):
                payload = conn.execute('SELECT body FROM pages WHERE b=? AND j=?',(b,j)).fetchone()[0]
                return [a[1] for a in json.loads(payload)]
            rows = {a:dict(plan_ns=[],total_ns=[]) for a in arms}
            for turn in range(10):
                order = rng.sample(arms,len(arms))
                for arm in order:
                    start = clock()
                    ids,dual = select(arm,m,w,bits)
                    midpoint = clock()
                    result = v.reconstruct(lo,cut,ids,ps,read)
                    end = clock()
                    assert expected==result
                    row = rows[arm]
                    if not turn:
                        row.update(ids=ids,dual=dual,flags=result,cost=sum(w[j] for j in ids))
                    else:
                        assert ids==row['ids'] and dual==row['dual']
                        row['plan_ns'].append(midpoint-start)
                        row['total_ns'].append(end-start)
            check(m,w,bits,rows['sparse']['ids'],rows['sparse']['dual'])
            assert rows['cover']['cost']==rows['hybrid']['cost']==rows['sparse']['cost']<=rows['leaf']['cost']
            trials.append(dict(batch=b,topic=r['topic'],cut=cut,cap=int(16*st.median(w)),arms=rows))
    finally:
        gc.enable()
        conn.close()
    return trials
def commit(out,cohort,trials):
    db = sqlite3.connect(out/'receipts.db')
    db.executescript('CREATE TABLE grants(project PRIMARY KEY,rev,allowed); CREATE TABLE receipts(b,c,a,project,contents,PRIMARY KEY(b,c,a));')
    with db:
        db.executemany('INSERT INTO grants VALUES (?,1,1)',[(i,) for i in range(len(cohort))])
    for t in trials:
        b = t['batch']
        for a,z in t['arms'].items():
            if z['cost']>t['cap']: continue
            payload = compact([d for d,f in zip(cohort[b]['doi'],z['flags']) if f=='B'])
            with db:
                db.execute('INSERT INTO receipts SELECT ?,?,?,project,? FROM grants WHERE project=? AND rev=1 AND allowed=1',
                           (b,t['cut'],a,payload,b))
    db.close()
    db = sqlite3.connect(out/'receipts.db')
    rows = []
    for b,c,a,p,data in db.execute('SELECT * FROM receipts ORDER BY b,c,a'):
        r = cohort[b]
        assert p==b and json.loads(data)==[d for d,y in zip(r['doi'],r['year']) if y>=c]
        rows.append([b,c,a,p,sha(data)])
    db.close()
    assert len(rows)==sum(z['cost']<=t['cap'] for t in trials for z in t['arms'].values())
    return rows
if __name__=='__main__':
    if not __debug__: raise RuntimeError('Assertions required')
    out = Path(sys.argv[1])
    out.mkdir(parents=True,exist_ok=True)
    if any(out.iterdir()): raise FileExistsError('Use a fresh output directory')
    lock = freeze()
    (out/'lock.json').write_bytes(compact(lock))
    print('Frozen',sha(compact(lock)),flush=True)
    cohort = json.loads((here/'cohort.json').read_bytes())
    assert len(cohort)==176
    trials = measure(out,cohort)
    receipts = commit(out,cohort,trials)
    meta = dict(python=sys.version.split()[0],sqlite=sqlite3.sqlite_version,os=platform.system(),
                machine=platform.machine(),clock=str(time.get_clock_info('perf_counter')))
    assert lock==freeze()
    (out/'raw.json').write_bytes(compact(dict(meta=meta,trials=trials,receipts=receipts)))
    print('Checked',len(trials),'decisions and',len(receipts),'receipts')
