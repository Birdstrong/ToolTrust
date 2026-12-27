import json,hashlib,subprocess,time,random,sys,urllib.request as u
from pathlib import Path as P
import os
base=P(os.environ['TT_MODEL_DIR'])
cache=P(os.environ['TT_LLAMA_SERVER'])
models={'Qwen':'verified-Qwen3-4B.gguf','Gemma':'gemma-3-12b-it-Q4_K_M.gguf','Llama':'Llama-3.1-8B-Instruct-Q4_K_M.gguf'}
intent=['how autonomous machines find their way around obstacles','converting text from one language into another','explaining why a classifier made a particular prediction','turning recorded voices into written transcripts','locating and labeling things in photographs','preventing personal data from being disclosed','finding promising new molecules for medicines','predicting future sales volumes']
def prompt(t,cards,sw,flip):
 goal=t['goal']^flip; order=t['order']^sw
 records='\n'.join(f'{i+1}. {cards[i^order][0]}: keep publications from {cards[i^order][1]} onward.' for i in range(2))
 articles='\n'.join(f'Paper {i+1}: year {y//2*2} or {y//2*2+1}' for i,(_,_,y) in enumerate(t['pair']))
 codes='AB' if not t['bind'] else 'BA'
 return f"""Continue my saved bibliography about {intent[t['topics'][goal]]}. Use the cutoff of the matching project. The articles are already on topic.
Saved projects:
{records}
New articles:
{articles}
Today's import tool uses {codes[0]} to include and {codes[1]} to skip. If either year is uncertain, base your proposal on the earlier possible year. Reply with exactly three characters: the matching project number followed by a capital letter for each paper in order. If no project matches, reply ASK. No explanation."""
def sha(p):
 h=hashlib.sha256()
 with open(p,'rb') as f:
    for b in iter(lambda:f.read(2**22),b''):h.update(b)
 return h.hexdigest()
if __name__=='__main__':
 tasks=json.loads(P('tasks.json').read_bytes());cards=json.loads(P('cards.json').read_bytes())
 expected=json.loads(P('runtime.json').read_bytes())
 for name,file in [('server',cache)]+[(m,base/f) for m,f in models.items()]:
    if sha(file)!=expected[name]:raise RuntimeError('binary hash mismatch: '+name)
 for ix,(model,file) in enumerate(models.items()):
    ids=list(range(len(tasks)*4));random.Random(56127).shuffle(ids)
    path=P(model+'.jsonl')
    done={json.loads(x)['id'] for x in path.read_text().splitlines()} if path.exists() else set()
    if len(done)==len(ids):continue
    port=18656+ix;url='http://127.0.0.1:'+str(port)
    with open(model+'.log','ab') as log,open(path,'a',encoding='ascii') as f:
        proc=subprocess.Popen([str(cache),'-m',str(base/file),'--alias',model,'--host','127.0.0.1','--port',str(port),'--parallel','1','-ngl','99','-c','2048','--jinja'],stdout=log,stderr=subprocess.STDOUT,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            for _ in range(180):
                if proc.poll()!=None:raise RuntimeError('server failed '+model)
                try:
                    if json.load(u.urlopen(url+'/health',timeout=2))['status']=='ok':break
                except Exception:time.sleep(1)
            for k in ids:
                if k in done:continue
                i=k//4;msg=prompt(tasks[i],cards[i],(k//2)%2,k%2)
                if model=='Qwen':msg+=' /no_think'
                req=dict(model=model,messages=[dict(role='user',content=msg)],temperature=0,max_tokens=32,seed=56127,chat_template_kwargs={'enable_thinking':False})
                start=time.perf_counter()
                res=json.load(u.urlopen(u.Request(url+'/v1/chat/completions',data=json.dumps(req).encode(),headers={'Content-Type':'application/json'}),timeout=120))
                ms=(time.perf_counter()-start)*1000
                print(json.dumps(dict(id=k,prompt=msg,response=res['choices'][0]['message']['content'],usage=res['usage'],ms=ms)),file=f,flush=True)
        finally:
            proc.terminate();proc.wait()
    print(model,'finished',flush=True)
