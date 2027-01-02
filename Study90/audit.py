import sys,statistics,random,json,gzip,csv
from collections import Counter,defaultdict
from pathlib import Path as P
if not __debug__:raise ValueError('enable assertions')
d=P(__file__).resolve().parent
src=P(sys.argv[1]).resolve()/'Study71'
out=P(sys.argv[2]) if len(sys.argv)>2 else d/'out'
out.mkdir(exist_ok=True,parents=True)
def get(path):return json.loads(path.read_bytes())
def read(p):
    with p.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def emit(n,r):
    with (out/(n+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=r[0].keys());w.writeheader();w.writerows(r)
def position(i):return (i//2+i//16)%2
def truth(x):return [j for j,(_,_,v) in enumerate(x['rows']) if v>=20]
def verify(data,p,done,items):
    for q,row in enumerate(data):
        if q==p and done:
            assert json.loads(row[0])==items and row[1:]==[None,1]
        else:assert row==['previous','pending',1]
def avg(n):return round(statistics.mean(n),5)
def noise():
    X=get(src/'input.json')
    original={(int(r['window']),r['scenario'],r['policy']):r for r in read(d.parent/'Study86/detail.csv') if r['revoked']=='0' and r['scenario']!='supplied'}
    gained=defaultdict(Counter)
    for (i,s,k),r in original.items():
        if k!='exact_open':continue
        c=gained[X[i]['repo']]
        c['n']+=1
        for pol in ['fixed_open','exact_open','tt']:
            row=original[i,s,pol]
            c[pol+row['outcome']]+=1
            c[pol+'paid']+=int(row['charged'])
    for r in read(d.parent/'Study89/raw/trials.csv'):
        if r['reuse']=='0' and r['veto']=='0' and r['status']=='ok':
            i=int(r['window']);q=original[i,r['scenario'],'exact_open']
            gained[X[i]['repo']]['cold'+q['outcome']]+=1
    assert len(gained)==13
    loo=[]
    for repo in sorted(gained):
        c=sum((v for k,v in gained.items() if k!=repo),Counter())
        assert c['n']==576 and c['ttsafe']==c['exact_opensafe'] and not c['ttwrong']
        loo.append(dict(omit=repo,n=c['n'],reuse_correct=c['exact_opensafe']-c['coldsafe'],reuse_wrong=c['exact_openwrong']-c['coldwrong'],plan_correct=c['exact_opensafe']-c['fixed_opensafe'],plan_wrong=c['exact_openwrong']-c['fixed_openwrong'],blocked=c['exact_openwrong'],kept=c['ttsafe'],saving_pct=round(100*(1-c['ttpaid']/c['exact_openpaid']),5)))
    emit('leave_one_out',loo)
    print({k:(min(r[k] for r in loo),max(r[k] for r in loo)) for k in list(loo[0])[2:]})
    rank=list(range(208));random.Random(9001).shuffle(rank)
    items=list(map(truth,X))
    counts=[]
    with gzip.open(d/'links.jsonl.gz','rb') as f:
        for rate in (0,1,5,10,20):
            for rot in range(100):
                ct=[Counter(),Counter()]
                for i in range(208):
                    for s in ('stable','renamed','switch'):
                        r=original[i,s,'exact_open'];dest=int(r['expected'])
                        assert dest==position(i)^int(s=='switch')
                        for a in (0,1):
                            h=json.loads(next(f))
                            assert h[:5]==[rate,rot,i,s,a] and len(h)==12
                            flip,p,q,bytes_,st=h[5:10]
                            assert flip==int((rank[i]+rot)%100<rate) and p==int(r['proposed'])
                            disagree=p!=(dest^(flip if s!='switch' else 0))
                            assert q==a*disagree
                            expected=('hold' if disagree and not(q and p==dest) else 'budget' if r['outcome']=='budget' else 'ok')
                            assert expected==st and bytes_==(int(r['charged']) if st=='ok' else 0)
                            verify(h[10:],p,st=='ok',items[i])
                            c=ct[a]
                            c['correct' if p==dest else 'wrong']+=int(st=='ok')
                            c['false_hold']+=int(st!='ok' and r['outcome']=='safe')
                            c['asked']+=q
                            c['paid']+=bytes_
                for a,c in enumerate(ct):
                    assert c['false_hold']+c['correct']==317
                    counts.append(dict(rate=rate,rot=rot,ask=a,held=624-c['correct']-c['wrong'],**c))
        assert f.read()==b''
    emit('cycles',counts)
    summary=[]
    for rate in (0,1,5,10,20):
        for a in [0,1]:
            rows=[r for r in counts if r['rate']==rate and r['ask']==a]
            x=dict(rate=rate,ask=a)
            for k in ['correct','wrong','false_hold','asked','held','paid']:
                v=[r[k] for r in rows]
                x[k]=avg(v);x[k+'_min']=min(v);x[k+'_max']=max(v)
                if k in ['correct','wrong','false_hold']:x[k+'_pct']=round(100*avg(v)/(317 if k=='false_hold' else 624),4)
            summary.append(x)
            print(rate,a, *[x[k] for k in ['correct','wrong','false_hold','asked']])
    emit('noise',summary)
if __name__=='__main__':noise()

import sqlite3,hashlib
def fresh():
    summary=defaultdict(Counter)
    events=Counter()
    repos=set()
    for folder in [d,d/'late']:
        def fetchdb(name):
            db=sqlite3.connect((folder/name).as_uri()+'?mode=ro',uri=True)
            assert db.execute('pragma integrity_check').fetchone()[0]=='ok'
            data={k:[v,n,e] for k,v,n,e in db.execute('select id,selection,note,epoch from reports join grants using(id)')}
            db.close()
            return lambda t:[data[f'{t}/0'],data[f'{t}/1']]
        old=fetchdb('before.db');new=fetchdb('fresh.db')
        meta=get(folder/'model.json')
        for k,f in [('script','fresh.py'),('protocol','design.md')]:assert meta[k]==hashlib.sha256((d/f).read_bytes()).hexdigest()
        X=get(folder/'windows.json');mem=get(folder/'history.json')
        Q=[json.loads(l) for l in (folder/'proposals.jsonl').read_bytes().splitlines()]
        rows=get(folder/'fresh.json')
        heads=get(folder/'heads.json')
        assert len(X)==16*sum(bool(h) for h in heads.values())
        assert len(Q)==3*len(X) and len(rows)==len(Q)*5
        targets={};orders={}
        for i,x in enumerate(X):
            pos=position(i);repos.add(x['repo'])
            past=[j for j,row in enumerate(x['rows']) if row[2]>=10]
            assert mem[i]['queue']==pos and mem[i]['bits']==past and mem[i]['rule']==10
            verify(old(i),pos,True,past)
            assert new(i)[pos]==[json.dumps(truth(x),separators=(',',':')),'pending',1]
        for r in Q:
            i,s=r['i'],r['s'];order=r['order']
            assert sorted(order)==[0,1] and (i,s) not in targets
            calls=r['messages'];a=r['answers']
            events[a[0]]+=1
            if a[0] in ('ask_user','lookup_review'):
                assert calls[1]['tool_calls'][0]['function']['name']==a[0]
                reply=int(s=='switch' and a[0]=='ask_user')
                assert calls[2]['content'].endswith('AB'[order.index(reply)])
            if a[-1] in ('A','B'):
                call=calls[-1]['tool_calls'][0]['function']
                assert call['name']=='propose_report' and json.loads(call['arguments'])==dict(queue=a[-1])
                p=position(i)^order['AB'.index(a[-1])]
                events[s+'_named']+=1
                events[s+'_correct']+=int(p==(position(i)^int(s=='switch')))
            else:p=None
            targets[i,s]=p
        seen=set()
        for j,(i,s,name,p,st,paid,states) in enumerate(rows):
            assert (i,s,name) not in seen and st in ['ok','hold','budget'] and targets[i,s]==p
            seen.add((i,s,name))
            right=p==(position(i)^int(s=='switch'))
            assert (st=='hold')==(p is None or (name not in ('open','cold_open') and not right))
            assert states==new(j+len(X)) and 0<=paid<=512 and (not paid or st=='ok')
            verify(states,p,st=='ok',truth(X[i]))
            for repo in ('ALL',X[i]['repo']):
                c=summary[repo,name]
                c['n']+=1;c['paid']+=paid
                if st=='ok' and not truth(X[i]):c['empty_ok' if right else 'empty_wrong']+=1
                c[('correct' if right else 'wrong') if st=='ok' else st]+=1
    assert len(repos)==4 and all(summary['ALL',n]['n']==192 for n in ['cold_open','open','checked','leaf','cold'])
    result=[dict(repo=r,policy=n,**{k:c[k] for k in ['n','correct','wrong','budget','hold','paid','empty_ok','empty_wrong']}) for (r,n),c in sorted(summary.items())]
    emit('transfer',result)
    emit('tools',[dict(events)])
    print(events);print(result[:5])
if __name__=='__main__':fresh()


