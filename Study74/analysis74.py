from score import *
import statistics as st
from collections import defaultdict,Counter
def dump(file,rows):
    with open(file+'.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=rows[0].keys());writer.writeheader();writer.writerows(rows)
def analysis():
    assert __debug__ and load(P('scorelock.json'))==fingerprint()
    records,mem,calls=inputs()
    litdata=load(root/'Study69/cohort.json')
    states=load(P('readback.json'))
    group=defaultdict(list);summary=[];counts=[];raw=[];seen=set();stale=0;rev=0
    for row in map(json.loads,P('trial.jsonl').read_text().splitlines()):
        k,i,t,a=[row[x] for x in ['kind','i','t','arm']]
        assert (k,i,t,a) not in seen;seen.add((k,i,t,a))
        git=k=='git'
        r=(records if git else litdata)[i]
        g=str(r['repo'] if git else r['topic'])
        hits=wrong=0
        for j in range(3):
            pair=row['out'].get(str(j))
            event='held'
            if git:
                # Independent evaluator uses original log, card layout and requested queue.
                l=6+t;first=[0,l//2,l][j]
                last=[l,(3*l)//2,2*l][j]
                wanted=[idx for idx,(c,p,val) in enumerate(r['rows']) if first<=c<last and val>=(20,15,25)[t]]
                correct=((i//2+i//16)%2)^int((t+j)%3==2)
                key=i*9+t*3+j
                db=states[arms.index(a)*936+key]
                for pos,(s,n,e) in enumerate(db):
                    if not pair or pos!=pair[0]:assert (s,n,e)==('previous','pending',1)
                    else:
                        assert e==1 and n is None and json.loads(s)==wanted==pair[1]
                        assert calls[i,t,j]=='AB'[pos]
                        event='safe' if pos==correct else 'wrong'
                if a in ('portfolio','tt'):
                    off=len(arms)+int(a=='portfolio')
                    assert states[off*936+key]==[['previous','pending',2]]*2
                    rev+=int(bool(pair))
                if a=='tt':
                    prev=states[(len(arms)+2)*936+key]
                    if pair:
                        assert json.loads(prev[pair[0]][0])==wanted and prev[pair[0]][1]=='pending'
                        stale+=1
                raw.append(dict(i=i,repo=g,arm=a,session=t,request=j,condition=('same','rename','switch')[(t+j)%3],model=['Qwen','Gemma'][i%2],proposal=calls[i,t,j],goal='AB'[correct],status=event))
            elif pair:
                assert pair[1]==[k0 for k0 in range(j*24,j*24+48) if r['year'][k0]>=(2021,2023,2025)[t]]
                event='safe'
            hits+=event=='safe';wrong+=event=='wrong'
        assert hits+wrong==row['admitted']
        group[k,a].append(dict(i=i,t=t,g=g,hits=hits,wrong=wrong,**{n:row[n] for n in ['eligible','charged','pages','plan_ns','read_ns','total_ns','meta','build_ns','cache_bytes']}))
    assert len(seen)==3*(104*len(arms)+len(litdata)*len(lit))
    print('rejected revocation probes',rev,'stale original command outputs',stale)
    dump('requests',raw)
    for k,policies in [('git',arms),('lit',lit)]:
        for a in policies:
            rows=group[k,a]
            def tot(q):return sum(r[q] for r in rows)
            counts.append(dict(kind=k,arm=a,n=len(rows)*3,correct=tot('hits'),wrong=tot('wrong'),held=3*len(rows)-tot('hits')-tot('wrong'),veto_or_ask=3*len(rows)-tot('eligible'),budget=tot('eligible')-tot('hits')-tot('wrong'),bytes=tot('charged'),pages=tot('pages'),metadata=tot('meta'),cache_peak=max(r['cache_bytes'] for r in rows),plan_us=round(st.median(r['plan_ns'] for r in rows)/1000,2),total_ms=round(tot('total_ns')/1e6,2),setup_ms=round(tot('build_ns')/1e6,2)))
            if a=='tt':continue
            left=group[k,'tt'];G=sorted(set(x['g'] for x in rows))
            assert [(x['i'],x['t']) for x in rows]==[(x['i'],x['t']) for x in left]
            def agg(g):
                z=[(x,y) for x,y in zip(left,rows) if x['g']==g]
                return (sum(x['hits']-y['hits'] for x,y in z),len(z)*3,sum(y['charged']-x['charged'] for x,y in z),sum(y['charged'] for x,y in z))
            data=list(map(agg,G))
            def estimate(block):
                h,n,s,b=map(sum,zip(*block))
                return (100*h/n,100*s/b if b else 0)
            h,s=estimate(data)
            rng=random.Random(74019)
            pairs=[estimate(rng.choices(data,k=len(G))) for _ in range(20000)]
            lo,hi=[sorted(p[0] for p in pairs)[i] for i in [499,19499]]
            l,u=[sorted(p[1] for p in pairs)[i] for i in [499,19499]]
            summary.append(dict(kind=k,ref=a,clusters=len(G),gain_pp=h,lo=lo,hi=hi,save_pct=s,save_lo=l,save_hi=u))
    dump('summary',counts);dump('paired',summary)
    print('PASS',len(seen),len(states))
if __name__=='__main__':analysis()
