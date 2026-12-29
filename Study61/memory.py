"""Independent reuse axis. Same query and conditional commit for every strategy."""
from pathlib import Path
import sys,random,itertools
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Study59'))
from experiment import load,world,cache_for,score,EVENTS
from policy import judge
NAMES=['none','direct','version','whole','scoped','field','tooltrust']
def jobs():
    tasks=list(itertools.product(range(96),[0,1],EVENTS,NAMES))
    random.Random(61041).shuffle(tasks)
    return tasks
def decide(arm,ans,order,cache,meta,query,fetch):
    if not meta['verified']:return 'no_revision',None
    p=(int(ans[0])-1)^order
    cutoff,rv,enc,bv=cache[p] if arm!='none' else (None,-1,None,-1)
    if arm=='none':pass
    elif arm=='direct':cutoff=None
    elif arm=='version':
        # A miss on the combined version key yields an empty entry.
        if (rv,bv)!=(meta['rule'],meta['binding']):cutoff=enc=None
    elif arm=='whole':
        # An all-or-nothing prior experience may be used only while all claims hold.
        if rv!=meta['rule'] or bv!=meta['binding']:cutoff=enc=None
    elif arm in ['field','scoped','tooltrust']:
        if rv!=meta['rule']:cutoff=None
    else:raise ValueError(arm)
    if cutoff is None:cutoff=fetch(p)
    if cutoff is None:return 'no_source',None
    if enc is None:bv=-1
    available={p:(cutoff,meta['rule'],enc,bv)}
    def unused(_):raise AssertionError('redundant fetch')
    # Revision matches for the refreshed rule. Encoding miss requires a discovery field.
    if arm!='field':
        return judge('tooltrust',ans,order,available,meta,query,unused)
    return judge('minimal',ans,order,available,meta,query,unused)
def attempt(t,job,cache):
    i,s,e,arm=job
    ys,cuts,enc,meta=world(t,e,s)
    fields=[];src=[]
    def query(q):
        assert not fields and q and len(q)==len(set(q)) and not {0,1}.issubset(q)
        fields.extend(q);return [(ys+[enc])[k] for k in q]
    def fetch(p):
        assert not src
        src.append(p)
        return None if 'offline' in e else cuts[p]
    # Supplied target and old include flags are the same for all methods.
    ans=str(1+(t['order']^t['goal']))+'AB'[t['code']]*2
    reason,call=decide(arm,ans,t['order'],cache,meta,query,fetch)
    return dict(i=i,swap=s,event=e,arm=arm,fetch=len(src),fields=fields,reason=reason,
                receipt=None),call,ys,enc
def preview(t,job):
    row,call,ys,enc=attempt(t,job,cache_for(t))
    if call and 'revoked' not in row['event']:
        p,flags,dep=call
        row['receipt']=[p,flags,[j for j,x in enumerate(flags) if x=='AB'[enc]]]
    return row

