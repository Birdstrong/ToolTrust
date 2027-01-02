"""Post hoc analyses on archived proposals. Run python -B analysis86.py PATH_TO_CORE."""
import csv, sys, json, random, hashlib, sqlite3
from pathlib import Path
from collections import Counter,defaultdict
from statistics import quantiles
if not __debug__: raise SystemExit('Assertions required')
here=Path(__file__).resolve().parent
dest=here/'out'
dest.mkdir(exist_ok=True)
def read(name):
    with (here/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(name,head,rows):
    with (dest/(name+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
detail=read('detail.csv')
def arm(pol):
    return {(int(r['window']),r['scenario']):r for r in detail if r['policy']==pol and r['revoked']=='0' and r['scenario']!='supplied'}
a,b,g=map(arm,['fixed_open','exact_open','tt'])
assert a.keys()==b.keys()==g.keys() and len(b)==624
def risk(counts):
    n,i,w,j,v=counts
    c0,c1=i/n,j/n
    e0,e1=w/i,v/j
    k=(c1-c0)*e0
    m=c1*(e1-e0)
    assert abs(k+m-(v-w)/n)<1e-10
    return [100*x for x in (k,m,k+m,(c1-c0)*e1,c0*(e1-e0))]
pairs=read('paired_proposals.csv')
assert len(pairs)==len({(r['system'],r['unit'],r['slot']) for r in pairs})==912
report=[]
for sysname,k in [('PaperMind',96),('sqlite-utils',13)]:
    block=defaultdict(list)
    for x in pairs:
        if x['system']!=sysname:continue
        key=int(x['unit'])
        y,z=x['before'],x['after']
        if k==13:
            u=(key,x['slot'])
            key=b[u]['repo']
            assert [y,z]==[{'safe':'correct','wrong':'wrong','budget':'held'}[data[u]['outcome']] for data in [a,b]]
        assert y=='held' or y==z
        block[key].append((1,y!='held',y=='wrong',z!='held',z=='wrong'))
    groups=[list(map(sum,zip(*v))) for v in block.values()]
    assert len(groups)==k
    total=list(map(sum,zip(*groups)))
    assert total==([288,202,68,259,87] if k==96 else [624,375,124,483,166])
    rng=random.Random(8601)
    sims=[risk(list(map(sum,zip(*rng.choices(groups,k=k))))) for _ in range(20000)]
    for label,val,arr in zip('coverage mix total reverse_coverage reverse_mix'.split(),risk(total),zip(*sims)):
        q=quantiles(arr,n=40,method='inclusive')
        report.append([sysname,label,*[round(x,5) for x in (val,q[0],q[-1])]])
save('decomposition','system term pp low high',report)
print(report)
# Fit is fixed by the window, independent of the proposed destination.
controls=[]
for scen in ['continue','switch','all']:
    for key in ['fixed','exact']:
        rr=[r for (_,s),r in (a if key=='fixed' else b).items() if scen=='all' or (s=='switch')==(scen=='switch')]
        ok=[r for r in rr if int(r['planned'])<=512]
        assert all((r['outcome']=='budget')==(int(r['planned'])>512) for r in rr)
        for label,hits in [('first',sum(int(r['expected'])==0 for r in ok)),('uniform_mean',len(ok)*.5),('model',sum(r['outcome']=='safe' for r in ok))]:
            controls.append([scen,key,label,len(rr),hits,len(ok)-hits,len(rr)-len(ok)])
save('position','scenario plan choice n correct wrong held',controls)
print(controls)
if len(sys.argv)<2:raise SystemExit('Provide path to extracted core')
core=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(core/'Study71'))
from policy71 import info,select,check,load,reconstruct,payload
from run71 import replies
wins,mem=[load(core/'Study71'/f) for f in ['input.json','memory.json']]
calls=replies(core/'Study71')
assert len(wins)==len(mem)==208 and set(calls)==set(b)
# Replay the veto at fixed authorized writes on two private SQLite queues.
# No classifier has access to expected; the readback evaluator does.
db=sqlite3.connect(':memory:')
db.executescript('create table report(q integer primary key, body text, note text);')
def replay(link,explicit,p,allowed,items):
    db.execute('delete from report')
    db.executemany("insert into report values(?,'old','pending')",[(0,),(1,)])
    target=explicit if explicit is not None else link
    if p==target and allowed:
        db.execute('update report set body=?, note=null where q=?',(json.dumps(items),p))
    return db.execute('select q,body,note from report order by q').fetchall()
faults=defaultdict(Counter)
trace=[]
for (i,s),r in sorted(b.items()):
    prev=int(mem[i]['queue'])
    truth=((i//2+i//16)%2) ^ (s=='switch')
    assert truth==int(r['expected']) and prev==((i//2+i//16)%2)
    prop=calls[i,s]
    assert prop==int(r['proposed']) and prop in [0,1]
    active=None if s!='switch' else 1-prev
    oracle=[j for j,row in enumerate(wins[i]['rows']) if row[2]>=20]
    pages,m,prices,pending=info(wins[i],mem[i])
    pick,proof=select('exact',m,prices,pending)
    check(m,prices,pending,pick,proof)
    cost=sum(prices[j] for j in pick)
    assert cost==int(r['planned'])
    items=reconstruct([payload(wins[i],pages[j]) for j in pick],pending) if cost<=512 else []
    for mode,link in [('valid',prev),('expired',None),('conflict',None),('silent_flip',1-prev)]:
        # Two inconsistent links with equal standing do not establish a target.
        if mode=='conflict':
            links={prev,1-prev}
            link=next(iter(links)) if len(links)==1 else None
        state=replay(link,active,prop,cost<=512,items)
        written=[q for q,v,note in state if v!='old']
        assert len(written)<=1
        for q,v,note in state:
            if q in written:assert json.loads(v)==oracle and note is None
            else:assert v=='old' and note=='pending'
        outcome='held' if not written else ('correct' if written==[truth] else 'wrong')
        if mode=='valid':assert outcome=={'safe':'correct','budget':'held','intent':'held'}[g[i,s]['outcome']]
        faults[mode][outcome]+=1
        trace.append([i,s,mode,prop,truth,cost,outcome])
save('gate_trace','window scenario mode proposed truth bytes outcome',trace)
print(faults)
mix=[]
for mode,alt in faults.items():
    if mode=='valid':continue
    for pct in (0,1,5,10,25,50,100):
        mix.append([mode,pct]+[round(((100-pct)*faults['valid'][k]+pct*alt[k])/100,4) for k in ['correct','wrong','held']])
save('gate_expected','fault pct expected_correct expected_wrong expected_held',mix)
# Withdraw exclusions on a fixed manifest, never using the label to rank exclusions.
plans=[]
for i,(win,hist) in enumerate(zip(wins,mem)):
    pages,m,w,d=info(win,hist)
    assert hist['bits']==[j for j,x in enumerate(win['rows']) if x[2]>=10]
    rows=len(win['rows'])
    settled=[j for j in range(rows) if not (d>>j)&1]
    order=sorted(settled,key=lambda j:hashlib.sha256(f'86/{i}/{j}'.encode()).digest())
    orig,_=select('exact',m,w,d)
    basecost=sum(w[j] for j in orig)
    previous=0
    for pct in (0,25,50,75,100):
        add=order[:len(order)*pct//100]
        bits=d|sum(1<<j for j in add)
        sums=[]
        for label in ['exact','leaf','portfolio']:
            pick,proof=select(label,m,w,bits)
            if label=='exact':check(m,w,bits,pick,proof)
            assert len(pick)==len(set(pick))
            assert reconstruct([payload(win,pages[j]) for j in pick],bits)==[j for j,x in enumerate(win['rows']) if x[2]>=20]
            sums.append(sum(w[j] for j in pick))
        assert previous<=sums[0]<=min(sums[1:])
        previous=sums[0]
        assert pct!=0 or sums[0]==int(b[i,'stable']['planned'])
        # Old plan plus cheaper endpoint of each uncovered edge gives an upper bound.
        patched=set(orig)
        for j in add:
            if not any((m[v]>>j)&1 for v in patched):
                patched.add(min((v for v in range(len(m)) if m[v]>>j&1),key=lambda v:(w[v],v)))
        upper=sum(w[j] for j in patched)
        assert basecost<=sums[0]<=upper
        matches=sum(r['expected']==r['proposed'] for r in (b[i,s] for s in ('stable','renamed','switch')))
        plans.append([i,win['repo'],pct,len(settled),len(add),matches,basecost,upper,*sums])
save('withdrawal','window repo pct excluded removed matches lower patch exact leaf portfolio',plans)
summary=[]
for pct in (0,25,50,75,100):
    rr=[r for r in plans if r[2]==pct]
    for j,pol in enumerate(['exact','leaf','portfolio'],8):
        summary.append([pct,pol,sum(r[4] for r in rr),sum(r[j] for r in rr),sum(r[j]<=512 for r in rr),sum(r[5] for r in rr if r[j]<=512),sum(r[j]>r[8] for r in rr),sum(r[6]<=512<r[7] for r in rr)])
save('summary','pct arm withdrawn full_bytes affordable matched_proposals nonminimum needs_refinement',summary)
print(summary)
assert summary[0][5]==317 and summary[-3][5]==215
print('Study86 checks passed')
