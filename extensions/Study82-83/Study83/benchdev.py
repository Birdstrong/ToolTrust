from dev import *
from adaptive import *
from fast import *
import gc
data=json.loads(P(sys.argv[1]).read_bytes())
d={}
gc.disable()
for i,x in enumerate(data):
    order,tail,pg,w=case(x)
    hits,pts=index(tail,pg,w)
    ref=None
    for f,g,shrink in [(plain,necessary,False),(sweep,necessary,False),(plain,adaptive,False),(sweep,adaptive,False),(sweep,adaptive,True)]:
        t=time.perf_counter_ns()
        h,p=trim(hits,pts,w) if shrink else (hits,pts)
        C,n=f(h,w,None)
        m,_=g(C,w,p,h,False)
        name=f.__name__+g.__name__+str(shrink)
        d[name]=d.get(name,0)+(time.perf_counter_ns()-t)/1e6
        if ref is None:ref=C,m
        assert ref==(C,m),(ref,m)
    if not i%8:gc.collect()
print(d)

