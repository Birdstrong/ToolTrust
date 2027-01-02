"""Read-only checks for selected Paper84 endpoints. Standard library only."""
from pathlib import Path
from collections import Counter,defaultdict
from statistics import median
import csv,hashlib,sys
base=Path(__file__).resolve().parent
if not __debug__:raise SystemExit("Use Python without -O.")
for line in (base/'SHA256SUMS').read_text(encoding='utf8').splitlines():
    digest,filename=line.split('  ',1)
    assert hashlib.sha256((base/filename).read_bytes()).hexdigest()==digest,filename
print('Archive manifest OK')
def rows(key):
    with (base/'evidence'/key).open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
def subset(key,**constraints):
    return [x for x in rows(key) if all(x[k]==v for k,v in constraints.items())]

# Compare matched proposals, never differences in unpaired totals.
s={r['arm']:r for r in rows('60/supplied.csv')}
assert [int(s[a]['exact']) for a in ['whole','fixed','engineering','minimal','tooltrust']]==[680,643,852,852,852]
assert (s['tooltrust']['legal'],s['tooltrust']['fields'],s['engineering']['fields'])==('1344','1098','2000')
r=subset('60/transitions.csv',event='stable')
assert len({(x['i'],x['model']) for x in r})==len(r)==288
assert all(x['before']=='budget' or x['before']==x['after'] for x in r)
inc=Counter(x['after'] for x in r if x['before']=='budget' and x['after']!='budget')
assert inc==dict(exact_added=31,exact_empty=7,wrong_project_added=13,wrong_project_empty=6)
print('PaperMind 1344 authorized trials: whole 680, per-field and ToolTrust 852. Separate 288 proposals: +38 correct, +19 wrong (13 nonempty).')

fresh=subset('65/plans.csv',set='fresh',price='unit')
assert len(fresh)==360 and all(int(x['fast'])==int(x['cover'])==int(x['leaf']) for x in fresh)
failed=[x for x in fresh if int(x['multi_start'])>16]
assert len(failed)==140 and sum(int(x['fast'])<=16 for x in fresh)==228
assert Counter(int(x['fast']) for x in failed if int(x['fast'])<=16)=={16:8}
print('Table 3: 8 recoverable, 132 infeasible, 228 exact and Leaf completions.')
totals={}
for arm,want in [('leaf',(38,289,560728700)),('sparse',(0,290,257308200)),('hybrid',(0,290,280400300))]:
    r=subset('69/paired.csv',arm=arm)
    assert len({(x['batch'],x['cutoff']) for x in r})==len(r)==528
    d=Counter()
    for x in r:d[x['topic']]+=int(x['total_ns'])
    assert (sum(int(x['gap'])>0 for x in r),sum(int(x['committed']) for x in r),sum(d.values()))==want
    totals[arm]=d
for k,w in [('leaf',30),('hybrid',29)]:
    d=totals[k]
    v=totals['sparse']
    assert len(d)==len(v)==30 and set(d)==set(v) and sum(v[t]<d[t] for t in d)==w
    print('528 decisions, uncapped local validation vs',k, '%.2f%% reduction, wins'% (100*(1-sum(v.values())/sum(d.values()))),w,'of 30 topics')
print('Separate capped imports: Leaf 289, C2 290.')

r=rows('71/detail.csv')
def arm(a,revoke='0'):
    z=[x for x in r if x['scenario']!='supplied' and x['revoked']==revoke and x['policy']==a]
    m={(x['window'],x['scenario']):x for x in z}
    assert len(m)==len(z)==624 and len({x['repo'] for x in z})==13
    return m
tables={'fixed_open':(251,124,249,99960),'exact_open':(317,166,141,119034),'fixed':(251,0,373,69022),'tt':(317,0,307,78778),'recompute':(215,0,409,66282),'leaf':(317,0,307,78798),'portfolio':(317,0,307,78791)}
out={}
for k,want in tables.items():
    aa=arm(k)
    out[k]={i:x['outcome'] for i,x in aa.items()}
    c=Counter(out[k].values())
    assert (c['safe'],c['wrong'],c['budget']+c['intent'],sum(int(x['charged']) for x in aa.values()))==want,k
    assert all(int(x['charged'])<=512 for x in aa.values())

tt=arm('tt')
for k in tables:
    assert all(all(x[col]==tt[i][col] for col in ['repo','model','proposed','expected']) for i,x in arm(k).items())
def transitions(a,b):
    return Counter((out[a][i],out[b][i]) for i in out[a])
assert transitions('recompute','tt')=={('safe','safe'):215,('budget','safe'):102,('intent','intent'):207,('budget','budget'):100}
assert transitions('fixed','tt')=={('safe','safe'):251,('budget','safe'):66,('intent','intent'):207,('budget','budget'):100}
assert transitions('exact_open','tt')=={('safe','safe'):317,('wrong','intent'):166,('budget','intent'):41,('budget','budget'):100}
assert transitions('fixed_open','exact_open')=={('safe','safe'):251,('budget','safe'):66,('budget','wrong'):42,('wrong','wrong'):124,('budget','budget'):141}
assert out['tt']==out['leaf']==out['portfolio']
assert {i for i,x in arm('tt','1').items() if x['outcome']=='blocked'}=={i for i,x in tt.items() if x['outcome']=='safe'}
for a,lo,hi in [('recompute',11.86,21.15),('fixed',6.57,14.90)]:
    d,=subset('71/paired.csv',scenario='model_all',first=a,second='tt')
    assert [round(float(d[k]),2) for k in ('low','high')]==[lo,hi]
    print('Table 6:',a,'-> tt, extra',d['additional'],'correct, 95% CI for difference',lo,hi,'pp')
print('Table 6: target check retained 317 and prevented 166. Another 41 already over budget. Revocation blocked all 317.')
for pol in ['tt','leaf','portfolio']:
    ok=[x for x in arm(pol).values() if x['outcome']=='safe']
    print(pol,'matched 317, median plan %.1f us, local %.4f ms'%(median(int(x['plan_ns']) for x in ok)/1e3,median(int(x['total_ns']) for x in ok)/1e6))
bounds=rows('71/bounds.csv')
assert len(bounds)==208 and sum(int(x['lower'])>512 for x in bounds)==sum(int(x['minimum'])>512 for x in bounds)==47
for ds,n,w in [('git',13,70.8),('lit',176,7.9),('stress',35,None)]:
    raw=defaultdict(lambda:defaultdict(list))
    for x in rows('75/'+ds+'.csv'):raw[x['name']][x['mode']].append(int(x['init_ns'])+int(x['refresh_ns']))
    assert len(raw)==n
    ref={k:min(median(v['1']),median(v['2'])) for k,v in raw.items()}
    test={k:median(v['3']) for k,v in raw.items()}
    if ds=='stress':
        for k,p in [('n100000_p1',72.1),('n100000_p25',-8.5)]:assert round(100*(1-test[k]/ref[k]),1)==p
    else:
        assert round(100*(1-sum(test.values())/sum(ref.values())),1)==w
        print('Repair:',ds,n,'traces, savings',w,'%')
for k,w in [('best3',12.1),('best5',4.1)]:
    x,=subset('83/paired.csv',source='83',baseline=k)
    assert int(x['n'])==36 and round(100*(1-float(x['tt_us'])/float(x['baseline_us'])),1)==w
e={x['arm']:int(x['safe']) for x in subset('82/summary.csv',source='82',model='Both')}
assert e['original']==231 and e['bound']==e['direct']==e['feedback']==288
print('Ranked reports and constrained proposals checked. Paper84 PASS')

