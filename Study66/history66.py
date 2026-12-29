from common66 import *
def obj(path,data):
 return git(path,'hash-object','-w','--stdin',raw=json.dumps(data,sort_keys=True).encode()).decode().strip()
def get(path,key):return json.loads(git(path,'cat-file','blob',key))
def start(d):
 r=d/'vault.git'
 sp.run(['git','init','--bare','-q',str(r)],check=True)
 for name in repos:
    m=load(d/(name+'16.json'))
    policy=dict(project=name,extension='.py',minimum=10,revision=1)
    ref='refs/trust/history/'+name
    oid=obj(r,dict(policy=policy,snapshot=m['span'],selected=result(m['rows'])))
    git(r,'update-ref',ref,oid,'0'*40)
    assert get(r,ref)['selected']==result(m['rows'])
if __name__=='__main__':start(P(sys.argv[1]))
