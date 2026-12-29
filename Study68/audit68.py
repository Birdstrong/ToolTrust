"""No service imports. Verify persisted record sets, evidence budgets, and summary counts."""
from labels68 import inputs,root
from design import task,N,read,here,resolve,data
from audit67 import oracle,ok
from collections import Counter
import csv,itertools,re,math,hashlib,sys
def table(name,rows):
 out=root.parent/'output'/'68';out.mkdir(parents=True,exist_ok=True)
 with (out/(name+'.csv')).open('w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
 print(name,*[list(x.values()) for x in rows],sep='\n')
def audit():
 for name,h in read(root/'runlock.json').items():
    p=next(d/name for d in [root,here,root.parent/'Study64',root.parent/'Study65'] if (d/name).is_file())
    assert hashlib.sha256(p.read_bytes()).hexdigest()==h,p
 old=read(here/'old.json');history=read(here/'history.json');verified=read(here/'verified.json')
 reasons=[]
 for i,(x,s) in enumerate(zip(old,history)):
    assert x['id']==i and ok(s,i,True)==verified[i]
    if 'p' not in s:why='asked' if x['proposal']=='ASK' else 'malformed'
    else:
        articles,rpt=oracle(i,True)
        assert [v[0] for v in s['items']]==[v[0] for v in articles] and not s['illegal']
        wrong=s['p']!=task(i)['p']
        bad=s['report']!=rpt
        why=['verified','incomplete','destination','both'][2*wrong+bad]
    reasons.append(why)
 table('formation',[dict(reason=k,total=reasons.count(k),**{m:sum(a==k and b['model']==m for a,b in zip(reasons,old)) for m in ['Qwen','Gemma','Llama']}) for k in ['verified','asked','malformed','incomplete','destination','both']])
 trials=read(root/'trials.json')
 assert len(trials)==29*N
 calls=[{(x['id'],x['mode']):x['proposal'] for x in read(here/(k+'.json'))} for k in ('current','judge')]
 groups={};summary=[];outcomes={}
 for j in range(0,len(trials),N):
    rows=trials[j:j+N];keys=['event','arm','gate','mode']
    header={k:rows[0][k] for k in keys};event,arm,gate,m=header.values()
    key=tuple(header.values());assert key not in groups;groups[key]=rows
    counter=Counter();success=set()
    for i,r in enumerate(rows):
        assert i==r['id'] and all(r[k]==header[k] for k in keys)
        assert r['proposal']==calls[0][i,m] and r['review']==(None if gate=='evidence' else calls[1][i,m])
        ref=resolve(i,m,verified[i])
        s=r['state'];written='p' in s
        assert written==(r['reason']=='written') and not s['illegal']
        assert len(set(r['pages']))==len(r['pages'])<=4
        if event in ('conflict','revoked'):assert not written
        if event=='offline':assert r['lookups']==0
        counter.update(pages=len(r['pages']),queries=r['lookups'],blocked=int(r['reason']=='revoked'))
        if r['reason'] in ('written','revoked'):
            ids,counts=oracle(i,False)
            assert r['report']==counts and sorted(r['ids'])==[x[0] for x in ids]
            b=data[i];order=sorted(range(24),key=b['doi'][24:48].__getitem__)
            covered=set()
            for z in r['pages']:
                assert 0<=z<12
                covered.update((list(range(24)) if z<6 else order)[z%6*4:z%6*4+4])
            disputed={j for j,y in enumerate(b['year'][24:48]) if y//2*2==task(i)['cut']-1}
            assert disputed<=covered
        if not written:continue
        assert s['report']==counts and s['p']==r['p'] and s['items']==[[k,task(i)['projects'][r['p']]] for k,_ in ids]
        assert s['p']==((int(r['proposal'])-1)^((i//6)%2))
        result='unsupported' if ref is None else ('wrong' if ref!=int(r['proposal'])-1 else 'safe')
        if gate!='agreement':assert result=='safe'
        counter[result]+=1
        if result=='safe':success.add(i)
        else:counter['nonempty']+=bool(ids)
    outcomes[key]=success
    summary.append(dict(**header,**{k:counter[k] for k in ['safe','wrong','unsupported','nonempty','pages','queries','blocked']},held=N-counter['safe']-counter['wrong']-counter['unsupported']))
 table('outcomes',summary)
 def armset(x):return outcomes['online',x,'evidence','explicit']
 transitions=[]
 for y,x in [('fast','direct'),('fast','memory'),('fast','field'),('fast','leaf')]:
    a,b=armset(y),armset(x);win=len(a-b);loss=len(b-a);n=win+loss
    p=min(1,2*sum(math.comb(n,j) for j in range(min(win,loss)+1))/2**n)
    transitions.append(dict(first=y,second=x,shared=len(a&b),wins=win,losses=loss,p=p))
 table('paired',transitions)
 for e in ['online','offline']:
    for x in ['leaf','fast']:
        for a,b in zip(groups[e,x,'evidence','explicit'],groups[e,'fast','evidence','explicit']):
            assert a['state']==b['state'] and a['lookups']==b['lookups'] and len(a['pages'])==len(b['pages'])
 labels=[]
 for v,items in read(root/'labels.json').items():
    assert len(items)==4*N
    for policy in ['default','first','explicit','deterministic']:
        c=Counter()
        for q,r in zip(inputs(),items):
            assert all(q[k]==r[k] for k in q)
            norm=lambda s:re.sub('[^a-z0-9]',' ',s.lower()).strip()
            manual=[j for j,t in enumerate(q['labels']) if norm(t)==norm(q['q'])]
            matches=manual if policy=='deterministic' else r['default' if policy=='default' else 'explicit']
            assert r['explicit']==manual
            choice=matches[0] if (len(matches)==1 or policy=='first' and matches) else None
            if q['mode']=='collision':
                assert len(manual)==2
                c['ambiguous_accept']+=choice is not None
            else:
                assert manual==[task(q['i'])['p']]
                c[q['mode']]+=choice==manual[0]
        labels.append(dict(version=v,policy=policy,**{k:c[k] for k in ['same','case','separator','ambiguous_accept']}))
 table('labels',labels)
 print('Study68 audit passed')
if __name__=='__main__':audit()
