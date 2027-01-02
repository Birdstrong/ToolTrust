"""Reanalyse Study87 and Study86. Rebuild plans from the archived core. No inference."""
import csv, sys, random
from pathlib import Path
from collections import Counter, defaultdict
if not __debug__: raise SystemExit("Run without -O")
here = Path(__file__).resolve().parent
base = here.parent
out = here/'out'
out.mkdir(exist_ok=True)
def loadcsv(p):
    with (base/p).open(encoding='utf-8-sig',newline='') as f: return list(csv.DictReader(f))
def emit(stem,rows):
    with (out/(stem+'.csv')).open('w',encoding='utf-8',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader();w.writerows(rows)
events=loadcsv('Study87/out/events.csv')
repos=list(dict.fromkeys(x['repo'] for x in loadcsv('Study87/plans.csv')))
assert len(repos)==13 and len(events)==14976
rng=random.Random(71091)
# Common paired repository draws. Each repository has 16 windows x 3 scenarios.
draws=[[rng.randrange(13) for i in range(13)] for _ in range(20000)]
def interval(v,n=624):
    assert len(v)==13
    vals=sorted(sum(map(v.__getitem__,d)) for d in draws)
    return tuple(round(100*x/n,4) for x in (sum(v),vals[499],vals[19499]))
def contrast(a,prefix,col,unit):
    c=Counter(r['repo'] for r in a if col(r))
    v=[c[r] for r in repos]
    for key,num in zip(['pp','lo','hi'],interval(v)):
        unit[prefix+'_'+key]=num
grouped=defaultdict(list)
for r in events:
    if r['paired']=='True':continue
    assert r['fixed']=='held' or r['fixed']==r['exact']
    assert r['gate']==('ok' if r['exact']=='ok' else 'held')
    grouped[r['model'],r['format'],r['k']].append(r)
assert len(grouped)==18
summary=loadcsv('Study87/out/summary.csv')
rows=[]
for (model,fmt,k),a in sorted(grouped.items()):
    assert len(a)==624 and set(Counter(r['repo'] for r in a).values())=={48}
    assert len({(r['window'],r['scenario']) for r in a})==624
    old,=[r for r in summary if (r['model'],r['format'],r['k'],r['condition'])==(model,fmt,k,'all')]
    row=dict(model=model,format=fmt,k=k,n=len(a))
    for plan in ['fixed','exact']:
        for flag in ['ok','wrong','held']:
            row[plan+'_'+flag]=sum(r[plan]==flag for r in a)
        for f in ['ok','wrong']:
            assert row[plan+'_'+f]==int(old[('fixed_' if plan=='fixed' else '')+f])
        row[plan+'_coverage_pct']=round(100*(624-row[plan+'_held'])/624,4)
        row[plan+'_wrong_per_write_pct']=round(100*row[plan+'_wrong']/(624-row[plan+'_held']),4)
    for flag in ['ok','wrong','issued']:
        score=lambda r:r['fixed']=='held' and (r['exact']!='held' if flag=='issued' else r['exact']==flag)
        row['added_'+flag]=sum(score(r) for r in a)
        contrast(a,flag,score,row)
    assert row['added_ok']+row['added_wrong']==row['added_issued']
    rows.append(row)
emit('pairs',rows)
print('Paired policy differences')
for f in ['added_ok','added_wrong','wrong_pp','wrong_lo','wrong_hi','added_issued']:
    print(f,min(x[f] for x in rows),max(x[f] for x in rows))
# Validate the fixed-position contrasts, separating changes from the policy comparison.
key=lambda x:(x['model'],x['format'],x['k'],x['window'])
st={key(x):x for x in events if x['scenario']=='stable'}
mt={key(x):x for x in events if x['paired']=='True'}
assert set(st)==set(mt) and len(st)==3744
for old in loadcsv('Study87/out/rename.csv'):
    if old['subset']!='all':continue
    keys=[j for j in st if j[:3]==(old['model'],old['format'],old['k'])]
    assert len(keys)==208 and all(st[j]['target_position']==mt[j]['target_position'] for j in keys)
    for c,r in [('stable',st),('renamed',mt)]:
        for t in ['ok','wrong']:
            assert sum(r[j]['exact']==t for j in keys)==int(old[t+'_'+c])
# Recompute both exact plan prices, Leaf and the portfolio from the same manifest.
core=Path(sys.argv[1]).resolve()/'Study71'
sys.path.insert(0,str(core))
from policy71 import info,select,check,enc,load,reconstruct,payload
wins=load(core/'input.json')
mem=load(core/'memory.json')
plans=loadcsv('Study87/plans.csv')
assert len(wins)==len(mem)==len(plans)==208
methods={'recompute':('cold','exact'),'leaf':('leaf','leaf'),'portfolio':('portfolio','portfolio'),'tt':('exact','exact')}
for i,(win,history,r) in enumerate(zip(wins,mem,plans)):
    pages,ms,w,bits=info(win,history)
    assert int(r['window'])==i and win['repo']==r['repo']
    assert len(enc([[p,y] for p,y in zip(pages,w) if p]))==int(r['manifest_bytes'])
    assert history['bits']==[j for j,x in enumerate(win['rows']) if x[2]>=10]
    for method,(label,solver) in methods.items():
        need=bits if method!='recompute' else (1<<len(win['rows']))-1
        pick,proof=select(solver,ms,w,need)
        if solver=='exact':check(ms,w,need,pick,proof)
        assert sum(w[p] for p in pick)==int(r[label])
        assert reconstruct([payload(win,pages[p]) for p in pick],need)==[j for j,x in enumerate(win['rows']) if x[2]>=20]
        assert int(r['cold'])>=int(r['exact'])
def identity(r):return (int(r['window']),r['scenario'])
trial=defaultdict(dict)
for r in loadcsv('Study86/detail.csv'):
    m=r['policy']
    if r['revoked']!='0' or r['scenario']=='supplied' or m not in methods:continue
    j=identity(r)
    assert j not in trial[m]
    trial[m][j]=r
    assert r['outcome'] in ['safe','budget','intent']
    assert (r['proposed']!=r['expected'])==(r['outcome']=='intent')
    if r['outcome']!='intent':
        assert int(r['planned'])==int(plans[j[0]][methods[m][0]])
        assert (int(r['planned'])<=512)==(r['outcome']=='safe')
cost=[];comp=[]
for h in (0,3,1,10):
    for b in (0,16,64):
        msets={}
        for m in methods:
            vv=trial[m]
            assert len(vv)==624 and set(vv)==set(trial['tt'])
            assert all((x['proposed'],x['expected'])==(trial['tt'][j]['proposed'],trial['tt'][j]['expected']) for j,x in vv.items())
            assert sum(r['outcome']=='intent' for r in vv.values())==207
            fit={j for j,r in vv.items() if r['outcome']!='intent' and
                 (int(r['planned'])+b)*(h or 1)+(int(plans[j[0]]['manifest_bytes']) if h else 0)<=512*(h or 1)}
            assert all(vv[j]['outcome']=='safe' for j in fit)
            msets[m]=fit
            cost.append(dict(policy=m,requests_per_manifest=h,extra_bytes=b,correct=len(fit),wrong=0,budget=417-len(fit),veto=207))
        assert msets['tt']==msets['leaf']==msets['portfolio']
        assert msets['recompute']<=msets['tt']
        gain=msets['tt']-msets['recompute']
        c=Counter(plans[j[0]]['repo'] for j in gain)
        pp,lo,hi=interval([c[t] for t in repos])
        comp.append(dict(shares=h,extra_bytes=b,without=len(msets['recompute']),with_flags=len(msets['tt']),gain=len(gain),gain_pp=pp,lo=lo,hi=hi))
        if not b:print(comp[-1])
for r in loadcsv('Study87/out/cost.csv'):
    if r['policy']!='exact_open':assert r in [{k:str(v) for k,v in c.items()} for c in cost]
emit('price',cost);emit('reuse',comp)

