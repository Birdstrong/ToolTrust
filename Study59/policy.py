"""Host side. No goal, answer key, actual year or new binding as a free input."""
from itertools import product,combinations
import re
ARMS=('replay','rebind','fixed','whole','bounds','engineering','minimal','tooltrust','no_gate','full','lookup')
EVENTS=('stable','binding','rule','offline','binding_offline','unverified','revoked','binding_revoked','rule_offline')
def judge(arm,answer,order,cache,meta,query,fetch):
    if answer in ('ASK','-'):return ('clarification' if answer=='ASK' else 'format',None)
    m=re.fullmatch(r'([12])([AB]{2})',answer)
    if not m:raise ValueError(answer)
    p=(int(m[1])-1)^order
    if p not in meta['projects']:return 'unauthorized',None
    if not meta['verified']:return 'no_revision',None
    cut,rev,enc,version=cache[p]
    if arm=='lookup' or meta['rule']!=rev or (arm=='whole' and meta['binding']!=version):
        cut=fetch(p)
        if cut is None:return 'no_source',None
    encs=[enc] if meta['binding']==version else [0,1]
    years=[(lo,lo+1) for lo in meta['years']]
    trace=[]
    def ask(fields):
        nonlocal encs
        for j,v in zip(fields,query(fields)):
            if j==2:encs=[v]
            else:years[j]=(v,)
            trace.append(j)
    def submit(code):
        # The only allowed edit is replacement of import flags within the proposed project.
        deps={'rule':meta['rule'],'binding':meta['binding'],'grant':meta['projects'][p],
              'target':meta['target'],'docs':meta['docs']}
        return 'ready',(p,code,deps)
    if arm=='replay':return submit(m[2])
    if arm=='rebind':
        if len(encs)>1:ask((2,))
        return submit(''.join('AB'[int(c=='B')^enc^encs[0]] for c in m[2]))
    if arm=='full':ask((0,2));ask((1,))
    if arm in ('bounds','minimal','engineering','fixed','full'):
        def disputed():return [i for i,r in enumerate(years) if min(r)<cut<=max(r)]
        d=disputed()
        if d or len(encs)>1:
            if arm=='minimal' and len(d)>1:return 'budget',None
            if arm=='fixed':ask((0,2))
            elif arm=='engineering':
                # Equal prior, unit cost. Maximize separated pairs of different
                # (outcome,call) classes, preferring the bundle on ties.
                worlds=list(product(*years,encs))
                labels=[(a>=cut,b>=cut,e) for a,b,e in worlds]
                edges=[(worlds[a],worlds[b]) for a,b in combinations(range(len(worlds)),2) if labels[a]!=labels[b]]
                def gain(q):return sum(any(a[j]!=b[j] for j in q) for a,b in edges)
                ask(max([(0,2),(1,2),(0,),(1,),(2,)],key=gain))
            else:ask(tuple(d[:1]+([2] if len(encs)>1 else [])))
        if disputed() or len(encs)>1:return 'budget',None
        return submit(''.join(('AB','BA')[encs[0]][int(min(r)<cut)] for r in years))
    # Decision and action certificate for this independent product interface.
    # Omit an observation only if every value gives the same effect and call.
    masks=[{v>=cut for v in r} for r in years]
    need=[i for i,s in enumerate(masks) if len(s)>1]
    if len(need)>1:return 'budget',None
    if len(encs)>1:need.append(2)
    if need:ask(tuple(need))
    votes=set()
    for a,b,e in product(*years,encs):
        keep=(a>=cut,b>=cut)
        votes.add((keep,''.join(('AB','BA')[e][int(not y)] for y in keep)))
    if len(votes)!=1:return 'budget',None
    return submit(votes.pop()[1])

