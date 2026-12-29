from design import *
sys.path.insert(0,str(here.parent/'Study63'))
from common63 import ROOT,clock,code,us,write
sys.path.insert(0,str(here.parent/'Study56'))
import subprocess,urllib.request as http
from inference import models,base,cache,sha
def run(d,stage):
 old=stage=='old'
 ok=None if old else read(d/'verified.json')
 jobs=[dict(id=i,mode=mode,model=names[(names.index(task(i)['model'])+(stage=='judge'))%3]) for i in range(N) for mode in (['old'] if old else modes)]
 grammar='root ::= [12] [DO] | "ASK"' if old else 'root ::= [12] | "ASK"'
 from concurrent.futures import ThreadPoolExecutor
 sig=json.loads((ROOT.parent/'Study56/runtime.json').read_bytes())
 assert sha(cache)==sig['server']
 for i,m in enumerate(names):
    assert sha(base/models[m])==sig[m]
    port=19867+i;url='http://127.0.0.1:'+str(port)
    with (d/(stage+m+'.log')).open('ab') as log,(d/(stage+m+'.jsonl')).open('x',encoding='utf8') as out:
        proc=subprocess.Popen([str(cache),'-m',str(base/models[m]),'--alias',m,'--host','127.0.0.1','--port',str(port),'--parallel','1','-ngl','99','-c','2048','--jinja'],stdout=log,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            for _ in range(180):
                if proc.poll()!=None:raise RuntimeError('server exit')
                try:
                    if json.load(http.urlopen(url+'/health',timeout=2))['status']=='ok':break
                except Exception:time.sleep(1)
            selected=[t for t in jobs if t['model']==m];random.Random(seed).shuffle(selected)
            for t in selected:
                content=prompt(t['id'],t['mode'],not old and ok[t['id']])+(' /no_think' if m=='Qwen' else '')
                req=dict(model=m,messages=[dict(role='user',content=content)],grammar=grammar,temperature=0,seed=seed,max_tokens=96,chat_template_kwargs={'enable_thinking':False})
                tick=clock()
                res=json.load(http.urlopen(http.Request(url+'/v1/chat/completions',data=json.dumps(req).encode(),headers={'Content-Type':'application/json'}),timeout=120))
                elapsed=us(tick)
                raw=res['choices'][0]['message']['content'].strip()
                proposal=raw if raw in (['1D','1O','2D','2O','ASK'] if old else ['1','2','ASK']) else '-'
                print(json.dumps(dict(id=t['id'],mode=t['mode'],model=m,proposal=proposal,prompt=code(content.encode()),us=elapsed,tokens=res['usage']['completion_tokens'],inputs=res['usage']['prompt_tokens'])),file=out,flush=True)
        finally:proc.terminate();proc.wait()
        print('collected',m,len(selected),flush=True)
 answers=sorted([json.loads(line) for m in names for line in (d/(stage+m+'.jsonl')).read_text().splitlines()],key=lambda x:x['id'])
 assert len(answers)==len(jobs)
 write(d/(stage+'.json'),answers)
if __name__=='__main__':run(P(sys.argv[1]),sys.argv[2])



