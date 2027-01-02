from dev import *
from adaptive import necessary
from fast import sweep,adaptive,trim
from core import cli,save,sha,load,src
from planner import dispatch
from controls import payload
import random,gc,csv,sqlite3,platform
out,base=map(P,sys.argv[1:3])
for f in ('generation-lock','design'):
    for n,h in load(out/(f+'.json')).items():
        assert sha(next(p/n for p in [out,src] if (p/n).is_file()))==h
files=[src.parent/'Study81/planner.py',*[src.parent/'Study79'/s for s in ['controls.py','variable.py','weighted.py','rank.py']],*[out.parent/'trial82'/n for n in ['input.json','memory.json']],out/'generation-lock.json']
save(out/'timing-lock.json',{p.parent.name+'/'+p.name:sha(p) for p in files})
save(out/'platform.json',dict(python=sys.version,cpu=platform.processor(),timer=time.get_clock_info('perf_counter').resolution))
def solve(tag,tail,pages,w):
    hits,pts=index(tail,pages,w)
    if tag=='proposed':hits,pts=trim(hits,pts,w)
    primary=lazy if tag=='heap' else sweep if tag in ('proposed','early') else plain
    C,_=primary(hits,w,None)
    if tag=='floor':return C,None,None
    sub=adaptive if tag in ('proposed','residual') else necessary
    opt,fn=sub(C,w,pts,hits,tag=='necessary')
    return C,opt,fn
def paths(k,w,piv,fn,budget):
    for z in range(k+1):
        l=0;r=k;used=0
        while l<r:
            p=fn(l,r,budget-used)[1]
            assert p>=0
            used+=w[p]
            before=l,r
            for v in piv[p]:
                if v<z:l=max(l,v+1)
                else:r=min(r,v)
            assert (l,r)!=before and used<=budget and l<=z<=r
        yield used
def replay(fn,budget,x,pg,w,tail,order):
    d,L=limits(order)
    inv={v:j for j,v in enumerate(tail)}
    left=low=used=0
    r=high=len(tail)
    seq=[]
    from bisect import bisect_right
    rem=budget
    while left<r:
        _,p=fn(left,r,rem)
        rem-=w[p]
        if any(low<=inv[q]<high for q in pg[p] if q in inv):
            b=payload(x,pg[p])
            assert len(b)==w[p]
            used+=len(b)
            seq.append(p)
            for v,y in json.loads(b):
                if v in inv:
                    j=inv[v]+L
                    value=int(y)+d[j]-20
                    low=max(low,bisect_right(d,value,0,j+1)-L)
                    high=min(high,bisect_right(d,value,j)-L)
        for v in pg[p]:
            if v in inv:
                j=inv[v]
                if j<low:left=max(left,j+1)
                elif j>=high:r=min(r,j)
        assert low<=high and left<=r and rem>=0
    assert left==low==high
    return sorted(order[:L+low]),seq,used
tags=['scan','heap','necessary','early','residual','proposed','floor']
rng=random.Random(83057)
cmd=cli(base/'Run71',False)
path=out/'new.sqlite'
assert not path.exists()
with sqlite3.connect(path) as db:
    db.executescript("""create table reports(id text primary key,selection text,note text);
    create table grants(id text primary key,epoch int);
    create trigger protect before insert on reports when (select epoch from grants where id=new.id)<>1 begin select raise(abort,'stale');end;""")
# Seed the original records before invalidating the stale replicas.
with (out/'costs.csv').open('x',newline='') as f,(out/'timings.csv').open('x',newline='') as g:
    costs=csv.writer(f);tim=csv.writer(g)
    costs.writerow('source i repo tail reserve uniform_sum paid seq'.split())
    tim.writerow('source i repo block arm ns_total'.split())
    for s,directory in [(83,out),(82,out.parent/'trial82')]:
        wins=load(directory/'input.json')
        memory=load(directory/'memory.json')
        for i,(x,mem) in enumerate(zip(wins,memory)):
            order,tail,pg,w=case(x)
            assert dispatch(mem,x['commits'])=='ties' and mem['order']==order
            expected,query,*_=policy(order,pg,w)
            base_sel,base_seq=query('joint',lambda p:[(a,int(y)) for a,y in json.loads(payload(x,pg[p]))])
            C0=None
            for tag in tags:
                C,opt,fn=solve(tag,tail,pg,w)
                if C0 is None:C0=C
                assert C0==C
                if tag=='floor':continue
                bound=C[0][-1]
                assert (bound,opt[0])==expected['joint']
                costs_t=list(paths(len(tail),w,index(tail,pg,w)[1],fn,bound))
                assert max(costs_t)==bound and sum(costs_t)==opt[0]
                ids,seq,paid=replay(fn,bound,x,pg,w,tail,order)
                assert ids==base_sel==[j for j,v in enumerate(x['rows']) if v[2]>=20]
                assert seq==base_seq,(s,i,tag,seq,base_seq)
            costs.writerow([s,i,x['repo'],len(tail),bound,opt[0] if opt else expected['joint'][1],paid,json.dumps(seq)])
            for b in range(21):
                seq0=tags.copy();rng.shuffle(seq0)
                gc.collect(0)
                gc.disable()
                try:
                    for a in seq0:
                        t=time.perf_counter_ns()
                        for _ in range(3):solve(a,tail,pg,w)
                        dt=time.perf_counter_ns()-t
                        tim.writerow([s,i,x['repo'],b,a,dt])
                finally:gc.enable()
            gc.collect()
            keys=[f'{s}/{i}/{e}/{q}' for e in (0,1) for q in (0,1)]
            with sqlite3.connect(path) as db:
                db.executemany("insert into reports values(?,'previous','pending')",[(k,) for k in keys])
                db.executemany("insert into grants values(?,?)",[(k,1+int(k.split('/')[2])) for k in keys])
            assert bound<=512
            for event in (0,1):
                assert cmd(path,f'{s}/{i}/{event}/{mem["queue"]}',ids,False)==('ok' if not event else 'blocked')
            if i%10==0:print(s,i,flush=True)

