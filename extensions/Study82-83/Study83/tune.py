from dev import *
from adaptive import *
data=json.loads(P(sys.argv[1]).read_bytes())
d={}
for x in data:
    order,tail,pg,w=case(x)
    hits,pts=index(tail,pg,w)
    C,n=plain(hits,w,None)
    ref=None
    for f in (secondary,rerank,necessary,necessary):
        continue
    for name,fn in [('simple',lambda:secondary(C,w,pts)),('split',lambda:rerank(C,w,pts,hits,False)),('spare',lambda:necessary(C,w,pts,hits,False)),('need',lambda:necessary(C,w,pts,hits,True))]:
        t=time.perf_counter_ns();m,_=fn()
        d[name]=d.get(name,0)+(time.perf_counter_ns()-t)/1e6
        if ref is None:ref=m
        assert ref==m,(ref,m)
print(d)

