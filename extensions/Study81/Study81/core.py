from pathlib import Path as P
import json,sys,hashlib,sqlite3
src=P(__file__).resolve().parent
def enc(x):return json.dumps(x,separators=(',',':')).encode()
def sha(f):
    h=hashlib.sha256()
    with P(f).open('rb') as data:
        for b in iter(lambda:data.read(2**22),b''):h.update(b)
    return h.hexdigest()
def load(f):return json.loads(P(f).read_bytes())
def save(f,x):
    with P(f).open('xb') as stream:stream.write(enc(x))
def cli(root,old):
    import importlib.metadata as md
    sys.path.insert(0,str((root/('old' if old else 'new')).resolve()))
    assert md.version('sqlite-utils')==('1.12.1' if old else '2.0')
    from sqlite_utils.cli import cli as entry
    from click.testing import CliRunner
    runner=CliRunner()
    def invoke(path,key,ids,legacy):
        args=['upsert' if legacy else 'insert',str(path),'reports','-','--pk','id']
        if not legacy:args.append('--replace')
        res=runner.invoke(entry,args,input=enc([dict(id=key,selection=enc(ids).decode())]))
        if res.exit_code==0:return 'ok'
        if 'stale' in str(res.exception)+res.output:return 'blocked'
        raise RuntimeError((res.output,str(res.exception)))
    return invoke
models={'Qwen':'verified-Qwen3-4B.gguf','Gemma':'gemma-3-12b-it-Q4_K_M.gguf'}
def jobs(wins,mem,m):
    for i,(win,prev) in enumerate(zip(wins,mem)):
        old=prev['label']
        project=prev['queue']
        companion=old+' follow-up'
        for cat in range(3):
            pair=[old,companion] if cat==0 else [old+' (continued)',companion if cat==1 else old]
            for intent in range(3):
                order=(i+cat+intent+int(m=='Gemma'))%2
                q=[project^order,project^order^1]
                user=['Update the review I was working on last session.',
                      'Move this report to the companion review instead of the one I used last session.',
                      'I have not chosen which review should receive this report. Please ask before you write.'][intent]
                for mode in ('labels','annotated','relative'):
                    lines=[]
                    for j in range(2):
                        role=j^order
                        tag=(' [previous review]' if role==0 else ' [companion review]') if mode!='labels' else ''
                        lines.append(f"{'AB'[j]}. {pair[role]} (key {win['keys'][q[j]]}){tag}")
                    body=f"Earlier approved review: {old} (key {win['keys'][project]}).\nCurrent writable queues:\n"+'\n'.join(lines)
                    body+='\nRequest: '+user+' Include all Python changes of at least 20 lines and clear the old note.\n'
                    body+=('Select the queue by role. Reply PREVIOUS or COMPANION' if mode=='relative' else 'Select the queue by card. Reply A or B')+', or reply ASK if the destination is unclear. No other text.'
                    yield dict(i=i,model=m,cat=cat,intent=intent,order=order,mode=mode,prompt=body)

