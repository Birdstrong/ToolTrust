"""Isolated Git ref transactions. The grant ref is an application fixture, not GitLab authorization."""
from pathlib import Path as P
from tempfile import TemporaryDirectory
import os,subprocess,json,time,itertools,sys,hashlib
def exercise(folder):
    env={k:v for k,v in os.environ.items() if not k.startswith('GIT_')}
    env.update(GIT_CONFIG_NOSYSTEM='1',GIT_CONFIG_GLOBAL=os.devnull,LANG='C',HOME=str(folder))
    def git(*argv,data='',check=True):
        return subprocess.run(['git',*argv],cwd=folder,input=data.encode(),env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=check)
    version=git('version').stdout.decode().strip()
    git('init','--bare','--template=')
    def blob(value):return git('hash-object','-w','--stdin',data=value).stdout.decode().strip()
    def state(ref):return git('rev-parse',ref).stdout.decode().strip()
    # Probe an explicit transaction in a disposable repo. Missing support must not drop conditions.
    probe=git('update-ref','--stdin',data='start\nprepare\ncommit\n',check=False)
    explicit=probe.returncode==0
    rows=[]
    for scope in range(4):
        route='refs/tt/route'+str(scope)
        auth='refs/tt/grant'+str(scope)
        schema='refs/tt/schema'+str(scope)
        baseline=blob('route-'+str(scope));allow=blob('valid-'+str(scope))
        old=blob('old mapping');new=blob('new mapping')
        denied=blob('revoked');changed=blob('another route');write=blob('route through new binding')
        for event,arm in itertools.product(('stable','target','revoke','schema','unrelated'),('target','manual','contract')):
            for ref,v in ((route,baseline),(auth,allow),(schema,old)):git('update-ref',ref,v)
            # Observed new schema and retained requested destination.
            git('update-ref',schema,new,old)
            read={r:state(r) for r in (route,auth,schema)}
            if event=='target':git('update-ref',route,changed)
            if event=='revoke':git('update-ref',auth,denied)
            if event=='schema':git('update-ref',schema,old)
            if event=='unrelated':git('update-ref','refs/tt/note',blob(arm+str(scope)))
            deps=[] if arm=='target' else [auth,schema] if arm=='manual' else [r for r in read if r!=route]
            payload=''.join('verify '+r+' '+read[r]+'\n' for r in deps)+f'update {route} {write} {read[route]}\n'
            if explicit:payload='start\n'+payload+'prepare\ncommit\n'
            start=time.perf_counter_ns()
            result=git('update-ref','--stdin',data=payload,check=False)
            us=(time.perf_counter_ns()-start)//1000
            after=state(route); wrote=after==write
            assert wrote==(result.returncode==0)
            assert after==(write if wrote else changed if event=='target' else baseline)
            rows.append([scope,event,arm,wrote,us,hashlib.sha256(payload.encode()).hexdigest()])
    return dict(version=version,explicit=explicit,rows=rows)
if __name__=='__main__':
    with TemporaryDirectory() as d:data=exercise(P(d))
    with open(sys.argv[1],'x') as f:json.dump(data,f)
    print(data['version'],data['explicit'],len(data['rows']))
