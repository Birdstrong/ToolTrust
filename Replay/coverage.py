"""Run from Replay. Install pandas 2.2.3 and 3.0.0 separately in ../pdVERSION."""
import sys,subprocess,sqlite3,json,itertools,csv,warnings
from pathlib import Path
from collections import Counter
out=Path('output');out.mkdir(exist_ok=True)
# Replay under both possible encodings. Check the actual destination after decoding.
def decision(x,missing):
 cap=x['sizes']
 pools=[sorted(set(q)) for q in x['mat']]
 if missing:pools[1]=[v for v in pools[1] if v!=x['obs'][1]]
 def effect(v):return tuple(int(3*y>z) for y,z in zip(v,cap))
 h=list(itertools.product(*pools))
 for step in range(2):
  votes={effect(v) for v in h}
  if len(votes)<=1 or step:break
  j=next(j for j in [0,1] if len({v[j] for v in votes})>1)
  h=[v for v in h if v[j]==x['obs'][j]]
 return next(iter(votes)) if len(votes)==1 else None,effect(x['obs']),len(h)
data=json.loads(Path('placement.json').read_bytes())
def actions(goal,maps):
 return [a for a in itertools.product([0,1],repeat=2) if all(tuple(y^m for y in a)==goal for m in maps)]
stats=Counter()
with open(out/'binding.csv','w',newline='') as f:
 w=csv.writer(f);w.writerow(['tool','pair','identified','shared_action','after_binding_read','missing_second_size','remaining'])
 for x in data:
  e,g,_=decision(x,False);b,_,n=decision(x,True)
  assert e is None or e==g
  both=actions(e,[0,1]);known=actions(e,[0])
  assert not both and len(known)==int(e!=None) and len(actions(e,[1]))==len(known)
  flag='held' if b is None else 'wrong' if b!=g else 'exact'
  stats[flag]+=1;stats['empty']+=int(n==0);stats['known']+=len(known)
  w.writerow([x['tool'],x['id'],int(e!=None),len(both),len(known),flag,n])
print(stats)


assert stats["wrong"]==16 and stats["known"]==168
