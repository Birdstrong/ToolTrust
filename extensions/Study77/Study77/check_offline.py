"""Check offline witnesses by direct, independent byte accounting."""
import csv,json,sys
from pathlib import Path
root=Path(sys.argv[2])
data=json.loads(Path(sys.argv[1]).read_bytes())
rows=list(csv.DictReader((root/'hindsight.csv').open()))
plans=json.loads((root/'offline.json').read_bytes())
for item in plans:
    name=item['repo']
    ep=item['episode']
    rev=data[name][64*ep:64*(ep+1)]
    known={(j,p) for j,(_,ls) in enumerate(rev[:16]) for p,x in ls if x<10}
    good=[]
    assert len(item['plan'])==49
    for t,selection in enumerate(item['plan']):
        recs=[(j,p,x) for j in range(t,t+16) for p,x in rev[j][1]]
        spent=0
        for page in selection:
            ix=[i for i,(j,p,_) in enumerate(recs) if str(j)==page or p==page]
            assert ix
            spent+=len(json.dumps([[i,'%08d'%recs[i][2]] for i in ix],separators=(',',':')).encode())
            known.update(recs[i][:2] for i in ix)
        assert spent<=512
        if all((j,p) in known for j,p,_ in recs):good.append(t)
    assert good==item['good']
    assert [int(r['witnessed_offline']) for r in rows if r['repo']==name and int(r['episode'])==ep]==[len(good)]
assert len(rows)==78
print('Validated schedules. Lower, upper:',sum(int(r['witnessed_offline']) for r in rows),sum(int(r['upper_from_pages']) for r in rows))

