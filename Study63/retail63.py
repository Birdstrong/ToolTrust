"""Requires the specified EvolTool snapshot. Loads only the relevant invoke methods."""
import ast,copy,types,typing,collections,itertools,zipfile
from common63 import *
z=zipfile.ZipFile(sys.argv[1])
hashes={k:code(z.read(k)) for k in sorted(z.namelist())}
if (ROOT/'retail.json').exists():assert hashes==json.loads((ROOT/'retail.json').read_bytes())['hashes']
exclude=set()
for split,n in [('train',500),('dev',20),('test',115)]:
 tree=ast.parse(z.read('tasks_'+split+'.py'))
 ids=[k.value.value for k in ast.walk(tree) if isinstance(k,ast.keyword) and k.arg=='user_id' and isinstance(k.value,ast.Constant)]
 assert len(ids)==n;exclude.update(ids)
orders,users,products=[json.loads(z.read('data/'+name+'.json')) for name in ('orders','users','products')]
eligible={}
for oid,o in sorted(orders.items()):
 if o['user_id'] not in exclude and o['status']=='pending':eligible.setdefault(o['user_id'],oid)
reasons=['no longer needed','ordered by mistake']
def case(uid,oid,i,op):
 if op=='cancel':return dict(order_id=oid,reason=reasons[i%2])
 p=next((a for a,b in sorted(users[uid]['payment_methods'].items()) if b['source']!='gift_card'),None)
 old=orders[oid]['items']
 if p is not None:
    for row in old:
        for k,v in sorted(products[row['product_id']]['variants'].items()):
            if v['available'] and k not in {r['item_id'] for r in old}:
                return dict(order_id=oid,item_ids=[row['item_id']],new_item_ids=[k],payment_method_id=p)
def run(uid,fn,kwargs):
 oid=eligible[uid]
 data=dict(orders={oid:copy.deepcopy(orders[oid])},users={uid:copy.deepcopy(users[uid])},products=products)
 result=fn(data,**kwargs)
 if result.startswith('Error'):return None
 return data['orders'],data['users']
def adapt(a,op,r):
 strip,sem=r;d=dict(a)
 if strip:d['order_id']=d['order_id'].lstrip('#')
 if op=='cancel':d['reason']='Reason'+str(1+(reasons.index(d['reason'])^sem))
 elif sem:d['item_ids'],d['new_item_ids']=d['new_item_ids'],d['item_ids']
 return d
ops={};cal=set()
for op,stem,name in [('cancel','cancel_pending_order','CancelPendingOrder'),('modify','modify_pending_order_items','ModifyPendingOrderItems')]:
 tree=ast.parse(z.read('tools/'+stem+'.py'))
 ns=dict(vars(typing),Tool=object,json=json,Action=types.SimpleNamespace)
 for c in tree.body:
    if isinstance(c,ast.ClassDef) and c.name in (name,name+'BehaviorModification'):
        c.body=[f for f in c.body if isinstance(f,ast.FunctionDef) and f.name=='invoke']
        exec(compile(ast.Module(body=[c],type_ignores=[]),stem,'exec'),ns)
 v0,v1=[ns[name+s].invoke for s in ('','BehaviorModification')]
 cases=[];fail=0
 for i,(u,oid) in enumerate(sorted(eligible.items())):
    a=case(u,oid,i,op)
    if not a:continue
    ref=run(u,v0,a)
    if ref is None:fail+=1;continue
    cases.append((u,a,ref))
 cal.update(u for u,a,ref in cases[:2])
 ops[op]=(cases,fail,v0,v1)
report=dict(hashes=hashes,excluded=len(exclude),pending=len(eligible),calibration=len(cal))
for op,(cases,fail,v0,v1) in ops.items():
 rules=list(itertools.product((0,1),repeat=2))
 alive=[r for r in rules if all(run(u,v1,adapt(a,op,r))==ref for u,a,ref in cases[:2])]
 assert alive
 supplied=(1,int(op=='modify'))
 missing=[r for r in alive if r[1]!=supplied[1]]
 rows=collections.defaultdict(collections.Counter)
 for u,a,ref in cases:
    if u in cal:continue
    def score(arm,r):
        rows[arm]['defer' if r=='hold' else 'error' if r is None else 'exact' if r==ref else 'wrong']+=1
    score('replay',run(u,v1,a));score('supplied',run(u,v1,adapt(a,op,supplied)))
    args=[adapt(a,op,r) for r in alive]
    states=[run(u,v1,x) for x in args]
    score('first',states[0]);score('argument',states[0] if all(x==args[0] for x in args) else 'hold')
    score('effect',states[0] if states[0] is not None and all(x==states[0] for x in states) else 'hold')
    score('missing',run(u,v1,adapt(a,op,missing[0])) if missing else 'hold')
    for name,version in [('stale',1),('guard',2)]:
        score(name,run(u,v0,args[0]) if version==1 else 'hold')
    score('rollback_current',run(u,v0,a))
 report[op]=dict(screened=len(cases)+fail,failed_v0=fail,survivors=alive,results=rows)
assert code((ROOT/'retail.md').read_bytes())==sys.argv[3]
report['protocol']=sys.argv[3]
write(P(sys.argv[2]),report)
print({k:r for k,r in report.items() if k!='hashes'})

