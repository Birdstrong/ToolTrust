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
import sqlite3,hashlib
def fresh(block):
    summary=defaultdict(Counter)
    events=Counter()
    repos=set()
    for folder in [d/block]:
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
        targets={};admitted=defaultdict(set)
        assert len({h for x in X for h in x['commits']})==1024
        assert meta['model']=={'q4':'7485fe6f11af29433bc51cab58009521f205840f5b4ae3a32fa7f92e8534fdf5','q8':'d98cdcbd03e17ce47681435b5150e34c1417f50b5c0019dd560e4882c5745785'}[block]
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
            if st=='ok':admitted[name,right].add((i,s))
            for repo in ('ALL',X[i]['repo']):
                c=summary[repo,name]
                c['n']+=1;c['paid']+=paid
                if st=='ok' and not truth(X[i]):c['empty_ok' if right else 'empty_wrong']+=1
                c[('correct' if right else 'wrong') if st=='ok' else st]+=1
        for ok in (True,False):assert admitted['cold_open',ok]<=admitted['open',ok]
        assert admitted['checked',True]==admitted['open',True]==admitted['leaf',True]
        if block=='q8':
            assert admitted['open',False]==admitted['cold_open',False]
            assert all(X[i]['repo']=='pluggy' and s=='switch' for i,s in admitted['open',False])
    assert len(repos)==4 and all(summary['ALL',n]['n']==192 for n in ['cold_open','open','checked','leaf','cold'])
    result=[dict(repo=r,policy=n,**{k:c[k] for k in ['n','correct','wrong','budget','hold','paid','empty_ok','empty_wrong']}) for (r,n),c in sorted(summary.items())]
    emit('transfer_'+block,result)
    emit('tools_'+block,[dict(events)])
    print(events);print(result[:5])



def cross():
    X=get(src/'input.json')
    a=read(d.parent/'Study86/detail.csv')
    arch={(int(x['window']),x['scenario'],x['policy']):x for x in a if x['revoked']=='0' and x['scenario']!='supplied'}
    names={('fixed',0):'fixed_open',('exact',0):'exact_open',('exact',1):'tt',('leaf',1):'leaf'}
    detail=defaultdict(Counter);groups=defaultdict(Counter)
    for version in ('old','new'):
        seen=set()
        with gzip.open(d/(version+'.gz'),'rb') as f:
            for l in f:
                i,s,k,v,verb,p,st,states=json.loads(l)
                arm=names[k,v];key=i,s,arm,verb
                assert key not in seen
                seen.add(key)
                r=arch[i,s,arm]
                assert p==int(r['proposed'])
                assert (st=='ok')==(r['outcome'] in ['safe','wrong'])
                target=position(i)^int(s=='switch')
                c=detail[version,verb,arm];c['N']+=1
                for q,(value,note,epoch) in enumerate(states):
                    assert epoch==1
                    if st!='ok' or q!=p:assert (value,note)==('previous','pending')
                    else:
                        bad=json.loads(value)!=truth(X[i]) or note!=None
                        assert json.loads(value)==truth(X[i])
                        assert note==('pending' if (version,verb)==('new','saved') else None)
                        c[['correct','content','destination','both'][int(bad)+2*int(q!=target)]]+=1
                if st!='ok':c['held']+=1
                if version=='new' and verb=='repair' and arm=='exact_open' and arch[i,s,'fixed_open']['outcome']=='budget' and st=='ok':
                    groups[s]['added']+=1;groups[s]['wrong']+=int(p!=target)
        assert len(seen)==(2496 if version=='old' else 4992)
    rows=[dict(ver=a,verb=b,policy=k,**{z:c[z] for z in ['N','correct','content','destination','both','held']}) for (a,b,k),c in sorted(detail.items())]
    emit('cross',rows)
    emit('added',[dict(scenario=s,**c) for s,c in sorted(groups.items())])
    print(groups)
def certs():
    rows=get(src.parent/'Study64/new.json')
    cases=get(d/'cert.json')
    known={(r['id'],r['arm']):r for r in get(src.parent/'Study65/fresh.json')}
    assert len(cases)==360
    stats=[];timing=defaultdict(list)
    for i,r in enumerate(cases):
        assert i==r['id']
        batch=rows[i//3];cut=[2021,2023,2025][i%3]
        order=sorted(range(96),key=batch['doi'].__getitem__)
        edges={(j//4,24+order.index(j)//4) for j,y in enumerate(batch['year']) if y//2*2==cut-1}
        for prefix,field in [('','matching'),('leaf_','leaf_match')]:
            cover=r[prefix+'plan'];m=r[field]
            assert all(x in cover or y in cover for x,y in edges)
            assert all((x,y) in edges for x,y in m) and len({j for pair in m for j in pair})==2*len(m)
        optimum=len(r['matching'])
        assert optimum==len(r['plan'])==len(r['leaf_plan'])
        for key,arm in [('plan','fast'),('leaf_plan','leaf')]:
            assert known[i,arm]['cost']==optimum
            if optimum<=16:assert set(known[i,arm]['pages'])==set(r[key])
        for a,ns in r['ns'].items():
            assert len(ns)==21 and min(ns)>0
            timing[a].append(statistics.median(ns)/1000)
    for arm,vals in [('leaf', [r['reductions'] for r in cases]),('leaf_greedy',[len(r['leaf_match']) for r in cases]),('c2',[len(r['matching']) for r in cases])]:
        stats.append(dict(policy=arm,optimal=sum(x==len(r['plan']) for x,r in zip(vals,cases)),infeasible=sum(x>16 for x in vals)))
    assert sum(len(r['plan']) for r in cases)==5703
    timing['payload_bytes']=[r['bytes'] for r in cases]
    emit('proofs',stats)
    print(stats)
    t=[dict(metric=a,median=statistics.median(x),p95=sorted(x)[341]) for a,x in timing.items()]
    emit('cost',t);print(t)
if __name__=='__main__':
    cross();certs()
    for folder in ('q4','q8'):fresh(folder)
    assert get(d/'q4/model.json')['jobs']==get(d/'q8/model.json')['jobs']
    assert get(d/'q4/windows.json')==get(d/'q8/windows.json')


