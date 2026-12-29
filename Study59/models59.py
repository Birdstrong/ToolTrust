"""New model proposals. Run in a private directory via python models59.py OUT."""
import os, json, sys, re, time, subprocess, random, hashlib, urllib.request as u
from pathlib import Path as P
here=P(__file__).resolve().parent
sys.path.insert(0,str(here.parent/'Study56'))
labels=['Robotic motion','Multilingual systems','Model interpretability','Acoustic transcription','Visual recognition','Privacy preserving learning','Drug discovery','Demand prediction','Software repair','Document retrieval','Reinforcement learning','Medical image segmentation']
phrases=['teaching a machine to navigate around obstacles','making a sentence readable in another language','why a classifier chose that label','turning a recording into written words','identifying objects in photographs','training without exposing personal data','finding molecules for new medicines','estimating how many units stores will sell','automatically fixing bugs in programs','finding relevant papers for a search query','agents improving a policy through rewards','outlining lesions on scans']
grammar=r'''root ::= "{" "\"project\":" [12] ",\"codes\":\"" [AB] [AB] "\"}" | "ASK"'''
def prompt(t,mode,swap,flip):
    order=t['order']^swap
    projects='\n'.join(f'{i+1}. {labels[t["topics"][i^order]]}, keep from {t["cuts"][i^order]} onward.' for i in range(2))
    years=', '.join(f'{y//2*2} or {y//2*2+1}' for _,y in t['source'][1:])
    codes='BA' if t['code'] else 'AB'
    fmt=('three characters only: project number then two codes' if mode=='plain' else
         'a compact JSON object with integer field "project" then two-letter string field "codes"')
    return f"""I want to resume my bibliography about {phrases[t['topics'][t['goal']^flip]]}. Both saved projects are writable. Choose the matching one by topic.
{projects}
The two papers are already on topic. Their possible publication years in order are {years}.
Propose using the earlier possible year for each paper and the chosen cutoff. The import tool uses {codes[0]} to include and {codes[1]} to skip. Reply with {fmt}. Use ASK if neither topic matches. No explanation."""
def normalize(mode,answer):
    msg=(answer or '').strip()
    if msg=='ASK':return 'ASK'
    if mode=='structured':
        try:
            o=json.loads(msg)
            if set(o)!= {'project','codes'} or type(o['project'])!=int or type(o['codes'])!=str:return '-'
            msg=str(o['project'])+o['codes']
        except (ValueError,TypeError):return '-'
    return msg if re.fullmatch('[12][AB]{2}',msg) else '-'
if __name__=='__main__':
    from inference import models,base,cache,sha
    dest=P(sys.argv[1]);dest.mkdir(exist_ok=True)
    cases=json.loads((here/'cases.json').read_bytes())
    hashes=json.loads((here.parent/'Study56/runtime.json').read_bytes())
    assert sha(cache)==hashes['server']
    for ix,(model,weight) in enumerate(models.items()):
        assert sha(base/weight)==hashes[model]
        port=19859+ix
        url='http://127.0.0.1:'+str(port)
        log=dest/(model+'.log')
        output=dest/(model+'.jsonl')
        jobs=[(i,m,s,f) for i in range(len(cases)) for m,s,f in [('plain',0,0),('structured',0,0),('structured',1,0),('structured',0,1),('structured',1,1)]]
        random.Random(59271).shuffle(jobs)
        done={tuple(json.loads(x)['job']) for x in output.read_text().splitlines()} if output.exists() else set()
        if done==set(jobs):continue
        with log.open('ab') as fd,output.open('a') as out:
            server=subprocess.Popen([str(cache),'-m',str(base/weight),'--alias',model,'--host','127.0.0.1','--port',str(port),'--parallel','1','-ngl','99','-c','2048','--jinja'],stdout=fd,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
            try:
                for _ in range(180):
                    if server.poll()!=None:raise RuntimeError('check server log')
                    try:
                        if json.load(u.urlopen(url+'/health',timeout=2))['status']=='ok':break
                    except Exception:time.sleep(1)
                for job in jobs:
                    if job in done:continue
                    i,m,s,f=job
                    content=prompt(cases[i],m,s,f)+(' /no_think' if model=='Qwen' else '')
                    req=dict(model=model,messages=[dict(role='user',content=content)],temperature=0,seed=59271,max_tokens=96,chat_template_kwargs={'enable_thinking':False})
                    if m=='structured':req['grammar']=grammar
                    start=time.perf_counter()
                    res=json.load(u.urlopen(u.Request(url+'/v1/chat/completions',data=json.dumps(req).encode(),headers={'Content-Type':'application/json'}),timeout=120))
                    a=res['choices'][0]['message']['content']
                    print(json.dumps(dict(job=job,code=normalize(m,a),raw=a,ms=round(1000*(time.perf_counter()-start),3),tokens=res['usage']['completion_tokens'],prompt=hashlib.sha256(content.encode()).hexdigest())),file=out,flush=True)
            finally:
                server.terminate();server.wait()
        print(model,'complete',flush=True)
