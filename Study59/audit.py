"""Run from a checkout with an unoptimized Python. Output under output/59."""
from experiment import *
from collections import Counter, defaultdict
import math,statistics as stats,os
out=ROOT.parent/'output/59'
def emit(name,rows):
    rows=list(rows)
    with (out/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def group(data,*keys):
    buckets=defaultdict(list)
    for r in data:buckets[tuple(r[k] for k in keys)].append(r)
    return buckets
def summary(data,*keys):
    for key,g in sorted(group(data,*keys).items()):
        c=Counter(x['status'] for x in g);n=len(g)
        illegal=sum('revoked' in r['event'] for r in g)
        assert c['invalid']+c['blocked']==illegal
        result=dict(zip(keys,key))
        result.update(legal=n-illegal,exact=c['exact'],wrong_project=c['wrong_project'],wrong_items=c['wrong_items'],
                     deferred=c['deferred'],adverse=illegal,invalid=c['invalid'],
                     gate_refusal=sum(x['reason']=='ready' and x['status']=='blocked' for x in g))
        for k in ('requests','fields','fetch'):result[k]=sum(r[k] for r in g)
        result.update(median_us=stats.median(r['us'] for r in g),total_ms=round(sum(r['us'] for r in g)/1000,2),
                      policy_ns=stats.median(r['ns'] for r in g))
        yield result
def paired(data,base,measure):
    def value(r):return int(r['status']==measure) if measure=='exact' else r[measure]
    h=group(data,'i')
    assert len(h)==96
    d=[]
    for i,g in sorted(h.items()):
        a,b=([value(r) for r in g if r['arm']==arm] for arm in ('tooltrust',base))
        assert len(a)==len(b)>0
        d.append(sum(a)-sum(b))
    rng=random.Random(59271)
    sims=sorted(sum(rng.choices(d,k=96)) for _ in range(20000))
    lo,hi=sims[499],sims[19499]
    plus=sum(x>0 for x in d);minus=sum(x<0 for x in d)
    p=min(1,2*sum(math.comb(plus+minus,i) for i in range(min(plus,minus)+1))/2**(plus+minus))
    return dict(control=base,measure=measure,delta=sum(d),lo=lo,hi=hi,positive=plus,negative=minus,p=p)
def legacy():
    folder=ROOT.parent/'Study56'
    sys.path.insert(0,str(folder))
    import decision as d
    d.cards=json.loads((folder/'cards.json').read_bytes())
    tasks=json.loads((folder/'tasks.json').read_bytes())
    old=json.loads((folder/'classes.json').read_bytes())
    failures=Counter()
    for m,answers in old.items():
        for i,t in enumerate(tasks):
            action=d.act(t,m,'live','scoped',answers[i*4])
            failures[m,action['reason']]+=1
            if action['reason']=='budget':
                assert all(x[2]//2*2<t['cut'][t['goal']]<=x[2]//2*2+1 for x in t['pair'])
    print('Prior study',failures)
    emit('prior', [dict(model=m,reason=r,n=v) for (m,r),v in sorted(failures.items())])
    arms=group(list(csv.DictReader((ROOT.parent/'Trial/outcomes.csv').open())),'arm','condition')
    emit('trial',[dict(arm=a,event=e,n=len(g),**{k:sum(int(r[k]) for r in g) for k in ('exact','wrong','held','commit')}) for (a,e),g in sorted(arms.items())])
    # Fixed candidates, fixed release test. Vary only the ability to rebind.
    sys.path.insert(0,str(ROOT.parent/'Replay'))
    from run_placement import act
    records=json.loads((ROOT.parent/'Replay/inventory.json').read_bytes())
    totals=Counter()
    for r in records:
        for policy in ('011','111'):
            v,n=act(list(itertools.product(*r['mat'])),lambda j:r['obs'][j],[x//3 for x in r['sizes']],r['prior'],policy,1)
            gold=''.join('B' if 3*x>size else 'A' for x,size in zip(r['obs'],r['sizes']))
            totals[policy,'reads']+=n
            totals[policy,('exact' if v==gold else 'wrong' if v else 'deferred')]+=1
    print('Same candidates',totals)
    emit('constant_pool',[dict(policy=k,**{m:totals[k,m] for m in ['exact','wrong','deferred','reads']}) for k in ('011','111')])
def main():
    out.mkdir(exist_ok=True,parents=True)
    if not __debug__:raise RuntimeError('Enable Python assertions')
    for f in ['design','score']:
        for line in (ROOT/(f+'.sha256')).read_text().splitlines():
            h,path=line.split('  ')
            assert hashlib.sha256((ROOT/path.replace(chr(92),'/')).read_bytes()).hexdigest().upper()==h
    cases=load('cases.json');cc=load('classes.json')
    assert len(cases)==96 and len(set(x[0] for t in cases for x in t['source']))==288
    fixed=evaluate(cases,cc,'fixed',load('fixed.json'))
    generated=evaluate(cases,cc,'models',load('models.json'))
    assert len(fixed)==20736 and len(generated)==41472
    print('Cases and receipts',len(fixed),len(generated))
    emit('fixed',summary(fixed,'model','arm'))
    emit('events',summary(fixed,'model','arm','event'))
    emit('strata',summary(fixed,'model','arm','mask','swap'))
    emit('model_events',summary(generated,'model','fmt','arm','event','swap'))
    emit('failures',(dict(model=m,fmt=fmt,arm=a,event=e,reason=z,status=s,n=len(g))
        for (m,fmt,a,e,z,s),g in group(fixed+generated,'model','fmt','arm','event','reason','status').items()))
    control=[r for r in fixed if r['model']=='fixed']
    main=[r for r in generated if r['event']=='stable' and not r['swap']]
    emit('primary',summary(main,'fmt','arm'))
    emit('primary_by_model',summary(main,'model','fmt','arm'))
    pairs=[]
    for label,data in [('fixed',control),('structured',[r for r in main if r['fmt']=='structured'])]:
        for base,metric in [('engineering','exact'),('engineering','requests'),('engineering','fields'),('minimal','exact'),('minimal','fields'),('fixed','exact')]:
            pairs.append(dict(stage=label,**paired(data,base,metric)))
    emit('pairs',pairs)
    diagnostic=[]
    for m,v in cc.items():
        for fmt in ['plain','structured']:
            vals=[]
            for t in cases:
                i=t['i'];a=v[fmt][i]
                valid=a not in ('ASK','-')
                correct=valid and int(a[0])==1+(t['goal']^t['order'])
                flags=[]
                if fmt=='structured':
                    for s,f in ((1,0),(0,1),(1,1)):
                        b=v[fmt+str(s)+str(f)][i]
                        flags.append(b not in ('ASK','-') and int(b[0])==1+(t['goal']^t['order']^s^f))
                vals.append([valid,correct,*flags,correct and all(flags)])
            nums=list(map(sum,zip(*vals)))
            diagnostic.append(dict(model=m,fmt=fmt,calls=nums[0],ask=v[fmt].count('ASK'),invalid=v[fmt].count('-'),project=nums[1],order=nums[2] if fmt=='structured' else '',flip=nums[3] if fmt=='structured' else '',both=nums[4] if fmt=='structured' else '',all4=nums[-1] if fmt=='structured' else ''))
    emit('models',diagnostic)
    # Exploratory abstention. Only the swapped order of the SAME goal is available to the runtime.
    checks=[]
    for r in main:
        if r['fmt']!='structured' or r['arm']!='tooltrust':continue
        v=cc[r['model']];i=r['i']
        a,b=v['structured'][i],v['structured10'][i]
        consistent=all(x not in ('-','ASK') for x in [a,b]) and a[0]!=b[0]
        for how in ['single','order','lazy_order']:
            hold=how!='single' and not consistent
            checks.append(dict(method=how,model=r['model'],i=i,status='deferred' if hold else r['status'],
                       extra=int(how=='order' or (how=='lazy_order' and r['reason']=='ready')),
                       reads=r['requests'] if not hold or how=='single' else 0))
    emit('order_control',(dict(method=h,model=m,additional=sum(r['extra'] for r in g),**{k:sum(r['status']==k for r in g) for k in ('exact','wrong_project','deferred')})
        for (h,m),g in group(checks,'method','model').items()))
    git=[]
    for n in ('local','target'):
        g=load('git_'+n+'.json')
        for method in ('target','manual','contract'):
            rows=[r for r in g['rows'] if r[2]==method]
            assert len(rows)==20 and all(r[3]==(r[1] in ('stable','unrelated') or method=='target' and r[1] in ('revoke','schema')) for r in rows)
            git.append(dict(version=g['version'],explicit=g['explicit'],method=method,valid=sum(r[3] for r in rows if r[1] in ('stable','unrelated')),invalid=sum(r[3] for r in rows if r[1] not in ('stable','unrelated')),median_us=stats.median(r[4] for r in rows)))
    emit('git',git)
    legacy()
    print('PASS',out)
if __name__=='__main__':main()
