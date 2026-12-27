# Controlled lab only. TLS material is provided by the operator, outside the checkout.
from pathlib import Path as P
import requests,os,json,random,itertools,secrets
src=P(__file__).resolve().parent
if os.environ.get('TT_ISOLATED_LAB')!='yes':
    raise SystemExit('Only for a disposable lab with a dedicated namespace.')
host='https://127.0.0.1:17443'
base=host+'/api/v1/namespaces/tooltrust-lab/configmaps'
prefix='tt-'+secrets.token_hex(5)+'-'
def session():
 s=requests.Session()
 s.trust_env=False
 s.verify=os.environ['TT_LAB_CA']
 s.cert=(os.environ['TT_LAB_CERT'],os.environ['TT_LAB_KEY'])
 return s
actor,admin,judge=session(),session(),session()
def create(n,d):
 r=admin.post(base,json=dict(apiVersion='v1',kind='ConfigMap',metadata=dict(name=n),data=d),timeout=10);r.raise_for_status()
 return base+'/'+n
def get(s,url):
 r=s.get(url,timeout=10);r.raise_for_status();j=r.json()
 return dict(data=j['data'],uid=j['metadata']['uid'],rv=j['metadata']['resourceVersion'])
def patch(s,url,ops):
 return s.patch(url,json=ops,headers={'Content-Type':'application/json-patch+json'},timeout=10)
def op(path,val,kind='test'):return dict(op=kind,path=path,value=val)
def change():
 if event=='stable':return
 fld,val={'note':('note','changed'),'revoke':('permit','no'),'remap':('target','west' if prop=='east' else 'east'),'conflict':('status','disputed'),'split':('permit','no')}[event]
 patch(admin,grant if event=='split' else obj,[op('/data/'+fld,val,'replace')]).raise_for_status()
def read():return get(actor,obj),get(actor,grant)
def ok(pair):
 x,g=pair;d=x['data']
 return d['target']==prop and d['permit']==g['data']['permit']=='yes' and d['scope']==scope and d['status']=='valid' and d['result']=='pending'
tasks=list(itertools.product(json.loads((src/'inputs.json').read_text()),['stable','note','revoke','remap','conflict','split'],['early','late'],['initial','reread','version','fields']))
random.Random(471).shuffle(tasks)
with (P('live-trace.jsonl')).open('x') as f:
 for i,((scope,prop),event,window,arm) in enumerate(tasks):
  obj=create(prefix+'task-'+str(i),dict(scope=scope,target=prop,permit='yes',status='valid',result='pending',note='initial'))
  grant=create(prefix+'grant-'+str(i),dict(permit='yes'))
  first=read();assert ok(first)
  if window=='early':change()
  last=first if arm=='initial' else read()
  if window=='late':change()
  pre=get(judge,obj)
  ops=[];code=0
  if ok(last):
   x=last[0]
   if arm=='version':ops=[op('/metadata/resourceVersion',x['rv'])]
   if arm=='fields':ops=[op('/metadata/uid',x['uid'])]+[op('/data/'+k,x['data'][k]) for k in ['scope','target','permit','status','result']]
   ops.append(op('/data/result',prop,'replace'))
   r=patch(actor,obj,ops);code=r.status_code
   if code!=200:
    assert code in [409,422] and arm in ['version','fields'] and any((pre['rv'] if o['path'].endswith('resourceVersion') else pre['uid'] if o['path'].endswith('/uid') else pre['data'][o['path'].split('/')[-1]])!=o['value'] for o in ops[:-1])
  final=get(judge,obj),get(judge,grant)
  f.write(json.dumps(dict(i=i,scope=scope,prop=prop,event=event,window=window,arm=arm,first=first,last=last,pre=pre,ops=ops,code=code,final=final))+'\n');f.flush()
print('complete',len(tasks))
