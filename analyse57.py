"""Post hoc read-only breakdown of Study56. Run with Python 3.10+."""
from pathlib import Path
from csv import DictReader
from math import comb
root=Path(__file__).resolve().parent/'Study56'
def read(f):
    with (root/f).open(encoding='utf-8-sig') as handle:
        return list(DictReader(handle))
def cp(k,n):
    # Central exact binomial interval by inversion of P(X <= x).
    def q(x,target):
        a,b=0.,1.
        for _ in range(60):
            p=(a+b)/2
            s=sum(comb(n,j)*p**j*(1-p)**(n-j) for j in range(x+1))
            if s>target: a=p
            else: b=p
        return 100*(a+b)/2
    return (0 if k==0 else q(k-1,.975),100 if n==k else q(k,.025))
rows=read('scored.csv')
by={(r['model'],int(r['i']),r['branch'],r['arm']):r for r in rows}
assert len(by)==len(rows)==25200
pred=read('predictions.csv')
models=['Qwen','Gemma','Llama']
def states(m,b,a):
    return [int(by[m,i,b,a]['exact']) for i in range(240)]
print("Model format/project/raw (% of all primary), fixed/targeted, gains, losses, share helped and pointwise 95% exact interval (%)")
for m in models:
    p=[r for r in pred if r['model']==m and r['swap']==r['flip']=='0']
    assert len(p)==len({r['i'] for r in p})==240
    f,t=(states(m,'live',a) for a in ['first','scoped'])
    g=sum(v>u for u,v in zip(f,t))
    l=sum(v<u for u,v in zip(f,t))
    assert l==0
    print(m,*['%.2f'%(100*sum(int(r[key]) for r in p)/240) for key in ['parsed','right','call']],sum(f),sum(t),g,l,'%.2f'%(100*g/240),*(round(v,2) for v in cp(g,240)))
print("Branch, method, denominator, exact, wrong, fetches, reads")
for b in ['live','interface_off','revised','revised_off','revoked']:
    for a in ['direct','whole','first','bounds','scoped','verify','auto']:
        if a=='auto':
            for i in range(240):
                for k in ['exact','wrong','fetch','reads','held','adds','blocked','positive']:
                    assert len({by[m,i,b,a][k] for m in models})==1
        rr=[by[m,i,b,a] for m in (models[:1] if a=='auto' else models) for i in range(240)]
        print(b,a,len(rr),*[sum(int(r[k]) for r in rr) for k in ['exact','wrong','fetch','reads']])

