"""Offline audit. Run without -O. See README.md for a from-source replay."""
from pathlib import Path
from collections import Counter
import csv,hashlib,json
base=Path(__file__).resolve().parent
if not __debug__:raise SystemExit('Remove -O')
def read(n):
    with (base/'out'/(n+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
for line in (base/'SHA256SUMS').read_text('utf-8').splitlines():
    h,file=line.split('  ',1)
    assert hashlib.sha256((base/file).read_bytes()).hexdigest()==h,file
obs=read('events')
assert len(obs)==14976 and len(set(tuple(x[k] for k in 'model window k format scenario paired'.split()) for x in obs))==14976
assert sum(x['paired']=='True' for x in obs)==3744
assert len({x['repo'] for x in obs})==13
assert all((r['fixed']=='held' or r['fixed']==r['exact']) and r['gate']==('ok' if r['exact']=='ok' else 'held') for r in obs)
groups=[x for x in read('summary') if x['condition']=='all']
assert len(groups)==18
d=[]
for g in groups:
    rr=[r for r in obs if r['paired']=='False' and all(r[k]==g[k] for k in ['model','k','format'])]
    a,b=Counter(x['fixed'] for x in rr),Counter(x['exact'] for x in rr)
    assert len(rr)==624 and all(int(g[k])==b[k] for k in ['ok','held','wrong'])
    assert sum(x['position']=='0' for x in rr)==int(g['first'])
    assert all(int(g['fixed_'+k])==a[k] for k in ['ok','wrong'])
    d.append([b[k]-a[k] for k in ['ok','wrong']])
assert [(min(c),max(c)) for c in zip(*d)]==[(32,89),(18,49)]
def vals(m,f,s):
    r,=[x for x in read('rename') if (x['model'],x['k'],x['format'],x['subset'])==(m,'8',f,s)]
    return [int(r[t]) for t in 'n wrong_stable wrong_renamed sent_to_old_name first_stable first_renamed ok_stable ok_renamed'.split()]
assert vals('qwen8','text','all')==[208,21,142,137,20,38,140,19]
assert vals('qwen8','text','neither_first')==[164,15,120,115,0,0,115,10]
assert vals('qwen4','call','all')==[208,101,68,7,135,94,7,7]
for p in ['tt','leaf','portfolio']:
    rows=[r for r in read('cost') if r['policy']==p]
    assert [int(x['correct']) for x in rows]==[317,311,277,131,117,100,240,232,209,285,280,258]
    assert all(x['veto']=='207' and x['wrong']=='0' for x in rows)
print('PASS: hashes, 14976 responses, 44928 outcomes, 18 comparisons, paired controls, 12 cost settings per planner.')

