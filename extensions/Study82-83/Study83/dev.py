from solver import *
from pathlib import Path as P
import sys,json,time
root=P(__file__).resolve().parent.parent
sys.path[1:1]=[str(root/'Study79'),str(root/'Study81')]
from controls import catalog
from core import enc
from planner import limits,policy
def case(x):
    order=sorted((j for j,v in enumerate(x['rows']) if v[2]>=10),key=lambda j:(-x['rows'][j][2],j))
    tail=order[limits(order)[1]:]
    pages=catalog(x)
    prices=[len(enc([[j,'00000000'] for j in page])) for page in pages]
    return order,tail,pages,prices
if __name__=='__main__':
    data=json.loads(P(sys.argv[1]).read_bytes())
    d={}
    for x in data:
        order,tail,pg,w=case(x)
        hits,pts=index(tail,pg,w)
        standard=None
        for f in [plain,lazy,frontier]:
            t=time.perf_counter_ns()
            C,n=f(hits,w,None)
            dt=(time.perf_counter_ns()-t)/1e6
            if standard is None:standard=C
            assert C==standard
            q=d.setdefault(f.__name__,[0,0]);q[0]+=dt;q[1]+=n
        t=time.perf_counter_ns()
        m,_=secondary(C,w,pts)
        d['secondary']=d.get('secondary',0)+(time.perf_counter_ns()-t)/1e6
        assert (C[0][-1],m[0])==policy(order,pg,w)[0]['joint']
    print(d)

