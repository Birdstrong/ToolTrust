"""Replay Table 6A in a clean temporary workspace without changing any records."""
from pathlib import Path
import argparse,hashlib,zipfile,tempfile,subprocess,sys
study=Path(__file__).resolve().parent
base=study.parent
def match(a,b):
    if a!=b:raise ValueError(f'Mismatch: {a} {b}')
def check(root):
    for line in (root/'SHA256SUMS').read_text(encoding='utf-8-sig').splitlines():
        h,f=line.split('  ',1)
        match(hashlib.sha256((root/f).read_bytes()).hexdigest(),h)
def call(script,*args):
    subprocess.run([sys.executable,'-B',study/script,*args],check=True)
def check_tables(out):
    for f in ('arms.csv','effects.csv','mixture.csv'):
        if (out/f).read_bytes()!=(study/'out'/f).read_bytes():
            raise ValueError(f+' differs')
parser=argparse.ArgumentParser()
parser.add_argument('--live',type=Path,help='Path with sqlite-utils 2.0 installed in its new/ subdirectory')
opt=parser.parse_args()
if (base/'SHA256SUMS').exists() and (base/'Review89_CN.md').exists():check(base)
for i in range(86,90):check(base/f'Study{i}')
with tempfile.TemporaryDirectory(prefix='review89-') as tmp:
    wd=Path(tmp)
    import shutil
    for sub in base.glob('Study[0-7]*'):
        if sub.is_dir() and int(sub.name[5:7]) <= 75: shutil.copytree(sub,wd/'core'/sub.name)
    call('audit89.py',wd/'core',study/'raw',wd/'tables')
    check_tables(wd/'tables')
    print('PASS: archived database, earlier controls and all three analysis files.',flush=True)
    if opt.live:
        call('run89.py',wd/'core',opt.live.resolve(),wd/'live')
        if (wd/'live/trials.csv').read_bytes()!=(study/'raw/trials.csv').read_bytes():
            raise ValueError('Trial log differs')
        call('audit89.py',wd/'core',wd/'live',wd/'again')
        check_tables(wd/'again')
        print('PASS: fresh sqlite-utils writes, identical trial log and audited tables.')

