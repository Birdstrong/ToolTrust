"""Optional refresh. Crossref is mutable. Save raw responses only outside the repo."""
import json,sys,time,urllib.parse,urllib.request
from pathlib import Path
topics=['agent memory','tool using language models','agent workflows','software agents','agent safety','autonomous agents','multi agent systems','language model planning','agent reasoning','agent evaluation']
if __name__=='__main__':
    dest=Path(sys.argv[1]);dest.mkdir(exist_ok=True)
    for i,t in enumerate(topics):
        p=dest/f'query{i}.json'
        if p.exists(): continue
        params={'query.title':t,'rows':600,'filter':'from-pub-date:2020-01-01,until-pub-date:2025-12-31','select':'DOI,issued'}
        for trial in range(2):
            try:
                url='https://api.crossref.org/works?'+urllib.parse.urlencode(params)
                with urllib.request.urlopen(url,timeout=22) as f:b=f.read()
                print(i,len(json.loads(b)['message']['items']),flush=True)
                p.write_bytes(b);break
            except Exception as x: print(i,type(x).__name__,flush=True);time.sleep(3)
        time.sleep(1)

