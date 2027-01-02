from pathlib import Path
import subprocess,sys,hashlib
base=Path(__file__).resolve().parent
for line in (base/'SHA256SUMS').read_text().splitlines():
    sha,n=line.split('  ',1)
    assert hashlib.sha256((base/n).read_bytes()).hexdigest()==sha,n
print('Archive checksums OK',flush=True)
for script in ['Study82/audit_probe.py trial82 trial81 checked82','Study83/audit.py trial83 trial82 checked83','Study83/stress.py']:
    subprocess.run([sys.executable,'-B',*script.split()],cwd=base,check=True)
for d,sub in [('checked82','Study82'),('checked83','Study83')]:
    for p in (base/d).glob('*.csv'):
        assert p.read_text()==(base/sub/'results'/p.name).read_text(),p
print('All summaries match.')

