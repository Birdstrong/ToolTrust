"""Shared host logic. Public metadata omits exact years. Receipt verification is separate."""
from common63 import *
import variable as v
def manifest(rows):
    assert len(rows)==96
    ps=v.pages({'doi':[r[0] for r in rows]})
    return ps,v.masks(ps),[r[1] for r in rows]
def decide(arm,proposal,cached,rev,rule,encoding,metadata,read,confirm):
    d=dict(reason='invalid',pages=[],fields=0,meta=0,lookup=0,bind=0,ask=0,cost=None,plan_us=0,index_us=0,meta_us=0,page_us=0,flags=None,p=None)
    if proposal in ('ASK','-'):return d
    p=int(proposal[0])-1;d['p']=p
    if arm=='replay':
        flags=proposal[1]*96
    else:
        entry=cached[p]
        reset=arm=='noC1' or (arm=='whole' and (entry['rev'],1)!=rev)
        if reset or entry['rev']!=rev[0]:
            d['lookup']=1
            cutoff=rule(p)
            if cutoff is None:return dict(d,reason='source')
        else:cutoff=entry['min_year']
        if reset or rev[1]!=1:
            d['bind']=1
            inc=encoding()
        else:inc=entry['code']
        assert inc=='B'
        if arm=='noC2':
            flags=(inc if proposal[1]==entry['code'] else 'A')*96
        else:
            started=clock()
            public=metadata()
            d.update(meta=1,meta_us=us(started))
            started=clock()
            ps,masks,lo=manifest(public)
            d['index_us']=us(started)
            alg={'strong':'multi_start','whole':'multi_start','field':'greedy','replace':'multi_start'}.get(arm,'cover')
            started=clock()
            chosen=v.plan(alg,masks,[1]*48,v.missing(lo,cutoff))
            d.update(plan_us=us(started),cost=len(chosen))
            if len(chosen)>16:return dict(d,reason='cap')
            d.update(pages=chosen,fields=len(chosen)*4)
            started=clock()
            flags=v.reconstruct(lo,cutoff,chosen,ps,lambda j:read(ps[j]))
            d['page_us']=us(started)
            if flags is None:return dict(d,reason='unknown')
    d['ask']=1
    if not confirm(p):return dict(d,reason='intent')
    return dict(d,reason='ready',flags=flags)

