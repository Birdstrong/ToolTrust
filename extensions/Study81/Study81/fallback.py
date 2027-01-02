"""Probe the declared trust interface with a known counterexample.
Tie metadata must be authenticated outside this controlled adapter.
"""
from core import *
sys.path.insert(1,str(src.parent/'Study79'))
from planner import policy,dispatch,limits
from controls import catalog,payload
import csv
out=P(sys.argv[1])
wins=load(out/'input.json')
mem=load(out/'memory.json')
with (out/'fallback.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['case','n','verified_content','hold','bytes'])
    for fault in ('ties_missing','snapshot_changed','sort_untrusted','approval_missing','cut_changed'):
        good=hold=paid=0
        for x,m in zip(wins,mem):
            record=dict(m)
            if fault=='ties_missing':record['sort']='churn_desc'
            if fault=='snapshot_changed':record['snapshot']=['different']
            if fault=='sort_untrusted':record['sort']=None
            if fault=='approval_missing':record=None
            if fault=='cut_changed':record['cut']=9
            action=dispatch(record,x['commits'])
            if action=='hold':
                assert fault!='ties_missing'
                hold+=1
                continue
            assert fault=='ties_missing' and action=='ordinary'
            pages=catalog(x)
            prices=[len(enc([[j,'00000000'] for j in pg])) for pg in pages]
            plans,read,*_=policy(record['order'],pages,prices,False)
            if plans['joint'][0]>512:hold+=1;continue
            selected,path=read('joint',lambda p:((j,int(y)) for j,y in json.loads(payload(x,pages[p]))))
            assert selected==[j for j,v in enumerate(x['rows']) if v[-1]>=20]
            paid+=sum(prices[p] for p in path)
            good+=1
        print(fault,good,hold,paid)
        w.writerow([fault,len(wins),good,hold,paid])
# If all eleven counts equal ten and tie order is arbitrary, an ID descent
# does not imply a drop. Trusting false metadata here would entail a false bound.
z=list(range(10,-1,-1))
assert limits(z,True)[1]==1 and limits(z,False)[1]==0
print('False tie declaration can invalidate the lower bound.')

