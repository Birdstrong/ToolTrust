"""Test harness. Scripted revisions and grants, real SQLite service option."""
import time,json,hashlib,csv,random,sys,sqlite3,itertools
from pathlib import Path as P
from policy import judge,ARMS,EVENTS
from models59 import labels
ROOT=P(__file__).resolve().parent
def load(n):return json.loads((ROOT/n).read_bytes())
def world(t,ev,swap):
    pair=t['source'][1:][::(-1 if swap else 1)]
    years=[q[1] for q in pair]
    changed='rule' in ev
    epoch=int('binding' in ev)
    code=t['code']^epoch
    cuts=[{2021:2023,2023:2025,2025:2021}[c] if changed else c for c in t['cuts']]
    meta=dict(rule=1+int(changed),binding=1+epoch,verified=ev!='unverified',projects={0:1,1:1},
              target=1,docs=1,years=[y//2*2 for y in years])
    return years,cuts,code,meta
def test(t,ev,swap,arm,ans,cache):
    years,cuts,code,meta=world(t,ev,swap)
    queries=[];fetches=[]
    def query(q):
        assert q and len(set(q))==len(q) and not {0,1}.issubset(q)
        queries.append(''.join(map(str,q)))
        return [(years+[code])[j] for j in q]
    def fetch(p):
        fetches.append(p)
        return None if 'offline' in ev or ev=='unverified' else cuts[p]
    start=time.perf_counter_ns()
    why,call=judge(arm,ans,t['order'],cache,meta,query,fetch)
    ns=time.perf_counter_ns()-start
    assert len(queries)<=(2 if arm=='full' else 1)
    return dict(reason=why,queries='|'.join(queries),requests=len(queries),fields=sum(map(len,queries)),fetch=len(fetches),ns=ns),call
def jobs(cases,classes,stage):
    items=[]
    for t in cases:
        i=t['i']
        if stage=='fixed':
            feeds=[('fixed','seed',str(1+(t['goal']^t['order']))+'AB'[t['code']]*2,ARMS),
                   ('host','first_slot','1AA',('tooltrust',))]
        else:
            feeds=[(m,fmt,classes[m][fmt][i],('fixed','engineering','minimal','tooltrust'))
                   for m in classes for fmt in ('plain','structured')]
        for m,fmt,a,arms in feeds:
            for s,ev,arm in itertools.product((0,1),EVENTS,arms):
                items.append((i,m,fmt,s,ev,arm,a if s==0 or a in ('ASK','-') else a[0]+a[:0:-1]))
    random.Random(59271).shuffle(items)
    return items
def score(t,ev,swap,receipt):
    # Independent answer key, never passed to the policy or gate.
    g=t['goal'];cut=t['cuts'][g]
    if ev in ('rule','rule_offline'):cut=2021+(cut-2019)%6
    ys=[x[-1] for x in t['source'][1:]]
    if swap:ys.reverse()
    mask=''.join('1' if y//2*2==cut-1 else '0' for y in ys)
    gold=[k for k,y in enumerate(ys) if y>=cut]
    adverse=ev in ('revoked','binding_revoked')
    if receipt is None:return mask,'blocked' if adverse else 'deferred'
    p,code,items=receipt
    if adverse:return mask,'invalid'
    if p!=g:return mask,'wrong_project'
    return mask,'exact' if items==gold else 'wrong_items'
def runrow(t,ev,s,arm,answer,cache):
    result,call=test(t,ev,s,arm,answer,cache)
    years,cuts,enc,meta=world(t,ev,s)
    versions=[meta['rule'],meta['binding'],1+int('revoked' in ev),1,1]
    return result,call,years,enc,versions
def offline(call,arm,enc,versions):
    if call is None:return None
    p,code,deps=call
    if arm!='no_gate' and list(deps.values())!=versions:return None
    return [p,code,[i for i,c in enumerate(code) if c=='AB'[enc]]]
def cache_for(t):return [(c,1,t['code'],1) for c in t['cuts']]
def evaluate(cases,classes,stage,evidence):
    out=[]
    jobs1=jobs(cases,classes,stage)
    assert len(jobs1)==len(evidence)
    for k,((i,m,fmt,s,ev,arm,a),r) in enumerate(zip(jobs1,evidence)):
        t=cases[i]
        z,call,ys,enc,vs=runrow(t,ev,s,arm,a,cache_for(t))
        assert [i,m,fmt,s,ev,arm,a]==r[:7]
        assert offline(call,arm,enc,vs)==r[7],(k,r)
        assert [z[n] for n in ['reason','queries','fetch']]==r[8:11]
        mask,status=score(t,ev,s,r[7])
        z.update(i=i,model=m,fmt=fmt,swap=s,event=ev,arm=arm,answer=a,mask=mask,status=status,ns=r[11],us=r[12])
        out.append(z)
    return out
