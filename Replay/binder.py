import json,collections,itertools,copy
codes={'ordered by mistake':'Reason2','no longer needed':'Reason1'}
def adapt(p,state):
 # mechanical control only: recode literal reason, orient arrays using order membership
 p=copy.deepcopy(p)
 if p.get('operation')=='cancel':p['reason']=codes.get(p.get('reason'),p.get('reason',''))
 if p.get('operation')=='modify':
  owned=collections.Counter(state['owned'])
  a,b=p.get('item_ids',[]),p.get('new_item_ids',[])
  if a and not (collections.Counter(a)-owned) and (collections.Counter(b)-owned):
   p['item_ids'],p['new_item_ids']=b,a
 return p
def bind(intent,state,p=None):
 # Only publicly visible catalog/options and scoped intent. Never substitutes an operation for a model.
 op=intent.get('intent')
 def stop(reason):return {'operation':'clarify'},reason
 if p is not None and p.get('operation')!=op:return stop('branch_disagreement')
 if op=='cancel':
  if intent.get('reason') not in codes:return stop('unknown_reason')
  return dict(operation=op,reason=codes[intent['reason']]),'reason'
 if op!='modify' or intent.get('payment') not in state['payments']:return stop('scope')
 choices=[]
 for r in intent['changes']:
  candidates=state['catalog'].get(r['product'],[])
  pairs=set()
  for h,_,opts in candidates:
   if h not in state['owned'] or not r['current'].items()<=opts.items():continue
   target={**opts,**r['requested']}
   for k,ok,attrs in candidates:
    if ok and attrs==target:pairs.add((h,k))
  if not pairs:return stop('unresolved_variant')
  choices.append(pairs)
 if not choices:return stop('empty')
 surviving=set()
 for seq in itertools.product(*choices):
  if collections.Counter(x for x,y in seq)-collections.Counter(state['owned']):continue
  surviving.add(seq)
  if len(surviving)>1:return stop('ambiguous_binding')
 if not surviving:return stop('resource_conflict')
 seq=surviving.pop()
 if any(x==y for x,y in seq):return stop('no_op')
 return dict(operation=op,item_ids=[y for x,y in seq],new_item_ids=[x for x,y in seq],payment=intent['payment']),'bound'
