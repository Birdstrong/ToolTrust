from pathlib import Path as P
import sys,json,hashlib,subprocess as sp,os,time,random,urllib.request as web
here=P(__file__).resolve().parent
root=here.parent
sys.path.insert(0,str(root/'Study71'))
from cli71 import prepare,install,read,sqlite3
from common71 import refs,oldpos,load,save,enc,digest
def scope(i,t,j):
    a=12+2*t
    return (0,a//4,a//2)[j],(a//2,3*a//4,a)[j]
def case(i,t,j):return ('same','rename','switch')[(t+j)%3]
def instruction(i,t,j):
    key='follow-up' if case(i,t,j)=='switch' else 'same'
    return key
def ask(i,t,j,w):
    q=oldpos(i)
    prev=f"{w['repo']} review {w['window']+17}"
    cards=[prev,prev+' follow-up']
    if case(i,t,j)=='rename':cards=[prev+' (continued)',prev]
    if q:cards.reverse()
    a,b=scope(i,t,j)
    req='Switch to the follow-up queue instead of the original.' if instruction(i,t,j)=='follow-up' else 'Continue in the same queue as last session.'
    return (f'Previous approved queue: {prev}. {req} Report changes for commits {a+1} to {b} with at least {(20,15,25)[t]} lines of churn. Replace the selection and clear old notes. Writable queues: A. {cards[0]} B. {cards[1]}. Names may change. Reply A or B only, or ASK if unsure.')
def git(d):
    result=[]
    for name,rev in refs.items():
        if not rev:continue
        data=sp.check_output(['git','-C',str(d/name),'log','--first-parent','--diff-merges=first-parent','--no-renames','--no-ext-diff','--no-textconv','--format=%x1e%H','--numstat','-z','--skip=256','-n','128',rev,'--'])
        entries=[]
        for block in data.split(b'\x1e')[1:]:
            files=[]
            for line in block[40:].strip(b'\0\n').split(b'\0'):
                if not line:continue
                a,b,path=line.split(b'\t',2)
                if path.endswith(b'.py') and a!=b'-':files.append([digest(path)[:16],int(a)+int(b)])
            entries.append((block[:40].decode(),files))
        assert len(entries)==128
        for j in range(8):
            chunk=entries[j*16:j*16+16]
            result.append(dict(repo=name,window=j,commits=[k for k,l in chunk],rows=[[c,p,x] for c,(k,l) in enumerate(chunk) for p,x in l][:64]))
    assert len(result)==104
    ids={v for w in result for v in w['commits']}
    assert len(ids)==1664 and ids.isdisjoint(v for w in load(root/'Study71/input.json') for v in w['commits'])
    return result
def past(data,env):
    db=P('history.db')
    prepare(db,len(data));cmd=install(env,'old')
    out=[]
    for i,w in enumerate(data):
        sel=[k for k,(c,p,x) in enumerate(w['rows']) if c<12 and x>=10]
        assert cmd(db,i,oldpos(i),sel,True)=='ok'
    with sqlite3.connect(db) as conn:
        for i,w in enumerate(data):
            a,b,_=read(conn,i)[oldpos(i)]
            assert b==None and json.loads(a)==[k for k,(c,p,x) in enumerate(w['rows']) if c<12 and x>=10]
            out.append(dict(queue=oldpos(i),selected=json.loads(a),scope=digest(enc(w['commits'][:12]))))
    save(P('mem.json'),out)
def inference(data):
    sys.path.insert(0,str(root/'Study56'))
    from inference import models,base,cache,sha
    sig=load(root/'Study56/runtime.json')
    assert sha(cache)==sig['server']
    for z,m in enumerate(('Qwen','Gemma')):
        assert sha(base/models[m])==sig[m]
        url='http://127.0.0.1:19774'
        jobs=[(i,t,j) for i in range(len(data)) if i%2==z for t in range(3) for j in range(3)]
        random.Random(74019).shuffle(jobs)
        with open(m+'.log','ab') as log, open(m+'.jsonl','x') as f:
            proc=sp.Popen([str(cache),'-m',str(base/models[m]),'--alias',m,'--host','127.0.0.1','--port','19774','--parallel','1','-ngl','99','-c','2048','--jinja'],stdout=log,stderr=sp.STDOUT,creationflags=getattr(sp,'CREATE_NO_WINDOW',0))
            try:
                for _ in range(180):
                    if proc.poll()!=None:raise RuntimeError('server exited')
                    try:
                        if json.load(web.urlopen(url+'/health',timeout=2))['status']=='ok':break
                    except Exception:time.sleep(1)
                for i,t,j in jobs:
                    text=ask(i,t,j,data[i])
                    body=dict(model=m,messages=[dict(role='user',content=text)],temperature=0,seed=74019,max_tokens=64,grammar='root ::= "A" | "B" | "ASK"',chat_template_kwargs={'enable_thinking':False})
                    x=json.load(web.urlopen(web.Request(url+'/v1/chat/completions',data=enc(body),headers={'Content-Type':'application/json'}),timeout=90))
                    a=x['choices'][0]['message']['content'].strip()
                    print(json.dumps(dict(i=i,t=t,j=j,model=m,prompt=text,answer=a,usage=x['usage'].get('total_tokens'))),file=f,flush=True)
            finally:proc.terminate();proc.wait()
        print(m,'complete',flush=True)
if __name__=='__main__':
    assert __debug__
    env=P(sys.argv[1])
    if sys.argv[2]=='start':
        save(P('design.json'),{p.name:digest(p.read_bytes()) for p in [here/'protocol.md',here/'collect74.py',root/'Study71/refs.json',root/'Study56/runtime.json']})
        data=git(env/'repos');save(P('git.json'),data);past(data,env)
        print('history complete',flush=True)
    else:data=load(P('git.json'))
    inference(data)
