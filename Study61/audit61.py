"""Offline replication and independent checks. Standard library, no network."""
import csv,sys,random,math,hashlib,json,statistics
from collections import defaultdict,Counter
import pages,variable,memory
from pages import ROOT
OUT=ROOT.parent/'output'/'61'
def load(n):return json.loads((ROOT/n).read_bytes())
def emit(name,data):
    data=list(data)
    with (OUT/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(data[0]))
        w.writeheader();w.writerows(data)
def group(rows,key):
    groups=defaultdict(list)
    for x in rows:groups[x[key]].append(x)
    return groups
def test(deltas,reps=20000):
    plus=sum(x>0 for x in deltas);minus=sum(x<0 for x in deltas);n=plus+minus
    p=min(1.,2*sum(math.comb(n,k) for k in range(min(plus,minus)+1))/2**n)
    gen=random.Random(61041)
    # Resampling the discrete empirical distribution is equivalent to repeated cluster draws.
    draws=sorted(sum(gen.choices(deltas,k=len(deltas))) for _ in range(reps)) if n else [0]*reps
    return dict(delta=sum(deltas),lower=draws[reps//40-1],upper=draws[reps-1-reps//40],wins=plus,losses=minus,p=p)
def periods(xs,n):
    return [tuple(xs[i:i+4]) for i in range(0,n,4)]
def run_experiment(size):
    which,raw,cap,impl=('batches.json','page.json',4,pages) if size==24 else ('large.json','scale.json',16,variable)
    blocks=load(which);data=load(raw);ids=set();arms=pages.ARMS if size==24 else pages.ARMS[:-1]
    assert len(blocks)==(221 if size==24 else 87)
    for i,x in enumerate(blocks):
        assert x['batch']==i and len(x['year'])==len(x['doi'])==size
        assert all(2020<=v<=2025 for v in x['year'])
        ids.update(x['doi'])
    assert len(ids)==size*len(blocks)
    conditions={(i,c,a) for i in range(len(blocks)) for c in (2021,2023,2025) for a in arms}
    results=[];reference={}
    for row in data:
        i,c,a=row['batch'],row['cut'],row['arm'];conditions.remove((i,c,a))
        x=blocks[i];d=impl.propose(x,c,a,cap if size==24 else 48)
        assert all(d[k]==row[k] for k in d if k!='ns')
        keys=x['doi'];bykey=dict(zip(keys,x['year']))
        ps=periods(keys,size)+periods(sorted(keys),size)
        D={doi for doi,y in bykey.items() if y in (c-1,c)}
        used=set().union(*(set(ps[j]) for j in row['choice']))
        assert D<=used and len(row['choice'])==row['price']
        gold=[j for j,y in enumerate(x['year']) if y>=c]
        if size==24:
            if row['receipt'] is not None:
                assert row['receipt']==[i,row['flags'],gold]
            assert bool(row['receipt'])==(row['price']<=cap)
            if a=='exact':reference[i,c]=row['price']
        elif a=='cover':
            matching={keys[j] for j in row['matching']}
            assert matching<=D and len(matching)==row['price']
            assert all(len(matching.intersection(page))<=1 for page in ps)
            reference[i,c]=len(matching)
        if row['flags'] is not None:
            assert row['flags']==''.join('B' if y>=c else 'A' for y in x['year'])
        results.append(dict(size=size,i=i,topic=x['topic'],cut=c,arm=a,price=row['price'],eligible=int(row['price']<=cap),ns=row['ns'],actual_requests=row['requests'],nonempty=int(bool(gold))))
    assert not conditions
    by_arm=group(results,'arm')
    for r in results:
        p=reference[r['i'],r['cut']]
        assert p<=r['price'] and (r['arm']!='cover' or p==r['price'])
    emit('trace'+str(size),results)
    totals=[];curves=[]
    for a in arms:
        rr=by_arm[a]
        totals.append(dict(size=size,arm=a,N=len(rr),cap=cap,completed=sum(r['eligible'] for r in rr),nonempty=sum(r['eligible']*r['nonempty'] for r in rr),
            planned_pages=sum(r['price'] for r in rr),pages_if_capped=sum(r['price'] for r in rr if r['eligible']),
            plan_us=round(statistics.median(r['ns'] for r in rr)/1000,3)))
        for b in range(0,size//4+1):
            curves.append(dict(size=size,arm=a,budget=b,completed=sum(r['price']<=b for r in rr),n=len(rr)))
    emit('curves'+str(size),curves)
    def paired(arm,what,unit):
        def vector(a):
            g=group(by_arm[a],unit)
            return [sum(r[what] for r in g[k]) for k in sorted(g)]
        s=1 if what=='eligible' else -1
        return [s*(x-y) for x,y in zip(vector('cover'),vector(arm))]
    stats=[]
    for a in ['greedy','pruned','two_step','multi_start']:
        for metric in ['eligible','price']:
            units=['i','topic']
            for k in units:
                d=paired(a,metric,k);stat=test(d)
                stats.append(dict(size=size,arm=a,endpoint=metric,unit=k,**stat,holm=''))
    if size==24:
        v=0
        for j,r in enumerate(sorted([r for r in stats if r['unit']=='i' and r['endpoint']=='eligible'],key=lambda r:r['p'])):
            v=max(v,min(1.,(4-j)*r['p']));r['holm']=v
    emit('paired'+str(size),stats)
    emit('topic'+str(size),[dict(topic=j,requests_saved=p,extra_calls=r) for j,(p,r) in enumerate(zip(paired('multi_start','price','topic'),paired('multi_start','eligible','topic')))])
    return ids,totals
def weighted():
    items=load('batches.json');rows=[]
    for weights in [(1,2),(2,1)]:
        costs=Counter()
        for r in items:
            for c in [2021,2023,2025]:
                fees={}
                for a in pages.ARMS:
                    d=pages.propose(r,c,a,cap=24,weights=weights)
                    assert d['flags']==''.join('B' if y>=c else 'A' for y in r['year'])
                    fees[a]=d['price'];costs[a]+=d['price']
                assert fees['cover']==fees['exact']==min(fees.values())
        rows.extend(dict(cost=':'.join(map(str,weights)),arm=a,units=costs[a]) for a in pages.ARMS)
    emit('weighted',rows)
def reuse():
    prior=memory.load('cases.json');rows=load('reuse.json');jobs=memory.jobs()
    assert len(rows)==len(jobs)==12096
    for r,j in zip(rows,jobs):
        t=prior[j[0]]
        assert dict(memory.preview(t,j),us=r['us'])==r
        r['state']=memory.score(t,j[2],j[1],r['receipt'])[1]
        assert r['state'] in ('exact','blocked','deferred')
    out=[]
    for arm,rs in sorted(group(rows,'arm').items()):
        for event,g in [('all',rs)]+list(sorted(group(rs,'event').items())):
            count=Counter(r['state'] for r in g)
            out.append(dict(arm=arm,event=event,exact=count['exact'],defer=count['deferred'],revoked=count['blocked'],wrong=count['wrong_items']+count['wrong_project'],invalid=count['invalid'],
               requests=sum(bool(r['fields']) for r in g),fields=sum(len(r['fields']) for r in g),rule=sum(r['fetch'] for r in g),
               local_us=round(statistics.median(r['us'] for r in g),2)))
    emit('reuse',out)
def risk():
    src=ROOT.parent/'output'/'60'
    with (src/'transitions.csv').open(encoding='utf8') as f:
        tr=[r for r in csv.DictReader(f) if r['event']=='stable']
    assert len(tr)==288
    def counts(g):
        return [sum(x[k].startswith(token) for x in g) for k in ['before','after'] for token in ['exact','wrong_project']]
    def diff(v):
        a,b,c,d=v
        return 100*(d/(c+d)-b/(a+b))
    a,b,c,d=counts(tr)
    assert (a,b,c,d)==(134,68,172,87)
    per=[counts(v) for v in group(tr,'i').values()]
    gen=random.Random(61041)
    sims=sorted(diff(list(map(sum,zip(*gen.choices(per,k=96))))) for _ in range(20000))
    emit('risk',[dict(fixed=100*b/(a+b),tooltrust=100*d/(c+d),additional=100*(d-b)/(c+d-a-b),difference=diff((a,b,c,d)),lo=sims[499],hi=sims[19499])])
    cc=memory.load('classes.json')
    with (src/'ledger.csv').open(encoding='utf8') as f:
        base={(int(r['i']),r['model'],r['event']):r for r in csv.DictReader(f) if r['arm']=='tooltrust'}
    data=[]
    for (i,m,e),r in base.items():
        a=cc[m]['structured'][i];s=cc[m]['structured10'][i]
        st='stable' if s not in ('-','ASK') and a[0]!=s[0] else 'unstable'
        data.append(dict(i=i,order=st,asked=int(r['reason']=='ready'),target=int(r['project']=='True'),req=int(r['requests']),status=r['status']))
    assert sum(r['asked'] for r in data)==1807
    rows=[]
    for name,g in [('all',data)]+list(group(data,'order').items()):
        n=len(g);asks=sum(r['asked'] for r in g)
        for refusal in [0,.05,.1,.2]:
            for false_yes in [0,.05,.1,.2]:
                for false_no in [0,.05,.1,.2]:
                    exact=sum(r['status']=='exact' for r in g)*(1-refusal)*(1-false_no)
                    wrong=sum(r['status']=='wrong_project' for r in g)*(1-refusal)*false_yes
                    reads=(1-refusal)*sum(r['req']*((1-false_no) if r['target'] else false_yes) for r in g)
                    for rate in [0,1,5]:
                        rows.append(dict(group=name,n=n,refusal=refusal,false_yes=false_yes,false_no=false_no,asks=asks,
                                         exact=round(exact,4),wrong=round(wrong,4),discovery=round(reads,4),
                                         ask_cost=rate,cost=round(rate*asks+reads,4)))
    emit('feedback',rows)
if __name__=='__main__':
    if not __debug__:raise RuntimeError('Assertions required')
    OUT.mkdir(exist_ok=True,parents=True)
    for manifest in ('lock.sha256','confirm.sha256'):
        for line in (ROOT/manifest).read_text().splitlines():
            h,k=line.split('  ')
            assert hashlib.sha256((ROOT/k).read_bytes()).hexdigest()==h,k
    a,x=run_experiment(24)
    b,y=run_experiment(96)
    assert not a&b
    emit('totals',x+y);weighted();reuse();risk()
    print('Verified 4641 page imports/deferrals, 12096 reuse trials, 1566 decisions. Distinct DOI:',len(a|b))

