from core import *
import csv,time,gc
sys.path.insert(1,str(src.parent/'Study79'))
from planner import policy,dispatch
from controls import catalog,payload
out=P(sys.argv[1])
tools=P(sys.argv[2])
frozen=[*src.glob('*.py'),src/'protocol.md',src/'runtime.json',out/'generation-lock.json',out/'Gemma.jsonl',out/'Qwen.jsonl',*[src.parent/'Study79'/x for x in ('rank.py','weighted.py','controls.py','variable.py')]]
for name,h in load(out/'generation-lock.json').items():
    assert sha(next(p/name for p in [out,src] if (p/name).is_file()))==h
save(out/'scoring.json',{f.name:sha(f) for f in frozen})
def data(s):
    if s==81:return load(out/'input.json')
    return load(P('robust' if s==80 else 'input')/f'{s}.json')
def previous(s):
    if s==81:return load(out/'memory.json')
    path=P('robust' if s==80 else 'results')/'old.sqlite'
    with sqlite3.connect(path.resolve().as_uri()+'?mode=ro',uri=True) as c:
        return {int(k.split('/')[-1]):dict(order=json.loads(value)) for k,value,note in c.execute('select * from reports') if note is None and (s==80 or k.startswith(str(s)+'/'))}
def run_one(s,i,x,mem):
    z=mem['order']
    assert z==sorted((j for j,v in enumerate(x['rows']) if v[2]>=10),key=lambda j:(-x['rows'][j][2],j))
    if s==81:
        assert dispatch(mem,x['commits'])=='ties'
        assert dispatch(dict(mem,sort='churn_desc'),x['commits'])=='ordinary'
        assert dispatch(mem,[])==dispatch(dict(mem,sort=None),x['commits'])=='hold'
    pages=catalog(x)
    prices=[len(enc([[j,'00000000'] for j in page])) for page in pages]
    def read(j):return [(a,int(y)) for a,y in json.loads(payload(x,pages[j]))]
    output={}
    for ties in [False,True]:
        start=time.perf_counter_ns()
        plans,query,L,d,best=policy(z,pages,prices,ties)
        elapsed=(time.perf_counter_ns()-start)/1e6
        modes=['portfolio','exact','joint','mean'] if ties else ['portfolio','exact']
        for m in modes:
            results=[]
            for b in range(L,len(z)+1):
                # Two public constant transformed levels, not actual years/counts.
                canonical={a:((20 if j<b else 10)+d[-1]-d[j]) for j,a in enumerate(z)}
                sel,seq=query(m,lambda p:[(item,canonical.get(item,0)) for item in pages[p]])
                assert sel==sorted(z[:b])
                results.append(sum(prices[p] for p in seq))
            assert max(results)==plans[m][0],(i,m,results,plans[m])
            if m=='joint':assert sum(results)==plans[m][1]
            sel,seq=query(m,read)
            assert sel==[j for j,v in enumerate(x['rows']) if v[2]>=20]
            cost=sum(prices[p] for p in seq)
            assert cost<=max(results)
            arm=m if ties else 'ordinary_'+m
            output[arm]=(max(results),seq,prices)
            writer.writerow([s,i,x['repo'],len(z),L,arm,best,max(results),sum(results),cost,len(seq),round(elapsed,4),json.dumps(seq)])
    return output,pages
alljobs={}
with (out/'scores.csv').open('x',newline='') as f:
    writer=csv.writer(f)
    writer.writerow('source i repo old_n known arm base reserve total paid pages all_planners_ms sequence'.split())
    for s in [81,71,74,78,80]:
        mem=previous(s)
        for i,x in enumerate(data(s)):
            alljobs[s,i]=run_one(s,i,x,mem[i])
            if i%15==0:gc.collect()
        print(s,'verified',flush=True)
def targets():
    w=data(81);mem=previous(81)
    for m in models:
        prompts={(x['i'],x['cat'],x['intent']):x for x in jobs(w,mem,m) if x['mode']=='annotated'}
        for row in map(json.loads,(out/(m+'.jsonl')).read_text().splitlines()):
            i,a,t=row['i'],row['cat'],row['intent']
            assert row['prompt']==prompts[i,a,t]['prompt'] and row['model']==m
            q=(i%2)^row['order']^int(row['answer']=='B') if row['answer'] in ('A','B') else None
            yield 81,i,q,(i%2)^t,m,a,t
    for n,i,c,a,rev,p,*_ in load(P('input/targets71.json')):
        if a=='tt' and not rev and c!='supplied':yield 71,i,p,((i//2+i//16)%2)^int(c=='switch'),'archived',c,-1
    for r in load(P('input/targets78.json')):
        if r['arm']=='relative' and r['intent']!=2:yield 78,r['i'],r['proposal'],r['goal'],r['model'],r['cat'],r['intent']
arms=['ordinary_portfolio','portfolio','exact','joint']
cmd=cli(tools,False)
path=out/'new.sqlite'
assert not path.exists()
tasks=list(targets())
assert len(tasks)==996+6*len(data(81))
db=sqlite3.connect(path)
db.executescript("""
create table reports(id text primary key, selection text,note text);
create table grants(id text primary key,epoch int);
""")
db.executemany("insert into reports values(?,'previous','pending')",[(f'{t}/{q}',) for t in range(2*len(tasks)*len(arms)) for q in range(2)])
db.execute('insert into grants select id,1 from reports')
for op in ['insert','update']:
    db.execute('create trigger check_'+op+' before '+op+" on reports when coalesce((select epoch from grants where id=new.id),0)<>1 begin select raise(abort,'stale');end")
db.commit()
X={s:data(s) for s in (81,71,78)}
with (out/'receipts.csv').open('x',newline='') as f:
    log=csv.writer(f)
    log.writerow('key source i model catalog intent arm nomination goal status bytes'.split())
    for j,(s,i,q,g,m,c,t) in enumerate(tasks):
        x=X[s][i]
        plans,pages=alljobs[s,i]
        mem=previous(s)[i]
        z=mem['order']
        for a,arm in enumerate(arms):
            k=(j*len(arms)+a)*2
            bound,seq,prices=plans[arm]
            paid=0
            if q!=g:status='veto'
            elif bound>512:status='budget'
            else:
                # Deterministic replay of the adaptive path; reconstruct the
                # answer from only that path, with a fresh proof of uniqueness.
                low={v:10 for v in z}
                high={v:99999999 for v in z}
                for pg in seq:
                    body=payload(x,pages[pg]);paid+=len(body)
                    for v,y in json.loads(body):
                        if v in low:low[v]=high[v]=int(y)
                for u,v in zip(z,z[1:]):
                    high[v]=min(high[v],high[u]-int(u>v and not arm.startswith('ordinary')))
                for u,v in reversed(list(zip(z,z[1:]))):
                    low[u]=max(low[u],low[v]+int(u>v and not arm.startswith('ordinary')))
                assert all(low[v]<=high[v] and (low[v]>=20 or high[v]<20) for v in z)
                selection=sorted(v for v in z if low[v]>=20)
                assert paid<=bound
                status=cmd(path,f'{k}/{q}',selection,False)
                assert status=='ok'
                db.execute('update grants set epoch=2 where id=?',(f'{k+1}/{q}',));db.commit()
                assert cmd(path,f'{k+1}/{q}',selection,False)=='blocked'
            log.writerow([k,s,i,m,c,t,arm,q,g,status,paid])
        if j%150==0:print(j,flush=True);gc.collect()
db.close()

