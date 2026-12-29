"""Secondary audits on already frozen transactions. These are not additional runs."""
from audit import *
def run():
    out.mkdir(exist_ok=True,parents=True)
    cc=load('classes.json');cases=load('cases.json')
    if not __debug__:raise RuntimeError('Enable Python assertions')
    counts=[]
    for key in ['fixed','models']:
        data=evaluate(cases,cc,key,load(key+'.json'))
        for _,g in group([r for r in data if r['model']!='host'],'i','event','model','fmt','swap').items():
            d={r['arm']:r for r in g}
            for arm in ['engineering','minimal']:
                assert d[arm]['status']==d['tooltrust']['status']
                assert d[arm]['fields']>=d['tooltrust']['fields'] and d[arm]['requests']>=d['tooltrust']['requests']
            assert d['minimal']['queries']==d['tooltrust']['queries']
        counts+=list(summary(data,'fmt','arm'))
    emit('all_arms',counts)
    # Check equality of committed states across arms, not just total success counts.
    for n in ('fixed','models'):
        evidence=load(n+'.json')
        receipts=defaultdict(dict)
        for i,m,fmt,sw,ev,arm,a,r,*_ in evidence:
            if m!='host':receipts[i,m,fmt,sw,ev,a][arm]=r
        assert all(d['tooltrust']==d['engineering']==d['minimal'] for d in receipts.values())
        print(n,len(receipts),'matched inputs with identical submitted states')
    results=[]
    usage=load('usage.json')
    for m,v in cc.items():
        for mode in ('structured','plain'):
            times=[r[3] for r in usage if r[0]==m and r[2]==mode]
            assert len(times)==96
            results.append(dict(model=m,mode=mode,n=96,ask=v[mode].count('ASK'),invalid=v[mode].count('-'),
               median_ms=stats.median(times),completion_tokens=sum(r[4] for r in usage if r[0]==m and r[2]==mode)))
    emit('usage',results)
    with (out/'fixed.csv').open() as f:print('Fixed arms',len(list(csv.DictReader(f))))
    # Independent check of the expected edit and request lower bound for the fixed-proposal test.
    for r in load('fixed.json'):
        i,m,fmt,sw,event,arm,a,receipt,why,queries=r[:10]
        if arm!='tooltrust' or m=='host':continue
        if event in ('rule_offline','unverified'):assert not receipt and not queries;continue
        t=cases[i];cut=t['cuts'][t['goal']]
        if event=='rule':cut=2021+(cut-2019)%6
        d=sum(y//2*2+1==cut for _,y in t['source'][1:])
        enc=int('binding' in event)
        minimum=max(enc,d)
        assert len(queries)==(d+enc if minimum<=1 else 0)
        assert bool(receipt)==(minimum<=1 and 'revoked' not in event)
    print('Closed form and paired terminal states PASS')
if __name__=='__main__':run()
