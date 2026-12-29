"""Post-run metadata microcheck. Revision token has to be available before lookup."""
from pipeline63 import *
import statistics as st
d=P(sys.argv[1])
cn=sqlite3.connect((d/'dictionary.db').resolve().as_uri()+'?mode=ro',uri=True)
cache={};results=[]
for b in range(87):
 for stage,rev,order,bind in [('cold',1,1,1),('repeat',1,1,1),('recode',1,1,2),('reorder',1,2,2),('revision',2,2,2)]:
    start=clock();key=(b,rev,order,4)
    hit=key in cache
    if not hit:
        rows=list(cn.execute('select doi,lo from catalog where b=? order by j '+('asc' if order==1 else 'desc'),(b,)))
        cache[key]=manifest(rows)
    page,mask,lo=cache[key]
    elapsed=us(start)
    assert hit==(stage in ('repeat','recode'))
    assert page==manifest([(k,y//2*2) for k,y in zip(items[b]['doi'],items[b]['year'])][::1 if order==1 else -1])[0]
    results.append(dict(stage=stage,b=b,read=int(not hit),us=elapsed))
write(d/'index.json',results)
for stage in sorted({t['stage'] for t in results}):
 q=[t for t in results if t['stage']==stage]
 print(stage,sum(r['read'] for r in q),st.median(t['us'] for t in q))
