from solve65 import *
from cost64 import costs
import time
selectors=['greedy','multi_start','dualorder','leaf','cover','fast']
def benchmark():
 rng=random.Random(65019)
 ticks=load('ticks.json')
 out=[]
 for fresh in [False,True]:
  rows,work,_=setup(fresh)
  for t in work:
   b=t['batch'];r=rows[b];ps=v.pages(r);ms=v.masks(ps)
   need=v.missing([y//2*2 for y in r['year']],t['cut'])
   for tariff,w in ({'unit':[1]*48} if fresh else costs(r,ticks[b])).items():
    d={a:[] for a in selectors}
    for i in range(8):
     order=selectors.copy();rng.shuffle(order)
     for arm in order:
      start=time.perf_counter_ns()
      s=choose(arm,ms,w,need)
      elapsed=time.perf_counter_ns()-start
      if i:d[arm].append([elapsed,sum(w[j] for j in s)])
    out.append([fresh,t['id'],tariff,d])
 write(P(sys.argv[1])/'timings.json',out)
 print('complete',len(out))
if __name__=='__main__':benchmark()
