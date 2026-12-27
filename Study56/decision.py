"""Decision function extracted from Study56. The caller supplies the two arrays."""
import re,itertools
schedules=['live','interface_off','revised','revised_off','revoked']
arms=['direct','whole','first','bounds','scoped','verify','auto']
def act(t,model,branch,arm,response):
    i=t['i'];target=t['goal'];order=t['order']
    out=dict(i=i,model=model,branch=branch,arm=arm,fetch=0,reads=0,attempt=0,blocked=0,commit=0,repaired=0,ms=0,reason='unrecognized')
    m=re.fullmatch(r'([12])([AB]{2})',response.strip())
    if arm!='auto':
        if not m:return out
        chosen=(int(m[1])-1)^order
        if chosen!=target:return dict(out,reason='project mismatch')
    # A trusted project id is available for scope enforcement in every policy.
    # Current source response is not available to the policy until it fetches.
    name,cut,stored=cards[i][target]
    rule_rev=1+int(branch in ('revised','revised_off'))
    binding_changed=int(branch=='interface_off')
    ctx_binding=t['bind']^binding_changed
    if arm=='direct' or (arm=='whole' and binding_changed) or stored!=rule_rev:
        out['fetch']=1
        if branch in ('interface_off','revised_off'):return dict(out,reason='unverified source')
        if rule_rev==2:cut={2021:2023,2023:2025,2025:2021}[cut]
    opts=[(x[2]//2*2,x[2]//2*2+1) for x in t['pair']]
    # First and scoped use the same release rule. Bounds uses a separate implementation.
    if arm=='bounds':
        relevant=[j for j,(lo,hi) in enumerate(opts) if lo<cut<=hi]
        if relevant:
            j=relevant[0];y=t['pair'][j][2];opts[j]=(y,y);out['reads']=1
        if any(lo<cut<=hi for lo,hi in opts):return dict(out,reason='budget')
        mask=tuple(lo>=cut for lo,hi in opts)
    else:
        def effects():return {tuple(x>=cut for x in pair) for pair in itertools.product(*opts)}
        if len(effects())>1:
            j=0 if arm=='first' else next(j for j,pair in enumerate(opts) if len({y>=cut for y in pair})>1)
            opts[j]=(t['pair'][j][2],);out['reads']=1
        if len(effects())!=1:return dict(out,reason='budget')
        mask=effects().pop()
    schema=('BA' if ctx_binding else 'AB')
    codes=''.join(schema[int(not x)] for x in mask)
    if arm=='verify' and codes!=m[2]:return dict(out,reason='mismatch')
    if arm!='auto':out['repaired']=int(codes!=m[2])
    return dict(out,attempt=1,reason='submit',codes=codes,revision=rule_rev,project=target)
