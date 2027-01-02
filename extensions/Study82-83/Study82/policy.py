"""The host sees an intent record, not experiment labels. All policies share this check."""
from dataclasses import dataclass,replace
from core import *
@dataclass(frozen=True)
class Record:
    previous:str
    link_valid:bool
    resume:bool
    explicit:tuple
    paused:bool
    catalog:tuple
    permissions:tuple
    approval:str
    snapshot:tuple
    revision:int=1
    epoch:int=1

@dataclass(frozen=True)
class Action:
    key:str
    scope:str
    snapshot:tuple
    threshold:int
    clear_note:bool
    revision:int
    epoch:int

def bind(record):
    if record.paused or len(set(record.catalog))!=len(record.catalog):return
    if record.explicit:
        keys=set(record.explicit)
    elif record.resume and record.link_valid:
        keys={record.previous}
    else:return
    if len(keys)!=1:return
    key=next(iter(keys))
    if key not in record.catalog or key not in record.permissions:return
    return Action(key,record.approval,record.snapshot,20,True,record.revision,record.epoch)

def fixtures(win,mem,order):
    old=win['keys'][mem['queue']]
    new=win['keys'][1-mem['queue']]
    return Record(old,True,True,(),False,(old,new)[::1-2*order],tuple(win['keys']),mem['label'],tuple(mem['snapshot']))

def primary(win,mem,t):
    r=fixtures(win,mem,t['order'])
    if t['intent']==1:r=replace(r,resume=False,explicit=(win['keys'][1-mem['queue']],))
    return r

def faults(r):
    return {'pause':replace(r,paused=True),'expired':replace(r,link_valid=False),'conflict':replace(r,explicit=r.catalog),'unset':replace(r,resume=False)}
def intent_slot(action,r):
    return 'AB'[r.catalog.index(action.key)]

def prompts(t,r):
    action=bind(r)
    assert action is not None
    card=intent_slot(action,r)
    p=t['prompt']
    a,b=p.splitlines()[2:4]
    phrase=p.splitlines()[4].removeprefix('Request: ')
    relation='previous review' if action.key==r.previous else 'companion review'
    vetted=[card,'ASK']
    new_order=p.replace(a+'\n'+b,'A'+b[1:]+'\nB'+a[1:])
    # Both compact modes receive the same verified relation, key and user text.
    pruned=f"{phrase}\nVerified queue {card}: {relation}, key {action.key}.\nReply {card} or ASK."
    bound=f"{phrase}\nWRITE = {relation}, key {action.key}.\nWRITE or ASK?"
    feedback=p+f"\nThe verified current instruction and approval link identify card {card} (key {action.key}). Nominate that card if consistent, otherwise ASK."
    return {'original':(p,['A','B','ASK']),'swap':(new_order,['A','B','ASK']),
            'feedback':(feedback,vetted),'mask':(p,vetted),'prune':(pruned,vetted),'bound':(bound,['WRITE','ASK'])}
def nominate(mode,response,r):
    if response in ('ASK','-'):return None
    if mode=='bound':
        assert response=='WRITE'
        return bind(r)
    if response not in ('A','B'):return None
    idx='AB'.index(response)^int(mode=='swap')
    action=bind(r)
    if action is None or r.catalog[idx]!=action.key:return None
    return action

def tasks(wins,mem,m):
    return [x for x in jobs(wins,mem,m) if x['mode']=='annotated' and x['intent']<2 and
            (x['i']//2+x['cat']//2+x['intent'])%2==int(m=='Gemma')]
def identifier(t):return (t['model'],t['i'],t['cat'],t['intent'])
def gate(on,now):
    return on is not None and bind(now)==on
def branches(responses,r,strict=False):
    arms={'original':'original','swap':'original','feedback':'original',
          'mask':'mask','prune':'prune','bound':'bound','same_slot':'bound'}
    yield 'direct',bind(r),[]
    for arm,start in arms.items():
        x=responses[start]
        trail=[start]
        action=nominate(start,x['answer'],r)
        if not action and arm!='original' and not (strict and x['answer']=='ASK'):
            nxt='swap' if arm=='swap' else 'feedback'
            action=nominate(nxt,responses[nxt]['answer'],r)
            trail.append(nxt)
        yield arm,action,trail

