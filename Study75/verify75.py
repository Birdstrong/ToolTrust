"""Execute from a clean unpacked replication bundle. No target binary needed."""
from pathlib import Path as P
import sys,hashlib,json,subprocess as sp,shutil,tempfile,csv,statistics as st
if not __debug__:raise RuntimeError("Enable assertions")
src=P(__file__).resolve().parent
data=src/'results'
def dig(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def csvrows(p):
    with p.open(newline='') as f:return list(csv.DictReader(f))
for line in (src/'manifest.sha256').read_text().splitlines():
    h,n=line.split('  ',1);assert dig(src/n)==h,n
d=data/'qpc'
for file,h in json.loads((d/'lock.json').read_bytes()).items():
    if file=='repair.exe':continue
    p=(data if file.endswith('.in') else d)/file
    assert dig(p)==h,p
with tempfile.TemporaryDirectory() as work:
    t=P(work)
    for file in ('history.json','cohort.json','git_cost.csv','lit_cost.csv','stress_cost.csv'):shutil.copy(data/file,t)
    (t/'qpc').mkdir()
    for file in d.glob('*.csv'):shutil.copy(file,t/'qpc')
    sp.run([sys.executable,'-B',str(src/'audit.py'),str(src.parent)],cwd=t,check=True)
    for name in ['check_git.csv','check_lit.csv']:assert csvrows(t/name)==csvrows(data/name)
    # Independently recompute the primary point estimates on the original timings.
    for k in ['git','lit']:
        a=csvrows(d/(k+'.csv'))
        med={}
        for r in a:
            med.setdefault((r['name'],int(r['mode'])),[]).append(int(r['init_ns'])+int(r['refresh_ns']))
        assert all(len(v)==12 and min(v)>0 for v in med.values())
        names=sorted(set(n for n,j in med))
        base=sum(min(st.median(med[n,j]) for j in [1,2]) for n in names)
        cost=sum(st.median(med[n,3]) for n in names)
        s=next(x for x in csvrows(d/'summary.csv') if (x['group'],x['phase'],x['ref'])==(k,'all','best'))
        assert abs(100*(1-cost/base)-float(s['gain_pct']))<1e-7
        print('Verified',k,len(names),'traces, reduction (%)',s['gain_pct'])
    # Regenerate bootstrap estimates from the archived measurements, using a scratch manifest.
    for k in ['git','lit','stress']:shutil.copy(d/(k+'.csv'),t/(k+'.csv'))
    (t/'lock.json').write_text(json.dumps({f.name:dig(f) for f in t.glob('*.csv')}))
    sp.run([sys.executable,'-B',str(src/'stats.py')],cwd=t,check=True,stdout=sp.DEVNULL)
    for n in ['summary.csv','traces.csv']:
        a=csvrows(t/n);b=csvrows(d/n);assert len(a)==len(b)
        for x,y in zip(a,b):
            for j in x:
                if x[j]!=y[j]:assert abs(float(x[j])-float(y[j]))<1e-6
print('Study75 verified. PASS')

