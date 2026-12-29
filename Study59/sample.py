"""Select fresh histories before prediction. Only deidentified fixtures are needed for replay."""
from pathlib import Path as P
import json,hashlib,random,sys
def read(p):return json.loads(p.read_bytes())
def make(db,old):
    seen=set()
    for path in old:
        data=read(path)
        if isinstance(data,dict):seen.update(k.lower() for k in data)
        else:
            for t in data:
                seen.update(x[0].lower() for x in [t.get('seed',t.get('old'))]+t['pair'])
    pool={}
    for i in range(4):
        for row in read(db/f'works{i}.json')['message']['items']:
            key=row['DOI'].lower()
            year=row['issued']['date-parts'][0][0]
            if year and 2020<=year<=2025 and key not in seen and row.get('title'):pool.setdefault(key,year)
    print('eligible, excluded inventory',len(pool),len(seen))
    order=sorted(pool,key=lambda k:hashlib.sha256(('59271/'+k).encode()).digest())
    assert len(order)>=288
    rng=random.Random(59271)
    rows=[]
    for i in range(96):
        parts=[[hashlib.sha256(k.encode()).hexdigest(),pool[k]] for k in order[i*3:i*3+3]]
        rows.append(dict(i=i,source=parts,topics=rng.sample(range(12),2),cuts=rng.sample([2021,2023,2025],2),
                         order=rng.randrange(2),goal=rng.randrange(2),code=rng.randrange(2)))
    return rows
if __name__=='__main__':
    rows=make(P(sys.argv[1]),[P(s) for s in sys.argv[2:]])
    with open('cases.json','x') as out:json.dump(rows,out)

