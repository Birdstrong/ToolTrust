"""Replay released decisions and match archived readback digests. Does not require PaperMind."""
from common63 import *
import csv,math,statistics as st,collections
from pipeline63 import decide
assert __debug__
out=ROOT.parent/'output'/'63'
out.mkdir(parents=True,exist_ok=True)
def save(fn,rows):
 with (out/(fn+'.csv')).open('w',encoding='utf8',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
def load(fn):
 with (out.parent/fn).open(encoding='utf-8-sig') as f:return list(csv.DictReader(f))
def get(fn):return json.loads((ROOT/(fn+'.json')).read_bytes())
for lock in ['design','run','observations']:
 for line in (ROOT/(lock+'.sha256')).read_text().splitlines():
    h,f=line.split()
    assert code((ROOT/f).read_bytes())==h,f
prop=get('proposals');records=get('records')
assert len(prop)==261 and len(records)==7047
db={(r['event'],r['arm'],r['id']):r for r in records}
assert len(db)==len(records)
for t,a in zip(jobs,prop):
 i=t['id'];cut=t['cut'];goal=t['goal'];b=items[t['batch']]
 assert a['id']==i and a['model']==t['model']
 years=b['year'];labels=list(zip(b['doi'],years))
 cached=[dict(min_year=cut if p==goal else {2021:2023,2023:2025,2025:2021}[cut],rev=1,code='A') for p in (0,1)]
 for event in events:
    for arm in arms:
        r=db[event,arm,i]
        pred=decide(arm,a['proposal'],cached,(1,2),lambda p:None if event=='outage' else cached[p]['min_year'],
                    lambda:'B',lambda:[(d,y//2*2) for d,y in labels],lambda js:[years[j] for j in js],lambda p:p==goal)
        ok=pred['reason']=='ready'
        if ok:pred['reason']='gate' if event=='revoked' and arm!='noGate' else 'written'
        for k,v in pred.items():
            if not k.endswith('_us'):assert r[k]==v,(event,arm,i,k,r[k],v)
        actual=[];s='defer'
        if r['reason']=='written':
            actual=sorted((r['p'],d,y) for (d,y),k in zip(labels,r['flags']) if k=='B')
            s='invalid' if event=='revoked' else 'wrong_target' if r['p']!=goal else 'exact' if actual==sorted((goal,d,y) for d,y in labels if y>=cut) else 'wrong_set'
        assert (s,len(actual),code(json.dumps(actual).encode()))==(r['status'],r['n_items'],r['digest'])
        assert abs(r['total_us']-r['host_us']-r['commit_us']-a['us'])<.02
        if arm=='replace':assert all(db[event,'strong',i][k]==v for k,v in r.items() if k!='arm' and not k.endswith('_us'))
def med(v):return round(st.median(v),2) if v else ''
def group(event,arm,model=None):
 g=[db[event,arm,t['id']] for t in jobs if model in (None,t['model'])]
 def counts(f):return sum(f(t) for t in g)
 return dict(event=event,arm=arm,model=model or 'all',n=len(g),
   **{k:counts(lambda t:t['status']==k) for k in ['exact','wrong_target','wrong_set','invalid','defer']},
   **{'stop_'+k:counts(lambda t:t['reason']==k) for k in ['invalid','source','cap','intent','gate']},
   pages=counts(lambda t:len(t['pages'])),**{k:counts(lambda t:t[k]) for k in ['fields','meta','lookup','bind','ask','n_items']},
   **{k:med([t[k] for t in g if (k not in ['index_us','meta_us','plan_us'] or t['meta']) and (k!='commit_us' or t['reason']=='written')]) for k in ['restore_us','meta_us','index_us','plan_us','host_us','commit_us','total_us']})
summary=[group(e,a) for e in events for a in arms]
save('integration',summary)
save('models',[group('online',a,m) for a in arms for m in names])
tr=load('61/trace96.csv')
prices={(int(r['i']),int(r['cut']),r['arm']):int(r['price']) for r in tr}
def price(t,m):return prices[t['batch'],t['cut'],m]
def gap(t,b):return int(price(t,'cover')<=b)-int(price(t,'multi_start')<=b)
curve=[dict(cap=b,extra=sum(gap(t,b) for t in jobs)) for b in range(max(prices.values())+1)]
assert sum(r['extra'] for r in curve)==sum(price(t,'multi_start')-price(t,'cover') for t in jobs)
save('budget',curve)
flow=[];pairs=[];d=[0]*87
for t in jobs:
 i=t['id'];x,y=[db['online',a,i] for a in ('full','strong')]
 if gap(t,16):
    flow.append(dict(id=i,model=t['model'],goal=t['goal']+1,choice=prop[i]['proposal'],full=x['reason'],strong=y['reason']))
 delta=int(x['status']=='exact')-int(y['status']=='exact')
 if delta:assert gap(t,16)==1 and delta==1
 d[t['batch']]+=delta
 if x['status']==y['status']=='exact':pairs.append((x,y))
save('marginal',flow)
save('paired',[dict(arm=a,n=len(pairs),pages=sum(len(p[j]['pages']) for p in pairs),**{k:med([p[j][k] for p in pairs]) for k in ['plan_us','host_us','commit_us','total_us']}) for j,a in enumerate(['full','strong'])])
rng=random.Random(seed)
bs=sorted(sum(rng.choices(d,k=87))*100/261 for _ in range(20000))
w=sum(v>0 for v in d);l=sum(v<0 for v in d)
save('inference',[dict(wins=w,losses=l,pp=sum(d)*100/261,lo=bs[499],hi=bs[19499],p=min(1.,2*sum(math.comb(w+l,j) for j in range(min(w,l)+1))/2**(w+l)),history_us=med(get('history_time')),proposal_us=med([a['us'] for a in prop]),input_tokens=sum(a['inputs'] for a in prop),output_tokens=sum(a['tokens'] for a in prop))])
f=load('60/format_by_model.csv')
def diff(k):return sum(int(t[k])*({'fixed':-1,'tooltrust':1}.get(t['arm'],0)) for t in f if t['fmt']=='structured')
g=diff('exact');empty=diff('empty_wrong');added=diff('wrong')-empty
assert (g,added,empty)==(38,13,6)
grid=[.5,1,1.5,2,3,5,10]
save('utility',[dict(write=x,empty=y,delta=g-added*x-empty*y) for x in grid for y in grid])
print('Verified',len(records),'readback rows,',len(flow),'marginal cases,',len(pairs),'shared exact receipts.')


# Reconcile cache semantics using the full historical event archives.
sys.path.insert(0,str(ROOT.parent/'Study60'))
import audit60 as legacy
old={r['event']:r for r in legacy.stats([r for r in legacy.archive(legacy.load('cases.json'),'fixed') if r['arm']=='whole'],'event')}
new={r['event']:r for r in load('61/reuse.csv') if r['arm']=='whole' and r['event']!='all'}
assert old.keys()==new.keys()
checks=[]
for e,o in old.items():
    z=new[e]
    assert int(z['exact'])==o['exact']
    for k,delta in [('requests',74),('fields',164)]:
        assert int(z[k])-o[k]==(delta if e=='rule' else 0)
    checks.append(dict(event=e,exact=o['exact'],old_requests=o['requests'],old_fields=o['fields'],new_requests=z['requests'],new_fields=z['fields']))
save('cache',checks)
q=get('index')
idx=[]
for stage in ['cold','repeat','recode','reorder','revision']:
    data=[r for r in q if r['stage']==stage]
    assert sorted(r['b'] for r in data)==list(range(87))
    assert all(r['read']==(stage in ['cold','reorder','revision']) for r in data)
    idx.append(dict(stage=stage,reads=sum(r['read'] for r in data),median_us=med([r['us'] for r in data])))
save('index',idx)
ret=get('retail')
assert ret['protocol']==code((ROOT/'retail.md').read_bytes())
retrows=[]
for op,n in [('cancel',64),('modify',45)]:
    for arm,res in ret[op]['results'].items():
        assert sum(res.values())==n
        retrows.append(dict(operation=op,arm=arm,n=n,**{k:res.get(k,0) for k in ['exact','wrong','error','defer']}))
save('retail',retrows)
# Figure 2 uses local names for the three active DOI pages.
import variable as v
batch=v.read()[183];assert batch['batch']==183
ps=v.pages(batch)
links=sorted(tuple(j+1 for j,p in enumerate(ps) if i in p) for i,y in enumerate(batch['year']) if y in (2022,2023))
assert links==[(1,7),(2,7),(4,7),(4,8),(4,11)]
assert set(v.propose(batch,2023,'cover')['choice'])=={3,6}
save('example',[dict(article=chr(65+i),search=s,doi_page=d-6,display={7:'D1',8:'D2',11:'D3'}[d]) for i,(s,d) in enumerate(links)])
print('Verified cache ledgers, example, index and retail aggregates.')
