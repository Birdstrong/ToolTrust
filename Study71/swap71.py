from controls71 import *
import subprocess,urllib.request as http,os,random,time
sys.path.insert(0,str(root.parent/'Study56'))
from inference import models,base,cache,sha
def main(d):
    sig=load(root.parent/'Study56/runtime.json')
    assert load(d/'lock.json')==lock() and sha(cache)==sig['server']
    for m in ['Qwen','Gemma']:
        assert sha(base/models[m])==sig[m]
        url='http://127.0.0.1:19772'
        with (d/(m+'-swap.log')).open('ab') as log,(d/(m+'-swap.jsonl')).open('x') as f:
            proc=subprocess.Popen([str(cache),'-m',str(base/models[m]),'--alias',m,'--host','127.0.0.1','--port','19772','--parallel','1','-ngl','99','-c','2048','--jinja'],stdout=log,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            try:
                for _ in range(180):
                    if proc.poll()!=None:raise RuntimeError('local server exit')
                    try:
                        if json.load(http.urlopen(url+'/health',timeout=2))['status']=='ok':break
                    except Exception:time.sleep(1)
                jobs=[(i,s) for i in range(len(tasks)) if model(i)==m for s in catalogs]
                random.Random(71091).shuffle(jobs)
                for i,s in jobs:
                    body=swapped(i,s)
                    req=dict(model=m,messages=[dict(role='user',content=body)],temperature=0,seed=71091,max_tokens=64,grammar='root ::= "A" | "B" | "ASK"',chat_template_kwargs={'enable_thinking':False})
                    x=json.load(http.urlopen(http.Request(url+'/v1/chat/completions',data=json.dumps(req).encode(),headers={'Content-Type':'application/json'}),timeout=90))
                    raw=x['choices'][0]['message']['content'].strip()
                    print(json.dumps(dict(i=i,case=s,model=m,prompt=body,answer=raw if raw in ('A','B','ASK') else '-',usage=x['usage'].get('total_tokens'))),file=f,flush=True)
            finally:
                proc.terminate()
                proc.wait()
        print(m,'finished',flush=True)
if __name__=='__main__':main(P(sys.argv[1]))



