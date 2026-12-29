"""Verify Git receipts, compare scoped reuse with cold checks, and reprice archived plans."""
from policy66 import *
from collections import Counter,defaultdict,deque
from statistics import median
from math import comb
import csv
def independent(keys,unknown,unit):
    # Sparse residual network and layered search independent of the policy solver.
    deg=[Counter(k[j] for k in keys) for j in [0,1]]
    W=2*len(keys)+1
    graph=defaultdict(dict)
    def arc(i,j,c):
        graph[i][j]=c;graph[j][i]=0
    for j in [0,1]:
        for u in deg[j]:
            price=1 if unit else W+deg[j][u]
            if j==0:arc('S',(0,u),price)
            else:arc((1,u),'T',price)
    for k in unknown:arc((0,keys[k][0]),(1,keys[k][1]),10**14)
    val=0
    while 1:
        q=deque(['S']);dist={'S':0}
        while q:
            i=q.popleft()
            for j,n in graph[i].items():
                if n and j not in dist:dist[j]=dist[i]+1;q.append(j)
        if 'T' not in dist:return val
        nbr={k:iter([(j) for j in graph[k] if dist.get(j)==dist[k]+1]) for k in dist}
        def push(k,amt):
            if k=='T':return amt
            for j in nbr[k]:
                if graph[k][j]:
                    sent=push(j,min(amt,graph[k][j]))
                    if sent:
                        graph[k][j]-=sent;graph[j][k]+=sent
                        return sent
            return 0
        while 1:
            z=push('S',10**14)
            if not z:break
            val+=z
def audit():
 for file in ['lock','addendum','observations']:
    for s in (here/(file+'.sha256')).read_text().splitlines():
        dig,path=s.split('  ',1)
        assert h((here/path).read_bytes())==dig,path
 w,z,prop=index(here)
 assert len(w)==102 and len(z)==96 and len(prop)==192
 log=load(here/'events.json')
 actual={(x['id'],x['mode'],x['arm'],x['src']):x for x in log}
 assert len(actual)==len(log)==3552
 root=here.parent/'output'/'66';root.mkdir(exist_ok=True,parents=True)
 def output(f,rows):
    with (root/(f+'.csv')).open('w',encoding='utf8',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=list(rows[0]));writer.writeheader();writer.writerows(rows)
 ledger=[];tasks66=tasks();fail=[];contracts=[];gain=[];order=[]
 for t in tasks66:
    i=t['id'];n=t['repo'];j=t['window']
    prior_rows=w[n,j+1]['rows']
    old={(c,f):a for c,f,a in prior_rows}
    assert not set(old)&{tuple(x[:2]) for x in w[n,j]['rows']}
    assert all(old.get((c,f),a)==a for c,f,a in z[n,j]['rows'])
    first,swap=prop[2*i:2*i+2]
    assert all(q['id']==2*i+k and q['model']==t['model'] for k,q in enumerate((first,swap)))
    aa,bb=first['proposal'],swap['proposal']
    order.append(dict(id=i,model=t['model'],original=aa,reversed=bb,named=int(aa[-1]=='A' and bb[-1]=='A'),firsttwice=int(aa==bb=='1A'),goal=t['goal']+1))
    x=w[n,j];keys=[tuple(r[:2]) for r in x['rows']]
    candidates=[a for a,k in enumerate(keys) if k[1].endswith('.py')]
    assert len(x['ticks'])==sum(len(set(keys[a][k] for a in candidates)) for k in [0,1])
    contracts.append(dict(id=i,repo=n,names=len(keys),pending=len(candidates),manifest_us=x['manifest_ns']/1000,prior_us=w[n,j+1]['manifest_ns']/1000,refresh_us=z[n,j]['manifest_ns']/1000,bulk_us=x['bulk_ns']/1000,filtered_us=x['filter_ns']/1000))
    for mode,arm,r in derive(t,w,z,result(prior_rows)):
        src_rows=(z if mode=='rolling' else w)[n,j]
        data=src_rows['rows'];cut=20 if mode=='rolling' else 10
        true=[a for a,(c,f,num) in enumerate(data) if f.endswith('.py') and num>=cut]
        if arm!='stale':assert true==r['selection']
        if arm in ('exact','exact_unit','cold','raw'):
            keys=[tuple(a[:2]) for a in data]
            unknown=[k for k,(c,f) in enumerate(keys) if f.endswith('.py') and (mode=='new' or arm=='cold' or (c,f) not in old or (arm!='raw' and old[c,f]>=10))]
            assert len(unknown)==r['unknown']
            unit=arm=='exact_unit'
            assert independent(keys,unknown,unit)==(r['calls'] if unit else (2*len(keys)+1)*r['calls']+r['rows'])
        for src in roles(mode,arm):
            stored=actual[i,mode,arm,src]
            assert all(stored[f]==r[f] for f in ['plan','selection','rows','calls','unknown'])
            selected=decide(t,r,aa,src);assert selected==stored['p']
            blob=None
            if selected is not None:blob=receipt(src_rows,t,t['cards'][selected],r['selection'])
            status='held' if blob is None else 'wrong_target' if selected!=t['goal'] else 'wrong_set' if true!=r['selection'] else 'exact'
            assert stored['status']==status and stored['digest']==h(json.dumps(blob,sort_keys=True).encode())
            ledger.append(dict(id=i,repo=n,mode=mode,arm=arm,src=src,status=status,unknown=r['unknown'],full_calls=r['calls'],full_rows=r['rows'],used=r['calls'] if blob else 0,returned=r['rows'] if blob else 0,empty=int(status=='exact' and not true)))
 output('order',order);output('cost',contracts);output('tasks',ledger)
 out=[];caps=[]
 for m,a,s in dict.fromkeys((x['mode'],x['arm'],x['src']) for x in ledger):
    g=[x for x in ledger if (x['mode'],x['arm'],x['src'])==(m,a,s)]
    c=Counter(x['status'] for x in g)
    assert len(g)==96
    out.append(dict(mode=m,arm=a,source=s,**{k:c[k] for k in ['exact','wrong_set','wrong_target','held']},**{k:sum(x[k] for x in g) for k in ('empty','full_calls','full_rows','used','returned','unknown')}))
    if s=='active':
        for b in range(25):caps.append(dict(mode=m,arm=a,cap=b,feasible=sum(x['full_calls']<=b for x in g)))
 output('summary',out);output('caps',caps)
 summary=[];detail=[]
 for m,a,b,src in [('new','leaf','exact','active'),('new','leaf_unit','exact','active'),('new','commit','exact','model'),('rolling','cold','exact','active'),('rolling','cold','exact','model'),('rolling','leaf','exact','active'),('rolling','stale','exact','active'),('rolling','raw','exact','active')]:
    label=m+'_'+src+'_'+a;diff=[]
    for n in repos:
        co=Counter()
        for t in tasks66:
            if t['repo']!=n:continue
            x,y=[actual[t['id'],m,k,src] for k in [a,b]]
            co['correct']+=int(y['status']=='exact')-int(x['status']=='exact')
            co['added_wrong']+=int(y['status']=='wrong_target')-int(x['status']=='wrong_target')
            co['saved_calls']+=x['calls']-y['calls']
            co['saved_rows']+=x['rows']-y['rows']
            co['wins']+=int(y['status']=='exact' and x['status']!='exact')
            co['losses']+=int(x['status']=='exact' and y['status']!='exact')
        detail.append(dict(contrast=label,repo=n,**co))
        diff.append(co['correct'])
    rng=random.Random(66017)
    bootstrap=sorted(100*sum(rng.choices(diff,k=6))/96 for _ in range(20000))
    w1=sum(d>0 for d in diff);l=sum(d<0 for d in diff);a1=w1+l
    p=min(1,2*sum(comb(a1,i) for i in range(min(w1,l)+1))/2**a1)
    loo=[100*(sum(diff)-d)/80 for d in diff]
    summary.append(dict(contrast=label,wins=w1,losses=l,delta=sum(diff),lo=round(bootstrap[500],3),hi=round(bootstrap[19499],3),p=p,loo_min=min(loo),loo_max=max(loo)))
 import faults66
 tests=faults66.run(here)
 assert tests==load(here/'faults.json')
 output('faults',tests)
 pairs=[]
 for src in ('active','model','veto'):
    for cost in ('full_calls','used','full_rows','returned'):
        per=[]
        for n in repos:
            def rows(a):
                return sum(r[cost] for r in ledger if r['repo']==n and r['mode']=='rolling' and r['arm']==a and r['src']==src)
            per.append((rows('cold'),rows('exact')))
        a,b=map(sum,zip(*per))
        rng=random.Random(66017)
        def pct(sample):
            x,y=map(sum,zip(*sample))
            return 100*(1-y/x) if x else float('nan')
        # Some resamples have zero cold-plan expenditure. Their relative saving is undefined.
        ds=[];excluded=0
        while len(ds)<20000:
            sample=rng.choices(per,k=6)
            if not sum(x for x,y in sample):
                excluded+=1
                continue
            ds.append(pct(sample))
        ds.sort()
        pos=sum(x>y for x,y in per);neg=sum(y>x for x,y in per)
        pairs.append(dict(src=src,cost=cost,denominator_zero=excluded,cold=a,scoped=b,saved_pct=round(100*(a-b)/a,3),positive=pos,negative=neg,lo=round(ds[500],3),hi=round(ds[19499],3),sites=' '.join(f'{x}/{y}' for x,y in per)))
 output('savings',pairs)
 output('paired',summary);output('sites',detail)
 print('Audit66 PASS:',len(log),'decisions;',sum(r['status']!='held' for r in log),'ref updates')
 print('Manifest medians us',*[median(c[k] for c in contracts) for k in ('prior_us','manifest_us','refresh_us','bulk_us','filtered_us')])
 print('Both orders',sum(q['named'] for q in order),sum(q['firsttwice'] for q in order))
if __name__=='__main__':audit()
