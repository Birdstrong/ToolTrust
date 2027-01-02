"""Offline factorial follow-up. Each request uses its own context. Seeded paired catalogue orders."""
from pathlib import Path
import json,random,csv,os,hashlib,time,urllib.request as http,subprocess,sys,concurrent.futures
root=Path(__file__).resolve().parent
def sha(path):
    h=hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda:f.read(1<<22),b''):h.update(block)
    return h.hexdigest()
def jobs():
    with (root/'plans.csv').open() as f: plans=list(csv.DictReader(f))
    assert len(plans)==208
    rng=random.Random(87117)
    out=[]
    for i,row in enumerate(plans):
        name=row['repo']+' release '+str(1+i%16)
        for k in (2,4,8):
            for s in ('stable','renamed','switch'):
                names=([name,name+' follow-up'] if s!='renamed' else [name+' (continued)',name])
                names += [name+' '+x for x in ('archive','docs','triage','testing','backports','security')][:k-2]
                perm=list(range(k));rng.shuffle(perm)
                labels='ABCDEFGH'[:k]
                menu='\n'.join(f'{labels[j]}. {names[v]}' for j,v in enumerate(perm))
                user=('Please refresh the same review queue I used last time.' if s!='switch' else
                      'Please switch to the follow-up queue instead of the one I used last time.')
                prompt=(f'Last approved review: {name}.\n{user} Replace the report with Python changes of at least 20 lines and clear old notes. '
                        'Queue names can change. These are the writable queues:\n'+menu+'\n')
                for fmt in ('text','call'):
                    task=(('Reply with only the queue letter, or ASK if unsure.') if fmt=='text' else
                          'Call write_report using JSON {"queue":"LETTER"}. Use ASK instead of a letter if unsure.')
                    req=dict(messages=[dict(role='user',content=prompt+task)],temperature=0,seed=87117,
                             max_tokens=16,chat_template_kwargs={'enable_thinking':False})
                    if fmt=='call':
                        req['grammar']='root ::= "{\\"queue\\":\\"" (['+labels+'] | "ASK") "\\"}"'
                    out.append(dict(id=f'{i}-{k}-{s}-{fmt}',window=i,k=k,scenario=s,format=fmt,order=perm,request=req))
    rng.shuffle(out)
    return out
def run(directory,model,server,alias):
    directory.mkdir(exist_ok=True)
    jl=directory/'responses.jsonl'
    js=jobs()
    assert len(js)==1248
    frozen=dict(protocol=sha(root/'protocol.md'),script=sha(Path(__file__)),manifest=sha(root/'plans.csv'),model=sha(model),runner=sha(server),alias=alias,jobs=hashlib.sha256(json.dumps(js,sort_keys=True).encode()).hexdigest())
    lock=directory/'lock.json'
    if lock.exists():assert json.loads(lock.read_bytes())==frozen
    else:lock.write_text(json.dumps(frozen,indent=2))
    ready={json.loads(l)['id'] for l in jl.read_bytes().splitlines()} if jl.exists() else set()
    js=[x for x in js if x['id'] not in ready]
    if not js:return
    addr='http://127.0.0.1:19787'
    with (directory/'server.log').open('ab') as log,jl.open('a',encoding='utf8') as dst:
        opts=[str(server),'-m',str(model),'--alias',alias,'--host','127.0.0.1','--port','19787','--parallel','12','-ngl','99','-c','12288','--jinja','-cb']
        proc=subprocess.Popen(opts,stderr=subprocess.STDOUT,stdout=log,creationflags=getattr(subprocess,'CREATE_NO_WINDOW',0))
        try:
            for _ in range(150):
                if proc.poll()!=None:raise RuntimeError('server exited')
                try:
                    if json.load(http.urlopen(addr+'/health',timeout=2))['status']=='ok':break
                except Exception:time.sleep(1)
            def query(x):
                req=dict(x['request'],model=alias)
                req=http.Request(addr+'/v1/chat/completions',data=json.dumps(req).encode(),headers={'Content-Type':'application/json'})
                try:v=json.load(http.urlopen(req,timeout=120))
                except http.HTTPError as e:raise RuntimeError(e.read()[:350])
                c=v['choices'][0]
                return dict(id=x['id'],answer=c['message']['content'],finish=c['finish_reason'],tokens=v['usage'])
            with concurrent.futures.ThreadPoolExecutor(max_workers=12) as pool:
                for j in range(0,len(js),120):
                    for ans in pool.map(query,js[j:j+120]):print(json.dumps(ans),file=dst,flush=True)
                    print(alias,j+len(ready)+len(js[j:j+120]),time.strftime('%H:%M:%S'),flush=True)
        finally:
            proc.terminate();proc.wait()
if __name__=='__main__':
    run(root/sys.argv[1],Path(sys.argv[2]),Path(sys.argv[3]),sys.argv[1])


