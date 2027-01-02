import os,json,sys,subprocess as sp,concurrent.futures as cf
from pathlib import Path
d=Path(sys.argv[1]);d.mkdir(exist_ok=True)
repos=['pypa/packaging','agronholm/anyio','python-trio/trio','pallets/markupsafe']
def acquire(r):
    dest=d/r.split('/')[1]
    env=dict(os.environ,GIT_TERMINAL_PROMPT='0')
    if not (dest/'.git').is_dir():
        sp.run(['git','clone','--quiet','--depth=700','--no-checkout','https://github.com/'+r+'.git',str(dest)],timeout=240,check=True,env=env)
    rev=sp.check_output(['git','-C',str(dest),'rev-parse','HEAD']).decode().strip()
    count=int(sp.check_output(['git','-C',str(dest),'rev-list','--count','--first-parent',rev]))
    print(r,rev,count,flush=True)
    return rev if count>=257 else None
def fetch(r):
    try:return acquire(r)
    except (sp.SubprocessError,OSError) as e:
        print(r,type(e).__name__,flush=True);return None
with cf.ThreadPoolExecutor(4) as ex: out=dict(zip(repos,ex.map(fetch,repos)))
(d/'refs.json').write_text(json.dumps(out,indent=2))

