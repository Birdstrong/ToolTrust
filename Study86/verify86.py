"""Verify checksums, decompositions and budget counts, including derived quantities in the paper."""
from pathlib import Path
from collections import Counter
import hashlib,csv
here=Path(__file__).resolve().parent
if not __debug__:raise SystemExit('Enable assertions')
for line in (here/'SHA256SUMS').read_text(encoding='utf-8').splitlines():
    h,k=line.split('  ',1)
    assert hashlib.sha256((here/k).read_bytes()).hexdigest()==h,k
def read(k):
    with (here/'out'/(k+'.csv')).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
for system,inc,n in [('PaperMind',19,288),('sqlite-utils',42,624)]:
    rr={x['term']:x for x in read('decomposition') if x['system']==system}
    for key in ('','reverse_'):
        c=rr[key+'coverage'];m=rr[key+'mix']
        assert float(c['low'])>0 and float(m['low'])<0<float(m['high'])
        assert abs(float(c['pp'])+float(m['pp'])-inc/n*100)<.00002
for mode,counts in [('valid',(317,0,307)),('expired',(161,0,463)),('conflict',(161,0,463)),('silent_flip',(161,166,297))]:
    rows=[x for x in read('gate_trace') if x['mode']==mode]
    assert len(rows)==len({(x['window'],x['scenario']) for x in rows})==624
    assert tuple(sum(x['outcome']==y for x in rows) for y in ['correct','wrong','held'])==counts
for pct,stats in zip((0,25,50,75,100),[(161,0,0,0),(135,28,2,6),(127,40,6,12),(117,54,10,18),(109,63,11,21)]):
    rows=[x for x in read('withdrawal') if int(x['pct'])==pct]
    assert len(rows)==len(set(x['window'] for x in rows))==208
    assert all(int(x['lower'])<=int(x['exact'])<=int(x['patch']) for x in rows)
    assert all((int(x['exact'])<=512)==(int(x['leaf'])<=512)==(int(x['portfolio'])<=512) for x in rows)
    ambiguous=[x for x in rows if int(x['lower'])<=512<int(x['patch'])]
    rescued=[x for x in ambiguous if int(x['exact'])<=512]
    assert (sum(int(x['exact'])<=512 for x in rows),len(ambiguous),len(rescued),sum(int(x['matches']) for x in rescued))==stats
print('Study86 verified. Manifest, paired risks, veto outcomes and all five budget checks agree.')
