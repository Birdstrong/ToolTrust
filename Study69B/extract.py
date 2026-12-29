"""Read the 30 archived Crossref responses as specified in Study69/README.md."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'Study69'))
from sample import exclusions,digest
seen,hashes=exclusions()
pool=[]
for i in range(30):
    topic=[]
    for x in json.loads((Path(sys.argv[1])/(str(i)+'.json')).read_bytes())['message']['items']:
        d=x['DOI'].lower()
        y=x.get('issued',{}).get('date-parts',[[None]])[0]
        if d in seen or not y or not y[0] or not 2020<=y[0]<=2025 or digest(d.encode()) in hashes: continue
        topic.append([d,y[0]])
        seen.add(d)
    pool+=topic[len(topic)//96*96:]
assert pool[:160]==json.loads(Path(__file__).with_name('items.json').read_bytes())
print('Study69B source extraction verified')
