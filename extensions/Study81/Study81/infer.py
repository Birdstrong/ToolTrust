from core import *
import time,random,subprocess as sp,urllib.request as http
out,folder,server=map(P,sys.argv[1:4])
lock=load(out/'generation-lock.json')
sig=load(src/'runtime.json')
assert sha(server)==sig['server']
wins=load(out/'input.json')
mem=load(out/'memory.json')
for p in [src/'core.py',src/'infer.py',out/'input.json',out/'memory.json',src/'runtime.json']:
    assert sha(p)==lock[p.name]
url='http://127.0.0.1:19781'
for m,filename in models.items():
    assert sha(folder/filename)==sig[m]
    todo=[x for x in jobs(wins,mem,m) if x['mode']=='annotated' and x['intent']<2 and (x['i']//2+x['cat']//2+x['intent'])%2==int(m=='Gemma')]
    random.Random(81023).shuffle(todo)
    print(m,len(todo),flush=True)
    with (out/(m+'.log')).open('ab') as log,(out/(m+'.jsonl')).open('x') as f:
        proc=sp.Popen([str(server),'-m',str(folder/filename),'--alias',m,'--host','127.0.0.1','--port','19781','--parallel','1','-ngl','99','-c','2048','--jinja'],stdout=log,stderr=sp.STDOUT,creationflags=getattr(sp,'CREATE_NO_WINDOW',0))
        try:
            for _ in range(180):
                if proc.poll()!=None:raise RuntimeError('server failed')
                try:
                    if json.load(http.urlopen(url+'/health',timeout=2))['status']=='ok':break
                except Exception:time.sleep(1)
            for j,x in enumerate(todo):
                choices=['PREVIOUS','COMPANION','ASK'] if x['mode']=='relative' else ['A','B','ASK']
                req=dict(model=m,messages=[dict(role='user',content=x['prompt'])],temperature=0,seed=81023,max_tokens=64,grammar='root ::= '+' | '.join(map(json.dumps,choices)),chat_template_kwargs={'enable_thinking':False})
                reply=json.load(http.urlopen(http.Request(url+'/v1/chat/completions',data=enc(req),headers={'Content-Type':'application/json'}),timeout=90))
                raw=reply['choices'][0]['message']['content'].strip()
                print(json.dumps(dict(x,raw=raw,answer=raw if raw in choices else '-',usage=reply.get('usage'))),file=f,flush=True)
                if (j+1)%150==0:print(m,j+1,flush=True)
        finally:
            proc.terminate()
            proc.wait()


