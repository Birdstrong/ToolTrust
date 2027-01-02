"""Add a witness to the archived unit-cost solver. Retain all original instances and covers."""
import sys,json,random,time,statistics,inspect
from pathlib import Path
if not __debug__:raise SystemExit('enable asserts')
sys.path.insert(0,str(Path(sys.argv[1]).resolve()/'Study65'))
import solve65 as old
from solve65 import setup,v,choose
def unit(ms,left):
    n=len(ms)//2
    right={}
    for j in range(n,n+n):
        x=ms[j]&left
        while x:
            bit=x&-x;right[bit]=j-n;x^=bit
    adj=[[] for _ in range(n)]
    for i in range(n):
        x=ms[i]&left
        while x:
            bit=x&-x;adj[i].append(right[bit]);x^=bit
    match=[-1]*n
    def augment(i,seen):
        for j in adj[i]:
            if seen[j]:continue
            seen[j]=1
            if match[j]<0 or augment(match[j],seen):
                match[j]=i
                return True
        return False
    roots=[]
    for i in range(n):
        if not adj[i] or not augment(i,bytearray(n)):roots.append(i)
    reach=set(roots);rs=set()
    for i in roots:
        for j in adj[i]:
            if j in rs:continue
            rs.add(j)
            if match[j] not in reach:
                reach.add(match[j]);roots.append(match[j])
    plan=[i for i in range(n) if i not in reach]+[n+j for j in sorted(rs)]
    return plan,[(i,n+j) for j,i in enumerate(match) if i>=0]
def leaf(ms,left):
    n=len(ms)//2
    chosen=[];cert=[]
    while left:
        for i,m in enumerate(ms):
            e=m&left
            if e.bit_count()!=1:continue
            j=next(k for k in (range(n,2*n) if i<n else range(n)) if ms[k]&e)
            break
        else:break
        chosen.append(j);cert.append((min(i,j),max(i,j)));left&=~ms[j]
    if not left:return chosen,cert,len(cert)
    chosen+=v.plan('multi_start',ms,[1]*len(ms),left)
    k=len(cert)
    while left:
        e=left&-left
        a=next(j for j in range(n) if ms[j]&e)
        b=next(j for j in range(n,2*n) if ms[j]&e)
        cert.append((a,b));left&=~(ms[a]|ms[b])
    return chosen,cert,k
def verify(ms,left,cover,witness):
    n=len(ms)//2
    used=set();need=left
    for i in cover:
        assert 0<=i<len(ms)
        need&=~ms[i]
    assert not need and len(set(cover))==len(cover)
    for i,j in witness:
        assert 0<=i<n<=j<2*n and ms[i]&ms[j]&left and i not in used and j not in used
        used.update((i,j))
    return len(witness)==len(cover),len(witness)>16
def run(bench):
    rows,work,_=setup(True)
    rng=random.Random(91117)
    result=[]
    for t in work:
        r=rows[t['batch']];ms=v.masks(v.pages(r));need=v.missing([y//2*2 for y in r['year']],t['cut'])
        plan,w=unit(ms,need)
        lp,lw,k=leaf(ms,need)
        assert plan==old.unit_cut(ms,need) and lp==choose('leaf',ms,[1]*len(ms),need)
        assert len(lp)==len(plan) and verify(ms,need,plan,w)[0]
        verify(ms,need,lp,lw)
        checks={'base':lambda:old.unit_cut(ms,need),'unit':lambda:unit(ms,need),'leaf':lambda:leaf(ms,need),'check':lambda:verify(ms,need,plan,w)}
        samples={a:[] for a in checks}
        if bench:
            for rep in range(22):
                order=list(checks);rng.shuffle(order)
                for a in order:
                    f=checks[a];start=time.perf_counter_ns();f();dt=time.perf_counter_ns()-start
                    if rep:samples[a].append(dt)
        result.append(dict(id=t['id'],plan=plan,matching=w,leaf_plan=lp,leaf_match=lw,reductions=k,bytes=len(json.dumps(w,separators=(',',':')).encode()),ns=samples))
    return result
if __name__=='__main__':
    result=run(True)
    Path(sys.argv[2]).open('x').write(json.dumps(result,separators=(',',':')))
    for a in ['base','unit','leaf','check']:print(a,statistics.median(statistics.median(x['ns'][a]) for x in result)/1000)

