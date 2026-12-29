"""Replay selectors from masks, compare independent database digests and frozen costs."""
from benchmark65 import *
import csv,statistics as st
from collections import Counter,defaultdict
out=base.parent/'output'/'65'
out.mkdir(exist_ok=True,parents=True)
def save(f,r):
 with (out/(f+'.csv')).open('w',encoding='utf8',newline='') as fp:
    wr=csv.DictWriter(fp,fieldnames=list(r[0]));wr.writeheader();wr.writerows(r)
def data(name):return json.loads((base/(name+'.json')).read_bytes())
for x in ('timings','dev','fresh'):
 assert code((base/(x+'.json')).read_bytes()) in (base/'observations.sha256').read_text()
# all subgraphs of three-by-three
m=[7,56,448,73,146,292]
for mask in range(512):
 def covers(s):
    x=mask
    for i in s:x&=~m[i]
    return not x
 s=unit_cut(m,mask)
 assert covers(s) and len(s)==min(t.bit_count() for t in range(64) if covers(i for i in range(6) if t>>i&1))
def core(ms,x):
 while x:
    for i,p in enumerate(ms):
        if (p&x).bit_count()==1:
            j,=[j for j,q in enumerate(ms) if i!=j and p&x&q]
            x&=~ms[j];break
    else:break
 return int(bool(x))
ticks=load('ticks.json')
elapsed={(a,b,c):d for a,b,c,d in data('timings')}
assert len(elapsed)==1143
weights={(b,s,c):d for b,s,c,d in load('weighted.json')}
summ=[];cases=[];curves=[];tab=[];byq=[];features=[];controls=[]
for fresh,label in [(False,'dev'),(True,'fresh')]:
 rows,work,qn=setup(fresh)
 ledger=data(label)
 obs={(r['arm'],r['event'],r['id']):r for r in ledger}
 old={(r['arm'],r['id']):r for r in load(label+'.json') if r['event']=='known'}
 assert len(ledger)==len(obs)==len(scenarios(fresh))*len(work)
 for event,a in scenarios(fresh):
    calls=get_calls(work,event)
    part=[]
    for t in work:
        i=t['id'];r=rows[t['batch']];ps=v.pages(r);ms=v.masks(ps)
        rec=obs[a,event,i];part.append(rec)
        y=r['year'];lo=[z//2*2 for z in y];prop=calls[i]['proposal']
        projected=[];status='defer';ask=0;s=[];flags=None;cost=None
        if prop not in ('-','ASK'):
            p=int(prop[0])-1;goal=t['goal'];cut=t['cut'] if p==goal else {2021:2023,2023:2025,2025:2021}[t['cut']]
            assert p==rec['p']
            chosen=choose(a,ms,[1]*48,v.missing(lo,cut));cost=len(chosen)
            if cost<=16:
                ask=int(event.endswith('_veto'))
                if p==goal or not ask:
                    s=chosen
                    flags=v.reconstruct(lo,cut,s,ps,lambda j:[y[k] for k in ps[j]])
                    assert flags==''.join('B' if yr>=cut else 'A' for yr in y)
                    projected=sorted((p,d,z) for d,z in zip(r['doi'],y) if z>=cut)
                    status='exact' if p==goal else 'wrong_target'
        assert (cost,status,ask,s,flags,len(projected),code(json.dumps(projected).encode()))==tuple(rec[k] for k in ('cost','status','ask','pages','flags','n_items','digest'))
        if a=='fast' and event=='known':
            assert all(rec[k]==old['full',i][k] for k in ('status','cost','digest'))
    c=Counter(z['status'] for z in part)
    controls.append(dict(set=label,method=a,event=event,exact=c['exact'],wrong=c['wrong_target'],held=c['defer'],asks=sum(z['ask'] for z in part),pages=sum(len(z['pages']) for z in part),items=sum(z['n_items'] for z in part)))
 for tariff in (['unit'] if fresh else ['unit','bytes','ns']):
    D=[];times=defaultdict(list)
    for t in work:
        i=t['id'];r=rows[t['batch']];ps=v.pages(r);ms=v.masks(ps)
        need=v.missing([y//2*2 for y in r['year']],t['cut'])
        w=([1]*48 if fresh else costs(r,ticks[t['batch']])[tariff])
        if tariff=='bytes':assert w==[len(json.dumps([[r['doi'][k],2000] for k in p],separators=(',',':'),ensure_ascii=False).encode()) for p in ps]
        d=dict(set=label,price=tariff,id=i,topic=r['topic'],batch=t['batch'],cut=t['cut'],edges=need.bit_count(),residual=core(ms,need),cap=16*st.median(w))
        for a in selectors:
            s=choose(a,ms,w,need)
            x=need
            for j in s:x&=~ms[j]
            assert not x and len(s)==len(set(s))
            d[a]=sum(w[j] for j in s)
            measurements=elapsed[fresh,i,tariff][a]
            assert len(measurements)==7 and all(z==d[a] and dt>0 for dt,z in measurements)
            times[a].append(st.median(dt for dt,z in measurements)/1000)
        assert d['fast']==d['cover']==min(d[k] for k in selectors)
        if not fresh:assert d['fast']==weights[t['batch'],tariff,t['cut']]['independent'][0]
        if tariff=='unit':
            assert d['multi_start']==old['strong',i]['cost']
            for a in ('fast','leaf','dualorder'):assert d[a]==obs[a,'known',i]['cost']
        D.append(d);cases.append(d)
    for a in selectors:
        q=times[a]
        summ.append(dict(set=label,price=tariff,arm=a,feasible=sum(d[a]<=d['cap'] for d in D),total=sum(d[a] for d in D),regrets=sum(d[a]>d['fast'] for d in D),us=round(st.median(q),2),p95=round(sorted(q)[int(.95*len(q))],2)))
    if tariff!='unit':continue
    for j in range(25):
        curves.append(dict(set=label,budget=j,n=len(D),**{a:sum(d[a]<=j for d in D) for a in selectors}))
    assert sum(r['fast']-r['multi_start'] for r in curves if r['set']==label)==sum(d['multi_start']-d['fast'] for d in D)
    def stats(part):
        return dict(n=len(part),multi=sum(d['multi_start']<=16 for d in part),exact=sum(d['fast']<=16 for d in part),extra=sum(d['fast']<=16<d['multi_start'] for d in part),shorter=sum(d['fast']<d['multi_start'] for d in part))
    for k in sorted(set(d['topic'] for d in D)):
        byq.append(dict(set=label,topic=qn[k],**stats([d for d in D if d['topic']==k])))
    for key in ('residual','cut'):
        for k in sorted(set(d[key] for d in D)):
            features.append(dict(set=label,key=key,value=k,**stats([d for d in D if d[key]==k])))
    if fresh:
        for key in ('batch','topic'):
            groups=[stats([d for d in D if d[key]==k])['extra'] for k in sorted(set(d[key] for d in D))]
            rng=random.Random(64019)
            dist=sorted(100*sum(rng.choices(groups,k=len(groups)))/len(D) for _ in range(20000))
            tab.append(dict(cluster=key,n=len(groups),positive=sum(g>0 for g in groups),lower=round(dist[500],4),upper=round(dist[19499],4)))
for name,values in [('outcomes',controls),('plans',cases),('summary',summ),('structure',features),('topics',byq),('caps',curves),('paired',tab)]:save(name,values)
print('Study65 passed: 3429 database records, 1143 plan/price pairs, 512 small graphs')


records=load('new.json')
extra=[d for d in cases if d['set']=='fresh' and d['fast']<=16<d['multi_start']]
inserted=[doi for d in extra for doi,y in zip(records[d['batch']]['doi'],records[d['batch']]['year']) if y>=d['cut']]
assert (len(extra),len(inserted),len(set(inserted)))==(8,418,384)
print('Fresh gains: 418 added rows, 384 distinct identifiers')
