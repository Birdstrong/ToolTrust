from pathlib import Path as P
import urllib.request,urllib.parse,sys,time,hashlib,json
root=P(__file__).resolve().parent
queries='software testing|requirements engineering|program analysis|continuous integration|microservices|code review|defect prediction|software maintenance|software architecture|software quality|database systems|query optimization|graph databases|information retrieval|indexing|transaction processing|distributed systems|cloud computing|edge computing|resource scheduling|computer vision|image retrieval|speech recognition|machine translation|text classification|named entity recognition|knowledge graphs|question answering|sentiment analysis|recommender systems|natural language processing|federated learning|time series forecasting|data mining|data integration|fault detection|decision support|network management|parallel computing|computer networks'.split('|')
def collect(folder):
 folder.mkdir(exist_ok=True)
 seen={doi.lower() for name in ['batches','large'] for r in json.loads((root.parent/'Study61'/(name+'.json')).read_bytes()) for doi in r['doi']}
 excluded={x[0] for t in json.loads((root.parent/'Study59/cases.json').read_bytes()) for x in t['source']}
 rows=[]
 for i,q in enumerate(queries):
    fn=folder/(str(i)+'.json')
    if not fn.exists():
        url='https://api.crossref.org/works?'+urllib.parse.urlencode({'query.title':q,'rows':1000,'filter':'from-pub-date:2020-01-01,until-pub-date:2025-12-31','select':'DOI,issued'})
        for attempt in range(2):
            try:
                resp=urllib.request.urlopen(url,timeout=25).read()
                assert 'items' in json.loads(resp)['message']
                fn.write_bytes(resp);break
            except Exception as e:print(i,str(e)[:75],flush=True);time.sleep(2)
        time.sleep(1)
    if not fn.exists():continue
    arr=[]
    for w in json.loads(fn.read_bytes())['message']['items']:
        doi=w['DOI'].lower()
        y=w.get('issued',{}).get('date-parts',[[None]])[0]
        if not y or not y[0] or not 2020<=y[0]<=2025 or doi in seen or hashlib.sha256(doi.encode()).hexdigest() in excluded:continue
        arr.append((doi,y[0]));seen.add(doi)
        if len(arr)==384:break
    for j in range(0,len(arr)-95,96):
        d,t=zip(*arr[j:j+96]);rows.append(dict(batch=len(rows),topic=i,doi=d,year=t))
        if len(rows)==120:return rows
    print(i,len(arr),len(rows),flush=True)
 return rows
if __name__=='__main__':
 a=collect(P(sys.argv[1]));assert a
 with open(sys.argv[2],'x',encoding='utf8') as f:json.dump(a,f,separators=(',',':'))
 print('Batches',len(a))
