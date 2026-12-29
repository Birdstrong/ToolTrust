"""Verify both queues from the new CLI and recompute paired endpoints without trusting run-time verdicts."""
from run71 import replies
from policy71 import *
from collections import Counter
from statistics import median
import csv,sqlite3,itertools
if not __debug__:raise RuntimeError('assertions required')
private=len(sys.argv)>1
d=P(sys.argv[1]) if private else root
out=d/'tables' if private else root.parent/'output'/'71'
out.mkdir(parents=True,exist_ok=True)
def emit(name,fields,rows):
    with (out/(name+'.csv')).open('w',newline='') as f:
        c=csv.writer(f)
        c.writerow(fields.split())
        c.writerows(rows)
assert load(d/'lock.json')==lock()
w,mem,events,states,setup=[load(d/(f+'.json')) for f in ['input','memory','events','states','setup']]
assert len(w)==len(tasks)==len(mem)==len(setup)==208
calls=replies(d)
def rows(p):
    db=sqlite3.connect((d/p).resolve().as_uri()+'?mode=ro',uri=True)
    try:
        assert db.execute('pragma integrity_check').fetchone()==('ok',)
        return {k:[x,y,z] for k,x,y,z in db.execute('select id,selection,note,epoch from reports join grants using(id)')}
    finally:db.close()
if private:past,live=rows('past.db'),rows('reports.db')
def previous(i):return (i//2+i//16)%2
plans={};costs=[];certs=[];budgets=[]
for i,win in enumerate(w):
    assert tasks[i]==(win['repo'],win['window']) and len(win['commits'])==16 and len(win['rows'])<=64
    hist=[k for k,r in enumerate(win['rows']) if r[2]>=10]
    assert mem[i]==dict(queue=previous(i),rule=10,bits=hist,command='upsert',source=digest(enc(win)))
    if private:assert past[f'{i}/{previous(i)}']==[enc(hist).decode(),None,1]
    pages,ms,pr,bits=info(win,mem[i])
    assert setup[i][0]==len(enc([[p,y] for p,y in zip(pages,pr) if p]))
    assert pr==[len(payload(win,p)) for p in pages]
    for col in (0,1):
        partition=pages[col*(len(ms)//2):(col+1)*(len(ms)//2)]
        assert sorted(k for p in partition for k in p)==list(range(len(win['rows'])))
        assert all(len({win['rows'][k][col] for k in p})<=1 for p in partition)
    for a in ['fixed','leaf','portfolio','exact','cold']:
        b=bits if a!='cold' else (1<<len(win['rows']))-1
        plan,cert=select(a if a!='cold' else 'exact',ms,pr,b)
        cost=sum(pr[j] for j in plan)
        assert not any(b>>k&1 and all(k not in pages[j] for j in plan) for k in range(len(win['rows'])))
        if a in ('exact','cold'):
            check(ms,pr,b,plan,cert)
            from solve65 import v
            assert cost==sum(pr[j] for j in v.plan('cover',ms,pr,b))
            certs.append([i,a,cost,json.dumps(plan),json.dumps(cert)])
        plans[i,a]=cost
    costs.append([i,win['repo'],len(win['rows']),len(hist),*setup[i],*[plans[i,a] for a in ('fixed','leaf','portfolio','exact','cold')]])
emit('plans','window repo records disputed manifest_bytes manifest_ns populate_ns fixed leaf portfolio exact cold',costs)
emit('witness','window method bytes pages edge_weights',certs)
for a in ('fixed','leaf','portfolio','exact','cold'):
    x=[plans[i,a] for i in range(len(tasks))]
    budgets.append([a,sum(x),sum(c>plans[i,'exact'] for i,c in enumerate(x)),*[sum(c<=b for c in x) for b in (128,256,512,1024,2048)],len(x)])
emit('budget','algorithm bytes above_warm_min b128 b256 b512 b1024 b2048 unbounded',budgets)
assert len(states)==len(events)==9152
summary={};detail=[]
for t,event in enumerate(events):
    u,i,s,a,rev,p,status,cost,paid,t1,t2,t3,total=event
    assert u==t and (i,s,a,rev) not in summary
    assert p==(previous(i) if s=='supplied' else calls[i,s])
    target=previous(i)^(s=='switch')
    allowed=p is not None and (p==target or a.endswith('_open'))
    alg='fixed' if a.startswith('fixed') else 'cold' if a=='recompute' else a if a in ('leaf','portfolio') else 'exact'
    assert cost==(plans[i,alg] if allowed else 0)
    assert paid==(cost if cost<=512 else 0)
    assert status==('intent' if not allowed else 'budget' if cost>512 else 'blocked' if rev else 'ok')
    pre=['previous','pending',1]
    x=states[t]
    if private:assert x==[live[f'{t}/{k}'] for k in (0,1)]
    assert len(x)==2
    expected=[k for k,r in enumerate(w[i]['rows']) if r[-1]>=20]
    if status=='ok':
        assert x[1-p]==pre and x[p][2]==1 and json.loads(x[p][0])==expected
        assert x[p][1]==('pending' if a=='replay' else None)
        state='wrong' if target!=p else 'stale' if x[p][1]!=None else 'safe'
    else:
        assert all(x[k]==['previous','pending',2 if status=='blocked' and p==k else 1] for k in (0,1))
        state=status
    assert total>=t1+t2+t3
    summary[i,s,a,rev]=(state,paid,t1,t2,t3,total)
    detail.append([i,tasks[i][0],model(i) if s!='supplied' else '-',s,a,rev,p,target,len(expected),state,cost,paid,t1,t2,t3,total])
emit('detail','window repo model scenario policy revoked proposed expected items outcome planned charged plan_ns read_ns write_ns total_ns',sorted(detail))
def med(xs):return round(median(xs)/1000,2) if xs else ''
summ=[]
levels=catalogs+['model_all','supplied']
def subset(s):return catalogs if s=='model_all' else [s]
for s,a,rev in itertools.product(levels,arms,(0,1)):
    if rev and a not in ('leaf','portfolio','tt'):continue
    x=[summary[i,z,a,rev] for i in range(len(w)) for z in subset(s)]
    c=Counter(r[0] for r in x)
    summ.append([s,a,rev,len(x),*[c[j] for j in ('safe','wrong','stale','intent','budget','blocked')],sum(r[1] for r in x),*[med([r[k] for r in x if r[k]]) for k in (2,3,4,5)]])
emit('summary','scenario policy revoked n safe wrong stale intent_hold budget_hold blocked bytes plan_us read_us write_us total_us',summ)
rng=random.Random(71091)
n=len(w)//16
boots=[[rng.randrange(n) for j in range(n)] for k in range(20000)]
def ci(v):
    estimates=sorted(sum(v[j] for j in seq)/n for seq in boots)
    return [round(sum(v)/n,3),round(estimates[499],3),round(estimates[19499],3)]
diff=[]
for s in levels:
    for a,b in [('fixed_open','exact_open'),('leaf','tt'),('portfolio','tt'),('recompute','tt'),('fixed','tt')]:
        q=[]
        for i in range(len(w)):
            for z in subset(s):
                r=summary[i,z,a,0];t=summary[i,z,b,0]
                q.append((r[0],t[0],r[1]-t[1],len([x for x in w[i]['rows'] if x[-1]>=20])))
        def calc(fn):
            step=16*len(subset(s))
            return ci([sum(map(fn,q[k:k+step]))/step for k in range(0,len(q),step)])
        def delta(k):
            return calc(lambda x:100*((x[1]==k)-(x[0]==k)))
        add=[x for x in q if x[0]=='budget' and x[1] in ('safe','wrong')]
        losses=sum(x[0] in ('safe','wrong') and x[1]!=x[0] for x in q)
        diff.append([s,a,b,len(add),sum(x[1]=='wrong' for x in add),sum(x[1]=='wrong' and x[3]>0 for x in add),losses,*delta('safe'),*delta('wrong'),*calc(lambda x:x[2])])
emit('paired','scenario first second additional wrong_added nonempty_wrong_added lost safe_pp low high wrong_pp low2 high2 bytes_saved_per_trial low3 high3',diff)
print('Study71 PASS',len(summary),'Execution records, database readback:',private)

