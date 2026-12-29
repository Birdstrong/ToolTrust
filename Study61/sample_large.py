from pathlib import Path
import hashlib,json,sys
def items(p):return json.loads(p.read_bytes())['message']['items']
def h(d):return hashlib.sha256(d.encode()).hexdigest()
def sample(source,prior,first,paths):
    seen=set()
    for p in paths:
        data=json.loads(p.read_bytes())
        if isinstance(data,dict):seen.update(k.lower() for k in data)
        else:
            for t in data:
                seen.update(x[0].lower() for x in [t.get('seed',t.get('old'))]+t['pair'])
    for i in range(4):seen.update(x['DOI'].lower() for x in items(prior/f'works{i}.json'))
    for i in range(10):seen.update(x["DOI"].lower() for x in items(first/f"query{i}.json"))
    out=[]
    for i in range(10):
        if not (source/f"query{i}.json").exists():continue
        works=[]
        for x in items(source/f'query{i}.json'):
            doi=x['DOI'].lower();y=x.get('issued',{}).get('date-parts',[[None]])[0]
            if not y or not y[0] or not 2020<=y[0]<=2025 or doi in seen:continue
            seen.add(doi);works.append([doi,y[0]])
        print('query, available, batches',i,len(works),len(works)//96)
        for j in range(0,len(works)-95,96):
            r=works[j:j+96]
            out.append(dict(batch=len(out),topic=i,doi=[d for d,y in r],year=[y for d,y in r]))
    assert len(set(x for r in out for x in r['doi']))==96*len(out)
    assert not set(h(x) for r in out for x in r['doi'])&{x[0] for t in json.loads((Path(__file__).resolve().parents[1]/'Study59/cases.json').read_bytes()) for x in t['source']}
    return out
if __name__=='__main__':
    src,prior,first,dest,*old=map(Path,sys.argv[1:])
    assert len(old)==7
    data=sample(src,prior,first,old)
    with dest.open('x',encoding='utf8') as f:json.dump(data,f,separators=(',',':'))

