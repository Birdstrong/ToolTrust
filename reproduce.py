"""ToolTrust offline reproducibility entry point. Python 3.10+, no network."""
from pathlib import Path
import tempfile, csv, hashlib, os, subprocess, sqlite3, sys, shutil, json, argparse
root=Path(__file__).resolve().parent
parser=argparse.ArgumentParser(description=__doc__)
parser.add_argument('--sessions-only', action='store_true', help='Standard library only')
parser.add_argument('--rerun-joint',action='store_true',help='Also re-execute the bundled-request experiment')
args=parser.parse_args()
if not __debug__ or os.getenv('PYTHONOPTIMIZE'):raise RuntimeError('Run without Python optimization')
if (root/'SHA256SUMS').is_file():
    for line in (root/'SHA256SUMS').read_text().splitlines():
        h,f=line.split('  ',1)
        assert hashlib.sha256((root/f).read_bytes()).hexdigest()==h, f
    print('File hashes verified',flush=True)
def run(file,*argv):
    path=work/file
    print('Running',file,flush=True)
    subprocess.run([sys.executable,'-B',path.name,*argv],cwd=path.parent,check=True,
                   env={**os.environ,'PYTHONUTF8':'1','MPLBACKEND':'Agg','MPLCONFIGDIR':str(work/'mpl')})
def table(path):
    with path.open(newline='') as f:return list(csv.DictReader(f))
def run_all():
    run('Study56/design.py')
    run('Study56/check.py')
    run('analyse57.py')
    if args.sessions_only:return
    for script in ('audit.py','diagnose.py'):
        subprocess.run([sys.executable,'-B',str(root/'Study59'/script)],check=True)
    for script in ('audit60.py','coupled.py','figures60.py'):
        subprocess.run([sys.executable,'-B',str(root/'Study60'/script)],check=True)
    for script in ('audit61.py','figures61.py'):
        subprocess.run([sys.executable,'-B',str(root/'Study61'/script)],check=True)
    subprocess.run([sys.executable,'-B',str(root/'Study63'/'audit63.py')],check=True)
    subprocess.run([sys.executable,'-B',str(root/'Study64'/'audit64.py')],check=True)
    subprocess.run([sys.executable,'-B',str(root/'Study65'/'audit65.py')],check=True)
    subprocess.run([sys.executable,'-B',str(root/'Study66'/'audit66.py')],check=True)
    subprocess.run([sys.executable,'-B',str(root/'Study65'/'figures65.py')],check=True)
    for script in ('audit67.py','figures67.py'):
        subprocess.run([sys.executable,'-B',str(root/'Study67'/script)],check=True)
    for script in ('audit68.py','clusters68.py'):
        subprocess.run([sys.executable,'-B',str(root/'Study68'/script)],check=True)
    subprocess.run([sys.executable,'-B',str(root/'Study69'/'audit69.py')],check=True)
    for script in ('pairs69.py','audit.py'):
        subprocess.run([sys.executable,'-B',str(root/'Study69B'/script)],check=True)
    for script in ('verify70.py','tables70.py'):
        subprocess.run([sys.executable,'-B',str(root/'Study70'/script)],check=True)
    for script in ('audit71.py','diagnose71.py','bounds71.py','risk71.py'):
        subprocess.run([sys.executable,'-B',str(root/'Study71'/script)],check=True)
    run('Supplement/confirmation/compare.py')
    run('Supplement/check.py')
    run('Replay/run_placement.py')
    pct={(r['tool'],r['pair'],r['method'],r['revoked']):r for r in table(work/'Replay/recomputed.csv') if r['fault']=='clean' and r['budget']=='1'}
    for r in table(root/'Replay/local.csv'):
        check=pct[r['tool'],r['pair'],r['method'],r['revoked']]
        assert all(v==check[k] for k,v in r.items() if k!='ns')
    print('Reproduced 2880 placement and revocation results')
    run('Replay/verify.py')
    run('Replay/components.py')
    assert table(work/'Replay/components.csv')==table(root/'Replay/components.csv')
    run('Replay/access51.py')
    run('Replay/coverage.py')
    run('Supplement/transfer_control/check.py')
    run('Records/verify.py')
    assert table(work/'Records/recomputed.csv')==table(root/'Records/summary.csv')
    run('Trial/guard.py')
    assert table(work/'Trial/recomputed.csv')==table(work/'Trial/guard.csv')
    earlier=table(work/'Trial/outcomes.csv')
    for arm,n in [('direct',88),('joint',132),('cachegreedy',132)]:
        assert sum(int(r['exact']) for r in earlier if r['arm']==arm)==n
    print('Earlier session replay totals and transaction guard verified',flush=True)
    for script in ('cross.py','risk72.py'):
        subprocess.run([sys.executable,'-B',str(root/'Study72'/script)],check=True)
    for script in ('check73.py','figures73.py'):
        subprocess.run([sys.executable,'-B',str(root/'Study73'/script)],check=True)
    if args.rerun_joint:
        (work/'joint.csv').unlink()
        run('joint.py')
        def outcomes(path):
            return [{k:v for k,v in r.items() if k!='us'} for r in table(path)]
        assert outcomes(work/'joint.csv')==outcomes(root/'joint.csv')
    with sqlite3.connect(work/'chain.db') as db:
        db.execute('create table reports(id text,y integer,n integer,primary key(id,y))')
        db.executemany('insert into reports values(?,?,?)',json.loads((work/'reports.json').read_bytes()))
    db.close()
    run('verify52.py')
    (work/'output/figures').mkdir(parents=True)
    run('plot52.py')
    run('Study56/plot56.py')
    run('Replay/method51.py')
    run('Replay/retail_plot.py')
    run('Replay/compatibility_plot.py')
    out=root/'output'
    shutil.copytree(work/'Replay/output',out,dirs_exist_ok=True)
    for stem in ['example','pmresult']:
        for ext in ('.svg','.png','.pdf'):
            shutil.copyfile(out/(stem+ext),out/'figures'/(stem+ext))
    shutil.copytree(work/'output',out,dirs_exist_ok=True)
    print('Regenerated tables and figures in output/',flush=True)
with tempfile.TemporaryDirectory(prefix='tt_replay_') as tmp:
    work=Path(tmp)
    for sub in ('Replay','Study56','Trial','Records','Supplement'):
        shutil.copytree(root/sub,work/sub,ignore=shutil.ignore_patterns('__pycache__','output','*.db','*.log'))
    for p in root.iterdir():
        if p.is_file() and p.suffix in {'.py','.csv','.md','.json'}:shutil.copyfile(p,work/p.name)
    run_all()
print('PASS')


