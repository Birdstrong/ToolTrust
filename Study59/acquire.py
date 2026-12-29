"""Optional acquisition. Keep original responses in a private working directory."""
import json,urllib.request as u,urllib.parse as url,time,sys
from pathlib import Path
def download(folder):
    folder.mkdir(exist_ok=True)
    for i,topic in enumerate(['agent planning','language agents','multi agent coordination','intelligent agents']):
        path=folder/f'works{i}.json'
        if path.exists():continue
        params={'query.title':topic,'rows':350,'filter':'from-pub-date:2020-01-01,until-pub-date:2025-12-31','select':'DOI,title,issued'}
        for attempt in range(3):
            try:
                body=u.urlopen('https://api.crossref.org/works?'+url.urlencode(params),timeout=45).read()
                print(i,len(json.loads(body)['message']['items']),flush=True)
                path.write_bytes(body)
                break
            except Exception as e:print(type(e).__name__,flush=True);time.sleep(3)
        time.sleep(2)
if __name__=='__main__':download(Path(sys.argv[1]))
