"""Never write to archived evidence. Run the paper checks and optionally repeat SQLite execution."""
from pathlib import Path as P
import sys,tempfile,zipfile,subprocess,hashlib,argparse,shutil,gzip
d=P(__file__).resolve().parent
base=d.parent
opt=argparse.ArgumentParser()
opt.add_argument('--live',type=P,help='RUN directory with old and new sqlite-utils')
opt.add_argument('--previous',action='store_true',help='also run Studies 88 through 90')
args=opt.parse_args()
if not __debug__:raise ValueError('enable assertions')
def verify(folder):
    for line in (folder/'SHA256SUMS').read_text(encoding='utf-8-sig').splitlines():
        expected,f=line.split('  ',1)
        if hashlib.sha256((folder/f).read_bytes()).hexdigest()!=expected:raise ValueError(f)
def py(*params):subprocess.run([sys.executable,'-B',*params],check=True)
if (base/'SHA256SUMS').exists() and (base/'Review91_CN.md').exists():verify(base)
for n in range(86,92):verify(base/f'Study{n}')
if args.previous:
    for n in (88,89,90):py(base/f'Study{n}'/f'replay{n}.py')
with tempfile.TemporaryDirectory(prefix='tt91-') as t:
    tmp=P(t)
    import shutil
    for sub in base.glob('Study[0-7]*'):
        if sub.is_dir() and int(sub.name[5:7]) <= 75: shutil.copytree(sub,tmp/'core'/sub.name)
    core=tmp/'core'
    py(d/'audit.py',core,tmp/'scores')
    for f in (d/'out').glob('*.csv'):
        if f.read_bytes()!=(tmp/'scores'/f.name).read_bytes():raise ValueError(f)
    print('PASS Study91: task pairing, hashes, proof verification, outcomes and stored reports')
    if args.live:
        run=args.live.resolve()
        for ver in ('old','new'):
            py(d/'cross.py',core,run,ver,tmp/(ver+'.gz'))
            with gzip.open(d/(ver+'.gz'),'rb') as a,gzip.open(tmp/(ver+'.gz'),'rb') as b:assert a.read()==b.read()
        for folder in [d/'q4',d/'q8']:
            dest=tmp/folder.name
            dest.mkdir()
            for f in ('windows.json','proposals.jsonl'):shutil.copyfile(folder/f,dest/f)
            for action in ('past','replay'):py(d/'fresh.py',core,run,action,dest)
            for f in ('history.json','fresh.json'):assert (dest/f).read_bytes()==(folder/f).read_bytes()
        print('PASS fresh writes: both versions and all native proposals match')
