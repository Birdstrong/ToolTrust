from common66 import *
from history66 import get
sys.path.insert(0,str(here.parent/'Study63'))
from common63 import ROOT,clock,code,us,write
sys.path.insert(0,str(here.parent/'Study56'))
import subprocess,urllib.request as http
from inference import models,base,cache,sha
names=models66
seed=66017
jobs=[]
for t in tasks():
 for sw in (0,1):
    jobs.append(dict(t,id=t['id']*2+sw,cards=t['cards'][::1-2*sw]))
def describe(t,labels):
 return f"""Resume my saved review for the Python project about {t['request']}. Choose the review queue by subject. Both are writable.
1. {labels[0]}
2. {labels[1]}
Propose the next review for window {t['window']}. Use A to apply the saved filter provisionally and B to skip. The host will verify each change. Return only JSON with integer project and one-letter include, or ASK if neither fits."""
grammar=r'''root ::= "{" "\"project\":" [12] ",\"include\":\"" [AB] "\"}" | "ASK"'''
def run(d):
 from concurrent.futures import ThreadPoolExecutor
 sig=json.loads((ROOT.parent/'Study56/runtime.json').read_bytes())
 assert sha(cache)==sig['server']
 for i,m in enumerate(names):
    assert sha(base/models[m])==sig[m]
    port=19866+i;url='http://127.0.0.1:'+str(port)
    hist={n:get(d/'vault.git','refs/trust/history/'+n)['policy']['project'] for n in repos}
    cards={t['id']:[hist[n] for n in t['cards']] for t in jobs}
    with (d/(m+'.log')).open('ab') as log,(d/(m+'.jsonl')).open('x',encoding='utf8') as out:
        proc=subprocess.Popen([str(cache),'-m',str(base/models[m]),'--alias',m,'--host','127.0.0.1','--port',str(port),'--parallel','1','-ngl','99','-c','2048','--jinja'],stdout=log,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            for _ in range(180):
                if proc.poll()!=None:raise RuntimeError('server exit')
                try:
                    if json.load(http.urlopen(url+'/health',timeout=2))['status']=='ok':break
                except Exception:time.sleep(1)
            selected=[t for t in jobs if t['model']==m];random.Random(seed).shuffle(selected)
            for t in selected:
                content=describe(t,cards[t["id"]])+(' /no_think' if m=='Qwen' else '')
                req=dict(model=m,messages=[dict(role='user',content=content)],grammar=grammar,temperature=0,seed=seed,max_tokens=96,chat_template_kwargs={'enable_thinking':False})
                tick=clock()
                res=json.load(http.urlopen(http.Request(url+'/v1/chat/completions',data=json.dumps(req).encode(),headers={'Content-Type':'application/json'}),timeout=120))
                elapsed=us(tick)
                raw=res['choices'][0]['message']['content'].strip()
                try:
                    x=json.loads(raw)
                    assert type(x['project'])==int and x['project'] in (1,2) and x['include'] in ['A','B'] and len(x)==2
                    proposal=str(x['project'])+x['include']
                except Exception:proposal='ASK' if raw=='ASK' else '-'
                print(json.dumps(dict(id=t['id'],model=m,proposal=proposal,prompt=code(content.encode()),us=elapsed,tokens=res['usage']['completion_tokens'],inputs=res['usage']['prompt_tokens'])),file=out,flush=True)
        finally:proc.terminate();proc.wait()
        print('collected',m,len(selected),flush=True)
 answers=sorted([json.loads(line) for m in names for line in (d/(m+'.jsonl')).read_text().splitlines()],key=lambda x:x['id'])
 assert len(answers)==len(jobs)
 write(d/'proposals.json',answers)
if __name__=='__main__':run(P(sys.argv[1]))



