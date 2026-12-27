# The DOI inventory is represented by ranks. Rebuild random assignment, then compare to the released design.
import random, math, json
from pathlib import Path as P
def power(n,w,l):
 def pm(n,k,p):return math.comb(n,k)*p**k*(1-p)**(n-k)
 # Two sided exact sign test. Ignore negligible tails with discordance > 140.
 result=0
 for d in range(1,min(n,140)+1):
    v=0
    for k in range(d//2+1):
        v+=pm(d,k,.5)
        if v*2>.05: break
        result+=pm(n,d,w+l)*(pm(d,k,w/(w+l))+pm(d,d-k,w/(w+l)))
 return result
for n in [120,160,192,240]:
 print(n,'power',power(n,.11,.03),power(n,.10,.025))

rng=random.Random(56127)
pool=list(range(818))
rng.shuffle(pool)
for t in json.loads(P('tasks.json').read_bytes()):
    ranks=[pool.pop() for _ in range(3)]
    assert rng.sample([2021,2023,2025],2)==t['cut']
    assert rng.sample(range(8),2)==t['topics']
    assert [rng.randrange(2) for _ in range(3)]==[t[x] for x in ['order','goal','bind']]
print('240 randomized histories checked. Original article identities excluded.')
