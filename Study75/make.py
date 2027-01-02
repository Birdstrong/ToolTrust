from pathlib import Path as P
import json,sys,random,hashlib,subprocess as sp
from collections import Counter
def load(p):return json.loads(P(p).read_bytes())
def sha(p):return hashlib.sha256(P(p).read_bytes()).hexdigest()
def prices(r,ids,n):
    # Payload = compact JSON array of [stable ordinal, eight-digit count] rows.
    c=Counter()
    for i in ids:
        u,v,x=r[i]
        b=len(str(i))+14
        c[u]+=b;c[v]+=b
    return {q:w+1 for q,w in c.items()}
def write(f,name,n,edges,states,rep=12):
    print(name,n,len(edges),len(states),rep,file=f)
    for i,j in edges:print(i,j,file=f)
    prev=set();old={}
    for active,w in states:
        diff=sorted((v,w.get(v,0)) for v in w.keys()|old.keys() if w.get(v,0)!=old.get(v,0))
        off=sorted(prev-active);on=sorted(active-prev)
        print(len(off),len(on),len(diff),*off,*on,*(i for pair in diff for i in pair),file=f)
        prev=active;old=w
def git():
    for name,rev in load('history.json').items():
        idx={}; rows=[]
        for j,(h,files) in enumerate(rev):
            for p,x in files:
                rows.append((j,idx.setdefault(p,len(idx)),x))
        n=max(len(rev),len(idx))
        rows=[(a,b+n,x) for a,b,x in rows]
        states=[]
        for k in range(257):
            ids=[i for i,(a,b,x) in enumerate(rows) if k<=a<k+128]
            states.append(({i for i in ids if rows[i][2]>=10},prices(rows,ids,n)))
        yield name,2*n,[(a,b) for a,b,x in rows],states
def lit():
    for r in load('cohort.json'):
        assert len(r['doi'])==96
        order=sorted(range(96),key=r['doi'].__getitem__)
        edges=[(i//4,24+order.index(i)//4) for i in range(96)]
        w={v:len(json.dumps([[r['doi'][i],2000] for i,e in enumerate(edges) if v in e],separators=(',',':')).encode()) for v in range(48)}
        active={i for i,y in enumerate(r['year']) if y//2==1011}
        yield 'topic%d_%d'%(r['topic'],r['batch']),48,edges,[(active&set(range(t,t+48)),w) for t in range(49)]
def stress():
    for m in (100,1000,10000,50000,100000):
        rng=random.Random(75019+m);q=list(range(m));rng.shuffle(q);n=m//4
        e=[(i//4,n+q[i]//4) for i in range(m)]
        w={j:rng.randrange(1,65) for j in range(2*n)}
        base=set(rng.sample(range(m),m//2))
        for pct in (0,1,5,10,25,50,100):
            a=base;states=[(a,w)]
            for _ in range(6):
                a=a.symmetric_difference(rng.sample(range(m),m*pct//100))
                states.append((a,w))
            yield 'n%d_p%d'%(m,pct),2*n,e,states
def tests():
    rng=random.Random(147)
    for i in range(100):
        n=rng.randint(2,50);m=n*4
        edges=[(rng.randrange(n),n+rng.randrange(n)) for _ in range(m)]
        states=[];w={j:rng.randint(1,60) for j in range(2*n)}
        a=set(rng.sample(range(m),m//2))
        for z in range(80):
            states.append((a,w))
            a=a.symmetric_difference(rng.sample(range(m),rng.choice([0,1,2,3,m//4])))
            w=dict(w)
            for _ in range(rng.randrange(4)):w[rng.randrange(2*n)]=rng.randint(1,60)
        yield 'fuzz'+str(i),2*n,edges,states
if __name__=='__main__':
    if sys.argv[1]=='test':
        with open('test.in','w') as f:
            for spec in tests():write(f,*spec,3)
    else:
        files=['protocol.md','repair.cpp','repair.exe','history.json','cohort.json','collect.py','make.py','stats.py','design.json']
        for file,h in load('design.json').items():
            if P(file).exists():assert h==sha(file)
        with open('lock.json','x') as f:json.dump({p:sha(p) for p in files},f,indent=2)
        for group in (git,lit,stress):
            fn=group.__name__
            with open(fn+'.in','x') as f:
                for spec in group():write(f,*spec,3 if group==stress else 12)
            sp.run([str(P('repair.exe').resolve()),fn+'.in',fn],check=True)

