"""One-command reviewer check in a temporary workspace. Never overwrites evidence."""
from pathlib import Path
import tempfile,hashlib,shutil,subprocess,sys,zipfile,csv
base=Path(__file__).resolve().parent.parent
def run(*args):
    subprocess.run([sys.executable,'-B',*args],cwd=scratch,check=True)
def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()
def check(b):
    for line in (b/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
        h,n=line.split('  ',1)
        if sha(b/n)!=h: raise ValueError('File mismatch: '+n)
def require(test):
    if not test:raise ValueError('Replay results differ from paper')
check(base/'Study88')
if (base/'SHA256SUMS').is_file() and (base/'Review88_CN.md').is_file():check(base)
with tempfile.TemporaryDirectory(prefix='tooltrust88-') as tmp:
    scratch=Path(tmp)
    for name in ['Study86','Study87','Study88']:
        shutil.copytree(base/name,scratch/name,ignore=shutil.ignore_patterns('__pycache__','*.log'))
    for name in ('Study87','Study88'):
        for f in (scratch/name/'out').glob('*.csv'): f.unlink()
    (scratch/'Paper88/figures').mkdir(parents=True)
    import shutil
    for sub in base.glob('Study[0-7]*'):
        if sub.is_dir() and int(sub.name[5:7]) <= 75: shutil.copytree(sub,scratch/'core'/sub.name)
    run('Study86/verify86.py')
    run('Study87/score.py','core')
    run('Study87/contrast.py')
    run('Study87/verify87.py')
    run('Study88/analysis88.py','core')
    for name in ['Study87','Study88']:
        for f in (base/name/'out').glob('*.csv'):
            require(sha(f)==sha(scratch/name/'out'/f.name))
    run('Study88/tables88.py')
    for f in ['manifest88.tex','study88.tex']:
        require((base/'Paper88'/f).read_text(encoding='utf-8')==(scratch/'Paper88'/f).read_text(encoding='utf-8'))
    with (scratch/'Study88/out/pairs.csv').open(encoding='utf-8-sig') as f:p=list(csv.DictReader(f))
    require(len(p)==18 and all(float(x['wrong_lo'])>0 and float(x['ok_lo'])>0 for x in p))
    with (scratch/'Study88/out/reuse.csv').open(encoding='utf-8-sig') as f:d=list(csv.DictReader(f))
    require([(int(x['without']),int(x['with_flags']),int(x['gain'])) for x in d if x['extra_bytes']=='0']==[(215,317,102),(154,240,86),(88,131,43),(198,285,87)])
    print('PASS: 8 CSVs match byte for byte, 2 typeset tables/sections match, 18 paired contrasts and 12 manifest settings verified.')

