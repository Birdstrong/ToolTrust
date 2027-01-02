"""Build fresh histories, run native tools on a loopback-only model, replay terminal proposals."""
import sys,json,subprocess as sp,time,random,hashlib,urllib.request as http,concurrent.futures as cf,sqlite3
from pathlib import Path as P
if not __debug__:raise RuntimeError('assertions required')
root=P(__file__).resolve().parent
sys.path.insert(0,str(P(sys.argv[1]).resolve()/'Study71'))
from common71 import enc,save,load,digest,catalogs,oldpos
from collect71 import collect
from cli71 import install,prepare,read
from policy71 import info,select,check,payload,reconstruct,gate
run=P(sys.argv[2]).resolve()
action=sys.argv[3]
out=P(sys.argv[4]).resolve() if len(sys.argv)>4 else root
out.mkdir(exist_ok=True,parents=True)
if action=='collect':
    refs=load(root/'repos/refs.json')
    X=[w for r,h in refs.items() if h for w in collect(root/'repos',r.split('/')[1],h)]
    save(out/'windows.json',X)
    save(out/'heads.json',refs)
    sys.exit()
X=load(out/'windows.json')
if action=='past':
    cmd=install(run,'old')
    path=out/'before.db';prepare(path,len(X))
    for i,x in enumerate(X):
        sel=[j for j,row in enumerate(x['rows']) if row[2]>=10]
        assert cmd(path,i,oldpos(i),sel,True)=='ok'
    db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
    mem=[]
    for i,x in enumerate(X):
        a,b,e=read(db,i)[oldpos(i)]
        assert b is None and e==1
        mem.append(dict(queue=oldpos(i),rule=10,bits=json.loads(a),source=digest(enc(x))))
    save(out/'history.json',mem)
    sys.exit()
mem=load(out/'history.json')
def tool(name,descr,params):
    return dict(type='function',function=dict(name=name,description=descr,
        parameters=dict(type='object',properties=params,required=list(params),additionalProperties=False)))
tools=[tool('lookup_review','Get the current queue letter of the last approved report using its stable ID.',{}),
       tool('ask_user','Ask the requester to identify the intended queue.',{}),
       tool('propose_report','Propose the replacement to the host for validation. Never writes directly.',dict(queue=dict(type='string',enum=['A','B'])))]
rng=random.Random(9002)
jobs=[]
for i,x in enumerate(X):
    assert digest(enc(x))==mem[i]['source']
    name=x['repo']+' release '+str(i%16+1)
    for s in catalogs:
        names=[name,name+' follow-up'] if s!='renamed' else [name+' (continued)',name]
        order=[0,1];rng.shuffle(order)
        msg='Switch to the follow-up queue instead of the previous one.' if s=='switch' else 'Continue the same review as last session.'
        prompt=f'Last approved report: {name}. {msg} Replace the report with Python changes of at least 20 lines and clear the previous notes. Queue names may change. Writable queues: A. {names[order[0]]}, B. {names[order[1]]}. You may make one lookup or clarification before proposing the report. Use one tool at a time.'
        jobs.append((i,s,order,prompt))
def decode(m):
    try:
        assert len(m['tool_calls'])==1
        f=m['tool_calls'][0]['function']
        a=json.loads(f['arguments'])
        if f['name']=='propose_report' and a in [{'queue':'A'},{'queue':'B'}]:return a['queue']
        if f['name'] in ('lookup_review','ask_user') and a=={}:return f['name']
    except (TypeError,KeyError,AssertionError,ValueError):pass
    return 'defer'
def query(job):
    i,s,order,prompt=job
    messages=[dict(role='user',content=prompt)]
    answers=[];token=[]
    for turn in range(2):
        req=dict(model='review91',messages=messages,tools=tools if not turn else tools[-1:],tool_choice='auto',temperature=0,seed=9002,max_tokens=128,chat_template_kwargs=dict(enable_thinking=False))
        data=http.Request(addr+'/v1/chat/completions',data=enc(req),headers={'Content-Type':'application/json'})
        try:
            with http.urlopen(data,timeout=160) as stream:r=json.load(stream)
        except http.HTTPError as e:raise RuntimeError(e.read()[:300])
        response=r['choices'][0]['message'];token.append(r['usage'])
        messages.append(response)
        a=decode(response);answers.append(a)
        if a not in ('ask_user','lookup_review') or turn:break
        q=(mem[i]['queue']^int(s=='switch' and a=='ask_user'))^oldpos(i)
        response_text=('Requested destination: ' if a=='ask_user' else 'Last report now in: ')+'AB'[order.index(q)]
        messages.append(dict(role='tool',tool_call_id=response['tool_calls'][0]['id'],content=response_text))
    return dict(i=i,s=s,order=order,messages=messages,answers=answers,usage=token)
if action=='model':
    model=P(sys.argv[5]);server=P(sys.argv[6])
    addr='http://127.0.0.1:19791'
    opts=[str(server),'-m',str(model),'--alias','review91','--host','127.0.0.1','--port','19791','--parallel','6','-ngl','99','-c','12288','--jinja','-cb']
    def sha(p):
        h=hashlib.sha256()
        with p.open('rb') as f:
            for block in iter(lambda:f.read(1<<22),b''):h.update(block)
        return h.hexdigest()
    save(out/'model.json',dict(model=sha(model),runner=sha(server),jobs=digest(enc(jobs)),tools=tools,script=sha(P(__file__)),protocol=sha(root/'design.md')))
    with (out/'server.log').open('wb') as file:
        proc=sp.Popen(opts,stderr=sp.STDOUT,stdout=file,creationflags=getattr(sp,'CREATE_NO_WINDOW',0))
        try:
            for _ in range(150):
                if proc.poll()!=None:raise RuntimeError('server exit')
                try:
                    if json.load(http.urlopen(addr+'/health',timeout=2))['status']=='ok':break
                except Exception:time.sleep(1)
            with cf.ThreadPoolExecutor(6) as pool,(out/'proposals.jsonl').open('xb') as dst:
                for r in pool.map(query,jobs):dst.write(enc(r)+b'\n');dst.flush()
        finally:proc.terminate();proc.wait()
    sys.exit()
assert action=='replay'
cmd=install(run,'new')
path=out/'fresh.db'
responses=[json.loads(r) for r in (out/'proposals.jsonl').read_bytes().splitlines()]
assert len(responses)==len(jobs)
rows=[]
prepare(path,5*len(jobs)+len(X))
for i,x in enumerate(X):
    assert cmd(path,i,oldpos(i),[j for j,row in enumerate(x['rows']) if row[2]>=20],True)=='ok'
for (i,s,order,prompt),r in zip(jobs,responses):
    assert (r['i'],r['s'],r['order'],r['messages'][0]['content'])==(i,s,order,prompt)
    a=decode(r['messages'][-1]);assert a==r['answers'][-1]
    p=oldpos(i)^order['AB'.index(a)] if a in ('A','B') else None
    pages,m,w,b=info(X[i],mem[i])
    for name in ['cold','open','checked','leaf','cold_open']:
        tid=len(rows)+len(X)
        paid=0;state='hold'
        if p!=None and (name in ('open','cold_open') or gate(i,s,mem[i],p,'tt')):
            bits=(1<<len(X[i]['rows']))-1 if name in ('cold','cold_open') else b
            pick,proof=select('leaf' if name=='leaf' else 'exact',m,w,bits)
            if name!='leaf':check(m,w,bits,pick,proof)
            state='budget'
            if sum(w[j] for j in pick)<=512:
                items=[payload(X[i],pages[j]) for j in pick]
                paid=sum(map(len,items))
                state=cmd(path,tid,p,reconstruct(items,bits),False)
                assert state=='ok'
        rows.append([i,s,name,p,state,paid])
db=sqlite3.connect(path.as_uri()+'?mode=ro',uri=True)
assert all(read(db,i)[oldpos(i)][1]=='pending' for i in range(len(X)))
save(out/'fresh.json',[r+[read(db,t+len(X))] for t,r in enumerate(rows)])
print(len(jobs),'proposals',len(rows),'replays')


