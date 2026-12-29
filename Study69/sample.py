"""Extract unused records, in source order, before computing any plans."""
import json, hashlib, sys
from pathlib import Path
base = Path(__file__).resolve().parent
def digest(b):
    return hashlib.sha256(b).hexdigest()
def exclusions():
    seen = {d.lower() for f in ('Study61/large','Study61/batches','Study64/new')
            for r in json.loads((base.parent/(f+'.json')).read_bytes()) for d in r['doi']}
    hashes = {x[0] for t in json.loads((base.parent/'Study59/cases.json').read_bytes()) for x in t['source']}
    return seen, hashes
if __name__ == '__main__':
    seen, hashes = exclusions()
    data, sources = [], []
    for i in range(30):
        raw = (Path(sys.argv[1]) / (str(i)+'.json')).read_bytes()
        items = json.loads(raw)['message']['items']
        pool = []
        for item in items:
            d = item['DOI'].lower()
            date = item.get('issued',{}).get('date-parts',[[None]])[0]
            if not date or not date[0] or not 2020 <= date[0] <= 2025: continue
            if d in seen or digest(d.encode()) in hashes: continue
            pool.append((d,date[0]))
            seen.add(d)
        sources.append(dict(topic=i,sha256=digest(raw),count=len(items),remaining=len(pool),discard=len(pool)%96))
        for j in range(0,len(pool)-95,96):
            doi, year = zip(*pool[j:j+96])
            data.append(dict(batch=len(data),topic=i,doi=doi,year=year))
    out = Path(sys.argv[2])
    for f, rows in [('cohort',data),('sources',sources)]:
        with (out/(f+'.json')).open('xb') as stream:
            stream.write(json.dumps(rows,separators=(',',':')).encode())
    print(len(data),len(set(b['topic'] for b in data)),len(data)*96)
