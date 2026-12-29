"""Re-analyze paired proposals. Run Study60/audit60.py first."""
from pathlib import Path
import csv,collections,random
from itertools import groupby
root=Path(__file__).resolve().parents[1]
src=root/'output'/'60'
out=root/'output'/'69B'
out.mkdir(exist_ok=True,parents=True)
def rows(f):
    with (src/f).open(encoding='utf8') as stream:return list(csv.DictReader(stream))
def emit(name,records):
    with (out/(name+'.csv')).open('w',newline='') as stream:
        w=csv.DictWriter(stream,fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)
def counts(g):
    c=collections.Counter()
    for r in g:
        if r['before']!='budget':
            assert r['before']==r['after'] and r['base_receipt']==r['new_receipt']
        for k in ('before','after'):
            c[k+'wrong']+=r[k].startswith('wrong_project')
            c[k+'issued']+=r[k]!='budget'
        c['n']+=1
        c['added']+=r['before']=='budget' and r['after']=='wrong_project_added'
    return tuple(c[k] for k in ['n','beforeissued','beforewrong','afterissued','afterwrong','added'])
def measures(t):
    n,a,b,c,d,added=t
    return ((d-b)/(c-a), (d-b)/n, d/c-b/a)
if __name__=='__main__':
    data=[r for r in rows('transitions.csv') if r['event']=='stable']
    assert len(data)==len(set((r['model'],r['i']) for r in data))==288
    matrix=collections.Counter((r['before'],r['after']) for r in data)
    emit('transitions',[dict(before=k[0],after=k[1],count=v) for k,v in sorted(matrix.items())])
    names=sorted({r['model'] for r in data})
    summary=[]
    for label,models in [('all',names)]+[(n,[n]) for n in names]+[('omit_'+n,[m for m in names if m!=n]) for n in names]:
        sub=[r for r in data if r['model'] in models]
        units=[counts([r for r in sub if int(r['i'])==i]) for i in range(96)]
        assert all(z[0]==len(models) for z in units)
        n,a,b,c,d,added=counts(sub)
        rng=random.Random(69181)
        samples=[]
        for _ in range(20000):
            sums=tuple(map(sum,zip(*rng.choices(units,k=96))))
            if sums[3]>sums[1] and sums[1]:samples.append(measures(sums))
        row=dict(group=label,n=n,new_correct=c-a-d+b,new_wrong=d-b,wrong_added=added,wrong_empty=d-b-added,lost=0,valid_draws=len(samples))
        for name,point,sim in zip(('new_error_pct','all_delta_pp','issued_delta_pp'),measures(counts(sub)),zip(*samples)):
            sim=sorted(sim)
            for k,x in [('',point),('_lo',sim[(len(sim)-1)//40]),('_hi',sim[(39*len(sim)-1)//40])]:row[name+k]=round(100*x,3)
        summary.append(row)
    emit('risk',summary)
    table=[]
    for r in rows('nine.csv')+rows('confirmations.csv'):
        if ('feedback' not in r and r['arm']!='tooltrust') or ('feedback' in r and r['feedback']!='perfect'):continue
        row=dict(arm=r['arm'],**{k:int(r[k]) for k in ('exact','wrong','deferred','ask','requests','gate','prestop')})
        assert row['exact']+row['wrong']+row['deferred']==2016
        assert row['gate']+row['prestop']==576
        table.append(row)
    emit('outcomes',table)
    print('Paired risk audit PASS')
