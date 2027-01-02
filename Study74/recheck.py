from pathlib import Path as P
import hashlib,sys,tempfile,subprocess,shutil
if not __debug__:raise RuntimeError('Run with assertions enabled')
b=P(__file__).resolve().parent
for line in (b/'manifest.sha256').read_text().splitlines():
 h,f=line.split('  ',1)
 assert hashlib.sha256((b/f).read_bytes()).hexdigest()==h,f
with tempfile.TemporaryDirectory() as d:
 t=P(d)
 for f in (b/'data').iterdir():
    if f.suffix!='.csv':shutil.copyfile(f,t/f.name)
 for script in ['analysis74','faults','verify74']:
    subprocess.run([sys.executable,'-B',str(b/(script+'.py'))],cwd=t,check=True)
 for f in (b/'data').glob('*.csv'):
    assert f.read_bytes()==(t/f.name).read_bytes(),f
print('All study 74 CSV outputs match. PASS')
