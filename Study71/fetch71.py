"""No checkout. Skip unavailable mirrors, never screen by policy performance."""
import os,sys,subprocess as sp,concurrent.futures as cf,json
from pathlib import Path as P
names=['rich','httpx','pydantic','scrapy','jinja','tqdm','black','celery','sphinx','urllib3','pillow','bottle','attrs','werkzeug','typer','setuptools']
def fetch(n):
    env=dict(os.environ,GIT_TERMINAL_PROMPT='0')
    try:
        if not (P(n)/'.git').is_dir():
            sp.run(['git','clone','--depth=400','--quiet','--no-checkout','https://gitee.com/mirrors/'+n+'.git',n],check=True,timeout=145,env=env)
        rev=sp.check_output(['git','-C',n,'rev-parse','HEAD']).decode().strip()
        print(n,rev,flush=True)
        return rev
    except (sp.SubprocessError,OSError) as e:
        print(n,type(e).__name__,flush=True)
if __name__=='__main__':
    d=P(sys.argv[1])/'repos'
    d.mkdir(exist_ok=True)
    os.chdir(d)
    with cf.ThreadPoolExecutor(3) as ex: out=dict(zip(names,ex.map(fetch,names)))
    with open('refs.json','x') as f:json.dump(out,f,indent=2)

