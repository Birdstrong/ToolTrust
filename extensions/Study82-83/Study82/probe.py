from challenge import *
import time,random,subprocess as sp,urllib.request as http
out,folder,server=map(P,sys.argv[1:4])
sig=load(src/'runtime.json')
assert sha(server)==sig['server']
for name,h in load(out/'generation-lock.json').items():assert sha((src if (src/name).exists() else out)/name)==h
for name,h in load(out/'design.json').items():assert sha(src/name)==h
url='http://127.0.0.1:19882'
prev=out.parent/'trial81'
sources={s:(load(p/'input.json'),load(p/'memory.json')) for s,p in [(81,prev),(82,out)]}
files=[src/n for n in ['probe.py','challenge.py','challenge.md','policy.py']]+[out/'execution-lock.json']
lock={x.name:sha(x) for x in files}
if (out/'probe-lock.json').exists():assert load(out/'probe-lock.json')==lock
else:save(out/'probe-lock.json',lock)
for m,filename in models.items():
    assert sha(folder/filename)==sig[m]
    old={identifier(x):x for x in map(json.loads,(prev/(m+'.jsonl')).read_bytes().splitlines())}
    data={}
    saved={(x['source'],*identifier(x)):x for x in map(json.loads,(out/(m+'.jsonl')).read_bytes().splitlines()) if x['variant']=='feedback'}
    for s,(wins,mem) in sources.items():
        for t in tasks(wins,mem,m):
            i=t['i']
            r=primary(wins[i],mem[i],t)
            data[(s,*identifier(t))]=(t,r,variants(t,r))
    path=out/(m+'-probe.jsonl')
    hist={}
    if path.exists():
        for x in map(json.loads,path.read_bytes().splitlines()):
            hist.setdefault((x['source'],*identifier(x)),{})[x['variant']]=x
    with (out/(m+'-probe.log')).open('ab') as log,path.open('a') as f:
        proc=sp.Popen([str(server),'-m',str(folder/filename),'--alias',m,'--host','127.0.0.1','--port','19882','--parallel','1','-ngl','99','-c','2048','--jinja'],stdout=log,stderr=sp.STDOUT,creationflags=getattr(sp,'CREATE_NO_WINDOW',0))
        try:
            for _ in range(180):
                if proc.poll()!=None:raise RuntimeError('server failed')
                try:
                    if json.load(http.urlopen(url+'/health',timeout=2))['status']=='ok':break
                except Exception:time.sleep(1)
            for phase in (0,1):
                todo=[]
                for k,(t,r,views) in data.items():
                    obs=hist.setdefault(k,{})
                    if phase==0:modes=['letter','yes','short']
                    else:
                        modes=[]
                        
                        if any(not positive(v,obs[v]['answer'],r) for v in ('letter','yes','short')):modes.append('feedback')
                    todo.extend((k,v) for v in modes if v not in obs)
                random.Random(82043+phase).shuffle(todo)
                print(m,phase,len(todo),flush=True)
                for j,(k,v) in enumerate(todo):
                    t,r,views=data[k]
                    p,choices=views[v]
                    if v=='feedback' and k in saved:
                        x=saved[k]
                        assert x['prompt']==p
                    else:
                        req=dict(model=m,messages=[dict(role='user',content=p)],temperature=0,seed=82043,max_tokens=64,grammar='root ::= '+' | '.join(map(json.dumps,choices)),chat_template_kwargs={'enable_thinking':False})
                        reply=json.load(http.urlopen(http.Request(url+'/v1/chat/completions',data=enc(req),headers={'Content-Type':'application/json'}),timeout=90))
                        raw=reply['choices'][0]['message']['content'].strip()
                        x=dict(t,prompt=p,raw=raw,answer=raw if raw in choices else '-',usage=reply['usage'])
                    x=dict(x,source=k[0],variant=v)
                    hist[k][v]=x
                    print(json.dumps(x),file=f,flush=True)
                    if (j+1)%200==0:print(m,j+1,flush=True)
        finally:
            proc.terminate()
            proc.wait()


