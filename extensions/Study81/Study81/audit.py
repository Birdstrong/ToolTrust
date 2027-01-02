from pathlib import Path as P
import hashlib,csv,sys,json,sqlite3,statistics
from collections import defaultdict,Counter
import numpy as np
base=P(__file__).resolve().parent
out,old=map(P,sys.argv[1:3])
def load(p):return json.loads(p.read_bytes())
def read(p):return list(csv.DictReader(p.open()))
def db(p):
    c=sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True)
    assert c.execute('pragma integrity_check').fetchone()==('ok',)
    return c
for key in ('design','generation-lock','scoring'):
    for name,h in load(out/(key+'.json')).items():
        assert any((p/name).exists() and hashlib.sha256((p/name).read_bytes()).hexdigest()==h for p in [base,out,old/'Study79']),(key,name)
def cert(order,tie,x):
    # Build integer lower bounds backward. Avoid using the experimental planner.
    k=len(order)
    bounds=[10]*k
    if tie:
        for i in range(k-2,-1,-1):bounds[i]=bounds[i+1]+int(order[i]>order[i+1])
    l=sum(a>=20 for a in bounds)
    parts=[]
    for q in (0,1):
        g=defaultdict(list)
        for j,row in enumerate(x):g[row[q]].append(j)
        parts.append([g[r] for r in sorted(g)])
    n=max(1,*map(len,parts))
    pages=sum([p+[[]]*(n-len(p)) for p in parts],[])
    prices=[len(('['+','.join('[%d,"%08d"]'%(j,x[j][-1]) for j in p)+']').encode()) for p in pages]
    queries=[(prices[j],sorted(order.index(a) for a in page if a in order)) for j,page in enumerate(pages)]
    z={}
    for b in range(l,k+1):
        z[b,b]=0
        for a in range(b-1,l-1,-1):
            best=10**9
            for price,split in queries:
                if price>=best:continue
                at=a;v=0
                for j in split:
                    if a<=j<b:
                        v=max(v,z[at,j])
                        at=j+1
                if at>a:best=min(best,price+max(v,z[at,b]))
            z[a,b]=best
    return l,z[l,k],pages,prices
scores=read(out/'scores.csv')
by={(int(r['source']),int(r['i']),r['arm']):r for r in scores}
assert len(by)==len(scores)==441*6
commits=set()
wins={}
newdb=db(out/'old.sqlite')
for s in [81,71,74,78,80]:
    data=load(out/'input.json' if s==81 else old/'robust/80.json' if s==80 else old/f'input/{s}.json')
    wins[s]=data
    for i,w in enumerate(data):
        assert not commits.intersection(w['commits'])
        commits.update(w['commits'])
        rows=w['rows']
        order=sorted((j for j,r in enumerate(rows) if r[-1]>=10),key=lambda j:(-rows[j][-1],j))
        if s==81:
            v,n=newdb.execute('select selection,note from reports where id=?',(f'{i}/{i%2}',)).fetchone()
            assert json.loads(v)==order and n is None
        for tie in [True,False]:
            l,opt,pages,prices=cert(order,tie,rows)
            for arm in (['joint','portfolio','exact','mean'] if tie else ['ordinary_portfolio','ordinary_exact']):
                r=by[s,i,arm]
                assert int(r['known'])==l and int(r['reserve'])>=opt
                if arm in ('joint','exact','ordinary_exact'):assert opt==int(r['reserve'])
                path=json.loads(r['sequence'])
                assert len(path)==len(set(path)) and sum(prices[j] for j in path)==int(r['paid'])<=int(r['reserve'])
                # All labels follow from observed values and the monotone order.
                seen={j for p in path for j in pages[p]}
                lo=10;hi=99999999
                for t,j in enumerate(order):
                    if t and tie:hi-=int(order[t-1]>j)
                    if j in seen:hi=rows[j][-1]
                    if rows[j][-1]<20:assert hi<20
                for t in reversed(range(len(order))):
                    j=order[t]
                    if t+1<len(order) and tie:lo+=int(j>order[t+1])
                    if j in seen:lo=rows[j][-1]
                    if rows[j][-1]>=20:assert lo>=20
physical={k:(v,n,e) for k,v,n,e in db(out/'new.sqlite').execute('select id,selection,note,epoch from reports join grants using(id)')}
raw={}
for m in ('Gemma','Qwen'):
    for t in map(json.loads,(out/(m+'.jsonl')).read_text().splitlines()):
        i=t['i'];a=t['intent']
        assert t['model']==m and a in [0,1] and t['mode']=='annotated'
        cards=t['prompt'].splitlines()[2:4]
        who=t['raw']
        q=None
        if who in ['A','B']:
            q=next(j for j,key in enumerate(wins[81][i]['keys']) if key in cards[int(who=='B')])
        raw[i,t['cat'],a]=(m,q,((i%2)+a)%2)
assert len(raw)==288
checks=read(out/'receipts.csv')
assert len(checks)==1284*4
receipts=defaultdict(Counter)
for r in checks:
    k,s,i=int(r['key']),int(r['source']),int(r['i'])
    m=r['arm'];q=int(r['nomination']) if r['nomination'] else None;g=int(r['goal'])
    if s==81:assert raw[i,int(r['catalog']),int(r['intent'])]==(r['model'],q,g)
    plan=by[s,i,m]
    status='veto' if q!=g else 'budget' if int(plan['reserve'])>512 else 'ok'
    assert status==r['status'] and int(r['bytes'])==(int(plan['paid']) if status=='ok' else 0)
    receipts[s,m][status]+=1
    receipts[s,m]['paid']+=int(r['bytes'])
    for rev in [0,1]:
        for j in [0,1]:
            v,n,e=physical.pop(f'{k+rev}/{j}')
            assert e==1+int(status=='ok' and rev and j==q)
            if status=='ok' and not rev and j==g:
                assert json.loads(v)==[j for j,row in enumerate(wins[s][i]['rows']) if row[-1]>=20] and n is None
            else:assert (v,n)==('previous','pending')
assert not physical
with (out/'outcomes.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow('study arm correct veto budget bytes revoked_blocked'.split())
    for (s,m),r in sorted(receipts.items()):w.writerow([s,m,r['ok'],r['veto'],r['budget'],r['paid'],r['ok']])
with (out/'summary.csv').open('w',newline='') as f,(out/'repos.csv').open('w',newline='') as g:
    w,z=csv.writer(f),csv.writer(g)
    z.writerow('s repo n ref_reserve joint_reserve ref_paid joint_paid'.split())
    w.writerow('s n repos ref_reserve joint_reserve ref_paid joint_paid lower_pct point_pct upper_pct win tie loss build_median_ms'.split())
    gate=True
    for s in wins:
        arrays=defaultdict(lambda:np.zeros(5,dtype=int))
        win=tie=loss=0
        ms=[]
        for i,x in enumerate(wins[s]):
            b=by[s,i,'portfolio'];j=by[s,i,'joint']
            a,c=int(b['reserve']),int(j['reserve'])
            win+=a>c;tie+=a==c;loss+=a<c
            arrays[x['repo']]+=[1,a,c,int(b['paid']),int(j['paid'])]
            ms.append(float(j['all_planners_ms']))
        for key,val in sorted(arrays.items()):z.writerow([s,key,*val])
        A=np.array([arrays[k] for k in sorted(arrays)])
        ix=np.random.default_rng(81023).integers(0,len(A),(20000,len(A)))
        totals=A[ix].sum(1)
        lo,hi=np.percentile(100*(1-totals[:,2]/totals[:,1]),[2.5,97.5])
        n,a,c,d,e=A.sum(0)
        pct=100*(1-c/a)
        row=[s,n,len(A),a,c,d,e,*[round(x,4) for x in (lo,pct,hi)],win,tie,loss,round(statistics.median(ms),3)]
        print(*row)
        w.writerow(row)
        gate &= (pct>=5 and lo>0 and e<=d and receipts[s,'joint']['ok']>=receipts[s,'portfolio']['ok']) if s==81 else pct>0
print('Paper gate:',bool(gate))

