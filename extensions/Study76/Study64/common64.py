from pathlib import Path
import sys
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'Study63'))
from common63 import *
import variable as v
from collect import queries
arms=['strong','full']
def load(name):return json.loads((HERE/name).read_bytes())
def setup(fresh):
 if not fresh:return items,jobs,topics
 rows=load('new.json')
 assert len(rows)==120
 rng=random.Random(64019)
 target=[0,1]*180;rng.shuffle(target)
 work=[]
 for i,r in enumerate(rows):
    for cut in (2021,2023,2025):
        k=target[len(work)];z=r['topic'];ids=[z,z]
        ids[1-k]=(z+1)%30
        work.append(dict(id=len(work),batch=i,cut=cut,goal=k,topics=ids,model='supplied'))
 return rows,work,queries
def input_calls(work,event,swapped=None):
 if event in ('known','revoked'):
    return [dict(id=t['id'],proposal=str(t['goal']+1)+'A',us=0) for t in work]
 if event=='swap':
    q=swapped if swapped else load('swap.json')
    return [dict(a,proposal=str(3-int(a['proposal'][0]))+a['proposal'][1]) if a['proposal'] not in ('ASK','-') else a for a in q]
 return load('../Study63/proposals.json')
def flip(i):
 return random.Random(64019+i).random()<.1
def policy(arm,proposal,cached,rev,bind,manifest,read,confirm):
 d=dict(reason='invalid',pages=[],fields=0,meta=0,bind=0,ask=0,cost=None,plan_us=0,flags=None,p=None)
 if proposal in ('ASK','-'):return d
 p=int(proposal[0])-1;d['p']=p
 rule=cached[p]
 if (rule['rev'],rev[1])!=rev or rule['project']!=p:return dict(d,reason='revision')
 cut=rule['min_year']
 current=bind();d['bind']=1
 if current!='B' or rev[1]!=2:return dict(d,reason='encoding')
 rows=manifest();d['meta']=1
 ps=v.pages({'doi':[a for a,b in rows]});ms=v.masks(ps);lo=[b for a,b in rows]
 ts=clock()
 chosen=v.plan('cover' if arm=='full' else 'multi_start',ms,[1]*48,v.missing(lo,cut))
 d.update(plan_us=us(ts),cost=len(chosen))
 if len(chosen)>16:return dict(d,reason='cap')
 if confirm is not None:
    d['ask']=1
    if not confirm(p):return dict(d,reason='intent')
 d.update(pages=chosen,fields=4*len(chosen))
 flags=v.reconstruct(lo,cut,chosen,ps,lambda j:read(ps[j]))
 assert flags and len(flags)==96
 return dict(d,reason='ready',flags=flags)

