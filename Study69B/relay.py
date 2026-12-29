"""Constrained, synthetic messages only. Supply relay credential via stdin."""
import json,sys,urllib.request as u,urllib.error,os,concurrent.futures as cf,threading,time,hashlib
from pathlib import Path
def chat(api,secret,path,payload=None):
    h={'Authorization':'Bearer '+secret,'Content-Type':'application/json'}
    request=u.Request(api+path,headers=h,data=json.dumps(payload).encode() if payload else None)
    class NoRedirect(u.HTTPRedirectHandler):
        def redirect_request(self,*args):return None
    with u.build_opener(NoRedirect).open(request,timeout=65) as r:return json.load(r)
def run():
    secret=sys.stdin.readline().strip()
    api=os.environ.get('TT_RELAY_URL','').rstrip('/')
    if not api.startswith('https://') or not secret: raise ValueError('URL or credential missing')
    if len(sys.argv)==1:
        try:
            models=chat(api,secret,'/models')['data']
            print([m['id'] for m in models if any(x in m['id'].lower() for x in ['deepseek','kimi'])][:60])
        except urllib.error.HTTPError as e:print('HTTP',e.code)
        return
    from design69 import prompts, providers, freeze
    d=Path(sys.argv[1])
    assert freeze()==json.loads((d/'fixed.json').read_bytes())
    def ask(t):
        model,i,stage,content=t
        q=dict(model=model,messages=[dict(role='user',content=content)],temperature=0,max_tokens=1024,stream=False,thinking={'type':'disabled'})
        info=dict(model=model,i=i,stage=stage,hash=hashlib.sha256(content.encode()).hexdigest(),reply='-',served='',tokens=0)
        try:
            response=chat(api,secret,'/chat/completions',q)
            raw=(response['choices'][0]['message']['content'] or '').strip()
            info.update(served=response.get('model',''),tokens=response.get('usage',{}).get('total_tokens',0),
                        reply=raw if raw in ['A','B','ASK'] else '-',status='ok' if raw else 'empty')
        except urllib.error.HTTPError as e:info['status']=str(e.code)
        except Exception as e:info['status']=type(e).__name__
        return info
    phase=sys.argv[2]
    jobs=prompts(phase)
    if phase=='current':
        verified=json.loads((d/'history.json').read_bytes())
        jobs=[j for j in jobs if verified[j[1]]['valid']]
    with (d/(phase+'.jsonl')).open('x') as f,cf.ThreadPoolExecutor(max_workers=4) as pool:
        for model in providers:
            tests=[t for t in jobs if t[0]==model]
            for j in range(0,len(tests),8):
                rows=list(pool.map(ask,tests[j:j+8]))
                for r in rows:print(json.dumps(r),file=f,flush=True)
                print(model,j+len(rows),[r['status'] for r in rows],flush=True)
                if all(r['status'] not in ('ok','empty') for r in rows):break
if __name__=='__main__':run()
