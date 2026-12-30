"""Paired repository bootstrap and leave-one-out audit from Study 72 readbacks."""
import csv,json,random
from pathlib import Path
if not __debug__: raise RuntimeError('Keep assertions enabled')
root=Path(__file__).resolve().parents[1]
out=root/'output'/'73'
out.mkdir(exist_ok=True,parents=True)
def load(f):return json.loads((root/f).read_bytes())
def rows(f):
    with (root/'output'/f).open(newline='') as fp:return list(csv.DictReader(fp))
windows=load('Study71/input.json')
memory=load('Study71/memory.json')
repos=list(dict.fromkeys(x['repo'] for x in windows))
assert len(windows)==208 and len(repos)==13
assert repos==[n for n,v in load('Study71/refs.json').items() if v]
keys=('fixed_open','exact_open','fixed','tt')
results={}
for (i,case,order,arm,p),state in load('Study72/repair.json'):
    if order!='original':continue
    assert case in ('stable','renamed','switch') and arm in keys
    goal=memory[i]['queue'] ^ int(case=='switch')
    expected=[j for j,row in enumerate(windows[i]['rows']) if row[-1]>=20]
    changed=[k for k,slot in enumerate(state) if slot!=['previous','pending',1]]
    assert len(changed)<=1
    if changed:
        assert changed==[p] and state[p][1:]==[None,1]
        assert json.loads(state[p][0])==expected
    fx=results.setdefault((i,case),{})
    assert arm not in fx
    fx[arm]='held' if not changed else ('safe' if p==goal else 'wrong')
assert len(results)==624
for r in rows('71/detail.csv'):
    if r['scenario']=='supplied' or r['revoked']!='0' or r['policy'] not in keys:continue
    y=results[int(r['window']),r['scenario']][r['policy']]
    assert y==r['outcome'] or (y=='held' and r['outcome'] in ['intent','budget'])
byrepo=[]
for name in repos:
    sub=[r for (i,_),r in results.items() if windows[i]['repo']==name]
    assert len(sub)==48
    for r in sub:
        for a,b in zip(keys[:2],keys[2:]):
            assert r[b]==('safe' if r[a]=='safe' else 'held')
        assert r['fixed_open']=='held' or r['fixed_open']==r['exact_open']
    byrepo.append([sum(r[a]==status for r in sub) for a,status in [('fixed','safe'),('tt','safe'),('fixed_open','wrong'),('exact_open','wrong')]])
def total(sub):return [sum(v) for v in zip(*sub)]
assert total(byrepo)==[251,317,124,166]
def contrasts(a,b,c,d):return b-a,d-c
effects=[contrasts(*r) for r in byrepo]
rng=random.Random(71091)
boots=[total([effects[rng.randrange(13)] for _ in range(13)]) for _ in range(20000)]
with (out/'bootstrap.csv').open('w',newline='') as fp:
    wr=csv.writer(fp)
    wr.writerow(['contrast','delta','n','pp','lo_pp','hi_pp'])
    paired=rows('71/paired.csv')
    for j,(a,b,cols) in enumerate([('fixed','tt',['safe_pp','low','high']),('fixed_open','exact_open',['wrong_pp','low2','high2'])]):
        v=sorted(r[j] for r in boots)
        delta=total(effects)[j]
        pp=[x*100/624 for x in [delta,v[499],v[19499]]]
        old,=[r for r in paired if r['scenario']=='model_all' and r['first']==a and r['second']==b]
        assert [round(x,3) for x in pp]==[float(old[k]) for k in cols]
        wr.writerow([b+' - '+a,delta,624,*pp])
        print(a,b,pp)
with (out/'loo.csv').open('w',newline='') as fp:
    wr=csv.writer(fp)
    wr.writerow('omitted n correct_fixed_on correct_exact_on wrong_fixed_off wrong_exact_off correct_gain_pp wrong_gain_pp'.split())
    for j,name in enumerate(repos):
        vals=total(byrepo[:j]+byrepo[j+1:])
        wr.writerow([name,576,*vals,*[round(100*x/576,6) for x in contrasts(*vals)]])
print('PASS: 624 paired proposals, 13 repository exclusions, Study 71 and 72 agree')
