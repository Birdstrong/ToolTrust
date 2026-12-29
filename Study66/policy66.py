from planner66 import *
from rolling66 import required
def classify(r,mem,a,mode,policy):
 keys=[(c,f) for c,f,_ in r['rows']]
 old,scores=mem
 def check(i):return r['rows'][i][2]>=(20 if mode=='rolling' else 10)
 st=time.perf_counter_ns()
 fixed=required(keys,old,scores,policy)
 sides,ps,allbits=problem(keys)
 pending=sum(1<<i for i in range(len(keys)) if i not in fixed)
 if mode=='new':s,q,k=plan(keys,a)
 else:
    w=[2*len(keys)+1+len(p) for p in ps]
    s=choose('leaf' if a=='leaf' else 'fast',v.masks(ps),w,pending) if pending else []
    q=len(s);k=sum(len(ps[i]) for i in s)
 elapsed=time.perf_counter_ns()-st
 seen=set()
 if s==[-1]:seen={i for i in range(len(keys)) if a=='bulk' or keys[i][1].endswith('.py')}
 else:
    for j in s:seen.update(ps[j])
 assert len(fixed.keys()|seen)==len(keys)
 selected=[i for i in range(len(keys)) if (fixed[i] if i in fixed else check(i))]
 return dict(selection=selected,plan=s,calls=q,rows=k,unknown=pending.bit_count(),ns=elapsed)
def index(d):
 win={(r['repo'],r['window']):r for r in load(d/'windows.json')}
 roll={(r['repo'],r['window']):r for r in load(d/'rolling.json')}
 prop=load(d/'proposals.json')
 return win,roll,prop
def prior(r,selected):
 old=set(selected)
 return ({(c,f):i in old for i,(c,f,_) in enumerate(r['rows'])},{(c,f):n for c,f,n in r['rows']})
def derive(t,win,roll,selected):
 key=t['repo'],t['window']
 mem=prior(win[key[0],key[1]+1],selected)
 for a in arms66:
    yield 'new',a,classify(win[key],({},{}),a,'new','none')
 for a,policy in [('cold','none'),('raw','raw'),('stale','stale'),('leaf','mono'),('exact','mono')]:
    yield 'rolling',a,classify(roll[key],mem,a,'rolling',policy)
def decide(t,d,prop,src):
 if src=='active':return t['goal'] if d['calls']<=16 else None
 if prop in ('ASK','-') or prop[-1]!='A':return None
 p=int(prop[0])-1
 if d['calls']>16 or (src=='veto' and p!=t['goal']):return None
 return p
def roles(mode,arm):
 return ('active','model','veto') if mode=='rolling' or arm in ('commit','leaf','exact','filtered','leaf_unit','exact_unit') else ('active',)
def receipt(r,t,who,selected):
 return dict(queue=who,origin=t['repo'],range=r['span'],changes=[r['rows'][i][:2] for i in selected])
def cname(t,mode,arm,src):return f"refs/results/{mode}/{arm}/{src}/t{t['id']}"


