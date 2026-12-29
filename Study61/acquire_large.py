from pathlib import Path
import json,sys,time,urllib.request,urllib.parse

titles=['artificial intelligence agents','agent based simulation','cooperative agents','agent architecture','autonomous systems','reinforcement learning agents','knowledge agents','human agent interaction','conversational agent','multiagent learning']
if __name__=='__main__':
    dest=Path(sys.argv[1]);dest.mkdir(exist_ok=True)
    for i,t in enumerate(titles):
        p=dest/f'query{i}.json'
        if p.exists():continue
        q=urllib.parse.urlencode({'query.title':t,'rows':1000,'filter':'from-pub-date:2020-01-01,until-pub-date:2025-12-31','select':'DOI,issued'})
        for trial in range(2):
            try:
                with urllib.request.urlopen('https://api.crossref.org/works?'+q,timeout=32) as f:b=f.read()
                print(i,len(json.loads(b)['message']['items']),flush=True);p.write_bytes(b);break
            except Exception as x:print(i,type(x).__name__,flush=True);time.sleep(4)
        time.sleep(1)

