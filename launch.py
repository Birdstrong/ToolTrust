import sys,hashlib,json,subprocess,os
from pathlib import Path
files=['launch.py','joint.py','chain.py','protocol.md','years.json','placement.json']
with open('lock.json','x') as f:json.dump({p:hashlib.sha256(Path(p).read_bytes()).hexdigest() for p in files},f,indent=2)
os.environ['OPENBLAS_NUM_THREADS']='1'
for j,args in enumerate([['joint.py'],['chain.py','2.2.3'],['chain.py','3.0.0']]):
 with open(str(j)+'.log','x') as out:subprocess.run([sys.executable,'-W','ignore::FutureWarning']+args,stdout=out,check=True)
