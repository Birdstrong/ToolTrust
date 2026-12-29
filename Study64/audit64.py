"""Deterministic replay from normalized proposals, costs and independent database readback."""
from common64 import *
from cost64 import independent,costs,algorithms,solve_job
import csv,math,statistics as st,collections
assert __debug__
out=HERE.parent/'output/64';out.mkdir(parents=True,exist_ok=True)
for fname in ['freeze.sha256','observed.sha256']:
 for line in (HERE/fname).read_text().splitlines():
    h,f=line.split();assert code((HERE/f).read_bytes())==h,f
def save(name,data):
 with (out/(name+'.csv')).open('w',encoding='utf8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(data[0]));w.writeheader();w.writerows(data)
def paired(tag,d,n):
 rng=random.Random(64019)
 a=sum(k>0 for k in d);b=sum(k<0 for k in d)
 bs=sorted(100*sum(rng.choices(d,k=len(d)))/n for _ in range(20000))
 p=min(1.,sum(math.comb(a+b,i) for i in range(min(a,b)+1))*2/2**(a+b))
 return dict(contrast=tag,n=n,clusters=len(d),wins=a,losses=b,pp=round(100*sum(d)/n,4),lo=round(bs[499],4),hi=round(bs[19499],4),p=p)
prior=load('../Study63/records.json')
old={(x['arm'],x['id']):x for x in prior if x['event']=='online' and x['arm'] in arms}
def total(label,arm,rr):
 c=collections.Counter(x['status'] for x in rr)
 pages=sum(len(x['pages']) for x in rr)
 return dict(label=label,arm=arm,n=len(rr),exact=c['exact'],pct=round(100*c['exact']/len(rr),3),wrong=c['wrong_target'],invalid=c['invalid'],defer=c['defer'],gate=sum(x['reason']=='gate' for x in rr),pages=pages,wasted=sum(len(x['pages']) for x in rr if x['status']!='exact'),ask=sum(x['ask'] for x in rr),items=sum(x['n_items'] for x in rr),pages_per_exact=round(pages/c['exact'],4) if c['exact'] else '',plan_us=st.median(x['plan_us'] for x in rr if x['meta']),total_us=st.median(x['total_us'] for x in rr),nonempty=sum(x['n_items']>0 and x['status']=='exact' for x in rr))
rows=[total('late',a,[old[a,i] for i in range(261)]) for a in arms]
comparison=[];freshlog=[]
for fresh in [True,False]:
 data,work,_=setup(fresh)
 if fresh:
    seen={x for b in items+load('../Study61/batches.json') for x in b['doi']}
    hd={x[0] for r in load('../Study59/cases.json') for x in r['source']}
    ds={x for b in data for x in b['doi']}
    assert len(ds)==11520 and not ds&seen and not {code(x.encode()) for x in ds}&hd
    assert len({r['topic'] for r in data})==30 and sum(t['goal'] for t in work)==180
 events=['known'] if fresh else ['known','early','noisy','revoked','swap']
 ledger=load('fresh.json' if fresh else 'dev.json')
 db={(r['event'],r['arm'],r['id']):r for r in ledger}
 assert len(ledger)==len(db)==len(work)*2*len(events)
 for event in events:
    label='fresh' if fresh else event
    inputs=input_calls(work,event)
    delta=collections.Counter();query=collections.Counter()
    for t,a in zip(work,inputs):
        k=t['id'];assert k==a['id']
        b=t['batch'];r=data[b];goal=t['goal'];cut=t['cut'];ys=r['year'];labels=list(zip(r['doi'],ys))
        cached=[dict(project=p,min_year=cut if p==goal else {2021:2023,2023:2025,2025:2021}[cut],rev=1) for p in (0,1)]
        for arm in arms:
            x=db[event,arm,k]
            confirm=None if event in ('known','revoked') else lambda p:(p==goal)^(event=='noisy' and flip(k))
            order=[]
            def read(js):
                order.append('read');return [ys[j] for j in js]
            def check(p):
                order.append('target');return confirm(p)
            exp=policy(arm,a['proposal'],cached,(1,2),lambda:'B',lambda:[(d,y//2*2) for d,y in labels],read,check if confirm else None)
            if confirm and 'read' in order:assert order[0]=='target'
            if exp['reason']=='ready':exp['reason']='gate' if event=='revoked' else 'written'
            for name,z in exp.items():
                if name!='plan_us':assert x[name]==z,(label,k,arm,name)
            selected=[]
            if exp['reason']=='written':
                selected=sorted((x['p'],doi,y) for (doi,y),flag in zip(labels,x['flags']) if flag=='B')
                assert selected==sorted((x['p'],doi,y) for doi,y in labels if y>=cached[x['p']]['min_year'])
                status='wrong_target' if x['p']!=goal else 'exact'
            else:status='defer'
            assert (status,len(selected),code(json.dumps(selected).encode()))==(x['status'],x['n_items'],x['digest'])
            assert abs(x['total_us']-x['commit_us']-x['host_us']-a['us'])<.02
            if event=='early':
                orig=old[arm,k]
                assert all(orig[h]==x[h] for h in ('status','ask','p','reason','digest','cost'))
                if orig['reason']!='intent':assert orig['pages']==x['pages']
        full=db[event,'full',k];strong=db[event,'strong',k]
        d=int(full['status']=='exact')-int(strong['status']=='exact')
        delta[b]+=d;query[r['topic']]+=d
        if fresh or event=='known':
            optimum=sum(1 for _ in independent(v.pages(r),[y//2*2 for y in ys],cut,[1]*48))
            assert full['cost']==optimum<=strong['cost'] and int(optimum<=16)==int(full['status']=='exact')
            if fresh:freshlog.append(dict(id=k,batch=b,query=r['topic'],cut=cut,full=optimum,strong=strong['cost'],delta=d))
    rows.extend(total(label,a,[db[event,a,i] for i in range(len(work))]) for a in arms)
    comparison.append(paired(label,list(delta.values()),len(work)))
    if fresh:comparison.append(paired('by_query',list(query.values()),len(work)))
save('imports',rows);save('paired',comparison);save('fresh',freshlog)
calls=load('../Study63/proposals.json');rev=input_calls(jobs,'swap')
pos=[]
for model in names+['all']:
 q=[i for i,t in enumerate(jobs) if model in ('all',t['model'])]
 def ans(a,i):return a[i]['proposal'][0] if a[i]['proposal'] not in ('ASK','-') else '?'
 both=[i for i in q if '?' not in (ans(calls,i),ans(rev,i))]
 pos.append(dict(model=model,n=len(q),goal_first=sum(not jobs[i]['goal'] for i in q),first=sum(ans(calls,i)=='1' for i in q),swap_first=sum(ans(rev,i)=='2' for i in q),orig_right=sum(ans(calls,i)==str(1+jobs[i]['goal']) for i in q),swap_right=sum(ans(rev,i)==str(1+jobs[i]['goal']) for i in q),both=len(both),stable=sum(ans(calls,i)==ans(rev,i) for i in both),first_twice=sum(ans(calls,i)=='1' and ans(rev,i)=='2' for i in both)))
save('position',pos)
print(rows[2:4],comparison[:2],flush=True)
ticks=load('ticks.json');wt=load('weighted.json')
assert len(ticks)==87 and all(len(q)==48 and all(len(s)==11 and min(s)>0 for s in q) for q in ticks)
idx={(b,m,c):vals for b,m,c,vals in wt};assert len(idx)==len(wt)==783
weighted=[];diff=[]
for metric in ['unit','bytes','ns']:
 groups=collections.defaultdict(list)
 for i,b in enumerate(items):
    w=costs(b,ticks[i])[metric];cap=16*st.median(w)
    for c in (2021,2023,2025):
        vals=idx[i,metric,c];optimal=vals['independent'][0]
        assert optimal==vals['cover'][0] and min(x[0] for x in vals.values())==optimal
        for arm in algorithms:
            amt,ns=vals[arm]
            assert solve_job(b,c,w,arm)[0]==amt
            groups[arm].append((amt,int(amt<=cap),ns))
        diff.append(dict(metric=metric,batch=i,cut=c,cap=cap,optimal=optimal,multi=vals['multi_start'][0],saved=vals['multi_start'][0]-optimal))
 for a in algorithms:
    g=groups[a];num=sum(t[1] for t in g);den=sum(t[1] for t in groups['independent'])
    weighted.append(dict(metric=metric,algorithm=a,total=sum(t[0] for t in g),found=num,feasible=den,miss=den-num,coverage=round(100*num/den,2),median_us=round(st.median(t[2] for t in g)/1000,2)))
save('costs',weighted);save('weights',diff)
print('Verified 3,330 new DB outcomes, 261 paired swaps and 5,481 solver runs.')

