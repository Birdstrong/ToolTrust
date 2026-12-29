from policy66 import *
from history66 import obj,get
from collect66 import read
def txn(r,cmd,check=True):return git(r,'update-ref','--stdin',raw=('\n'.join(cmd)+'\n').encode(),ok=check)
def blobs(r,things):
 # Use a single hash-object invocation per window to avoid per-item launch time.
 folder=r.parent/'temp66';folder.mkdir(exist_ok=True)
 paths=[]
 for i,e in enumerate(things):
    p=folder/('object'+str(i))
    p.write_bytes(json.dumps(e,sort_keys=True).encode());paths.append(str(p.absolute()))
 return git(r,'hash-object','-w','--stdin-paths',raw=('\n'.join(paths)+'\n').encode()).decode().split()
def sessions(d):
 r=d/'vault.git'
 win,roll,prop=index(d)
 for name in repos:
    hist=get(r,'refs/trust/history/'+name)
    assert hist['policy']==dict(project=name,extension='.py',minimum=10,revision=1)
    assert hist['selected']==result(win[name,16]['rows'])
    # Separate completed predecessor sessions, one reusable classification per previous window.
    refs=blobs(r,[dict(selected=result(win[name,j]['rows']),span=win[name,j]['span'],project=name,cut=10) for j in range(1,17)])
    txn(r,[f'create refs/history/{name}/{j+1} {x}' for j,x in enumerate(refs)])
def execute(d):
 r=d/'vault.git';w,z,prop=index(d);log=[]
 good=obj(r,'current');bad=obj(r,'revoked')
 for t in tasks():
    n=t['repo'];j=t['window'];u=t['id']
    prev=get(r,f'refs/history/{n}/{j+1}')
    assert prev['span']==w[n,j+1]['span'] and prev['cut']==10 and prev['project']==n
    history='refs/trust/history/'+n
    policy=get(r,history)['policy']
    assert policy['minimum']==10 and policy['extension']=='.py' and policy['revision']==1 and policy['project']==n
    old=git(r,'rev-parse',history).decode().strip()
    todo=[];group=[]
    for mode,arm,record in derive(t,w,z,prev['selected']):
        x=(w if mode=='new' else z)[n,j]
        if j==0 and arm=='exact':
            sides,pages,_=problem([q[:2] for q in x['rows']])
            for m in record['plan']:
                axis,k=divmod(m,len(pages)//2);k=sides[axis][k]
                reply,_=read(d/'repos'/n,k+'^..'+k,'numstat') if axis==0 else read(d/'repos'/n,x['span'],'numstat',(':(literal)'+k,))
                assert reply=={tuple(x['rows'][i][:2]):x['rows'][i][2] for i in pages[m]}
        for src in roles(mode,arm):
            p=decide(t,record,prop[2*u]['proposal'],src)
            ref=cname(t,mode,arm,src)
            if p!=None:todo.append((ref,receipt(x,t,t['cards'][p],record['selection'])))
            group.append(dict(id=u,mode=mode,arm=arm,src=src,p=p,**record))
    ticket=f'refs/epoch/t{u}';grant=f'refs/grant/t{u}'
    sid=obj(r,[w[n,j]['span'],z[n,j]['span'],t['cards']])
    txn(r,[f'create {ticket} {sid}',f'create {grant} {good}'])
    ids=blobs(r,[e for k,e in todo])
    checks=[f'verify {history} {old}',f'verify {ticket} {sid}',f'verify {grant} {good}']
    txn(r,checks+[f'create {k} {oid}' for (k,_),oid in zip(todo,ids)])
    txn(r,[f'update {grant} {bad} {good}'])
    err=txn(r,checks+[f'create refs/stale/t{u} {ids[-1]}'],False)
    assert err.returncode and grant.encode() in err.stderr,err.stderr
    log.extend(group)
    print(u,'stored',len(todo),flush=True)
 save(d/'ledger.json',log)
if __name__=='__main__':
 d=P(sys.argv[1]);(sessions if sys.argv[2]=='seed' else execute)(d)

