"""Independent bottom-up minimax DP and direct read-back of both queue copies."""
from pathlib import Path as P
import json,hashlib,csv,sys,sqlite3
from collections import defaultdict
import numpy as np
root=P(__file__).resolve().parent
data,out=map(P,sys.argv[1:3])
def load(p):return json.loads(p.read_bytes())
for name,h in load(out/'lock.json').items():
    p=next(t/name for t in [root,data] if (t/name).is_file())
    assert hashlib.sha256(p.read_bytes()).hexdigest()==h,name
def db(name):
    c=sqlite3.connect((out/name).resolve().as_uri()+'?mode=ro',uri=True)
    assert c.execute('pragma integrity_check').fetchone()[0]=='ok'
    return c
hist={k:json.loads(v) for k,v,note in db('old.sqlite').execute('select * from reports') if note is None}
writes={k:(s,n,e) for k,s,n,e in db('new.sqlite').execute('select id,selection,note,epoch from reports join auth using(id)')}
groups={(int(x['source']),int(x['index']),x['mode']):x for x in csv.DictReader((out/'plans.csv').open())}
paths={(s,i,m):(seq,costs) for s,i,m,seq,costs in map(json.loads,(out/'paths.jsonl').read_text().splitlines())}
assert len(groups)==len(paths)==343*9
def certify(pos,k):
    # Bottom up over inclusive sets of possible lengths. All pivots covered by
    # a page split the set into maximal constant-outcome runs.
    opt=np.zeros((k+1,k+1),dtype=np.int64)
    for start in range(k-1,-1,-1):
        for end in range(start+1,k+1):
            best=10**9
            for price,indices in pos:
                if price>=best:continue
                before=start
                worst=0
                for pivot in indices:
                    if pivot<start:continue
                    if pivot>=end:break
                    worst=max(worst,opt[before,pivot])
                    before=pivot+1
                if before>start:
                    best=min(best,price+max(worst,opt[before,end]))
            assert best<10**9
            opt[start,end]=best
    return int(opt[0,k])
def interval(a,b,percent=True):
    x=np.array([a[k] for k in sorted(a)])
    y=np.array([b[k] for k in sorted(a)])
    ix=np.random.default_rng(79023).integers(0,len(a),(20000,len(a)))
    draws=100*y[ix].sum(1)/x[ix].sum(1)
    return [round(v,5) for v in [100*y.sum()/x.sum(),*np.percentile(draws,[2.5,97.5])]]
records={}
passed=True
with (out/'planning.csv').open('w',newline='') as f:
    writer=csv.writer(f)
    writer.writerow('source mode n maximum observed better equal worse saving_pct lower upper'.split())
    for s in [71,74,78]:
        X=records[s]=load(data/f'{s}.json')
        for i,x in enumerate(X):
            z=hist.pop(f'{s}/{i}')
            rows=x['rows']
            assert sorted(z)==[j for j,r in enumerate(rows) if r[-1]>=10]
            assert [rows[j][-1] for j in z]==sorted([rows[j][-1] for j in z],reverse=True)
            pages=[]
            for view in (0,1):
                ix=defaultdict(list)
                for j,v in enumerate(rows):ix[v[view]].append(j)
                pages.append([ix[v] for v in sorted(ix)])
            n=max(1,*map(len,pages))
            pp=sum((a+[[]]*(n-len(a)) for a in pages),[])
            info=[]
            for pg in pp:
                size=len(('['+','.join('[%d,"%08d"]'%(j,rows[j][2]) for j in pg)+']').encode())
                info.append((size,sorted(z.index(j) for j in pg if j in z)))
            optimum=certify(info,len(z))
            assert optimum==int(groups[s,i,'exact']['maximum'])
            for m in ['mid','ratio','entropy','cheap','roll','mean','portfolio','static','exact']:
                row=groups[s,i,m]
                seq,costs=paths[s,i,m]
                assert len(costs)==len(z)+1 and sum(costs)==int(row['total']) and max(costs)==int(row['maximum'])>=optimum
                assert sum(info[p][0] for p in seq)==int(row['observed'])
                b=sum(row[2]>=20 for row in rows)
                required={b-1,b}&set(range(len(z)))
                assert required<=set(u for p in seq for u in info[p][1])
                assert sorted(z[:b])==[j for j,row in enumerate(rows) if row[2]>=20]
            assert int(groups[s,i,'portfolio']['maximum'])==min(int(groups[s,i,m]['maximum']) for m in ['mid','ratio','entropy','cheap','roll','mean','static'])
        for m in ['static','mid','ratio','entropy','cheap','roll','mean','portfolio','exact']:
            a=defaultdict(int);b=defaultdict(int)
            actual=wins=loss=0
            for i,x in enumerate(X):
                row=groups[s,i,m]
                base=int(row['maximum'])
                diff=base-int(groups[s,i,'exact']['maximum'])
                a[x['repo']]+=base
                b[x['repo']]+=diff
                wins+=int(diff>0)
                loss+=int(diff<0)
                actual+=int(row['observed'])
            pct,lo,hi=interval(a,b)
            line=[s,m,len(X),sum(a.values()),actual,wins,len(X)-wins-loss,loss,pct,lo,hi]
            writer.writerow(line)
            if m=='portfolio':
                print(*line)
                passed &= (pct>=5 and lo>0) if s==71 else pct>0
assert not hist
targets=[(71,i,p,((i//2)+(i//16))%2 ^ (s=='switch')) for n,i,s,a,rev,p,*_ in load(data/'targets71.json') if a=='tt' and not rev and s!='supplied']
targets.extend((78,t['i'],t['proposal'],(t['i']%2)^t['intent']) for t in load(data/'targets78.json') if t['arm']=='relative' and t['intent']!=2)
assert len(targets)==996
results=defaultdict(lambda:[0]*6)
for r in csv.DictReader((out/'writes.csv').open()):
    key=int(r['id'])
    s,i,q,g=targets[key//6]
    m=['static','portfolio','exact'][key%6//2]
    assert (s,i,m,g)==(int(r['source']),int(r['index']),r['mode'],int(r['goal']))
    reserve=int(groups[s,i,m]['maximum'])
    expected='veto' if q!=g else 'budget' if reserve>512 else 'ok'
    assert int(r['reserve'])==reserve and r['status']==expected
    assert int(r['paid'])==(int(groups[s,i,m]['observed']) if expected=='ok' else 0)
    stats=results[s,m]
    stats[0]+=1
    stats[1+['ok','budget','veto'].index(expected)]+=1
    stats[4]+=int(r['paid'])
    for rev in [0,1]:
        for queue in [0,1]:
            status,note,epoch=writes.pop(f'{key+rev}/{queue}')
            changed=expected=='ok' and queue==g
            assert epoch==1+int(changed and rev)
            if changed and not rev:
                assert json.loads(status)==[j for j,row in enumerate(records[s][i]['rows']) if row[2]>=20] and note is None
            else:assert status=='previous' and note=='pending'
            stats[5]+=int(changed and rev)
assert not writes
with (out/'completion.csv').open('w',newline='') as f:
    writer=csv.writer(f)
    writer.writerow('source mode n exact budget veto payload rejected'.split())
    for k,v in sorted(results.items()):
        writer.writerow([*k,*v])
        print(k,v)
print('Planning gate',passed)

