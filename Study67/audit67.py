from design import *
from collections import Counter
import csv
def oracle(i,old):
 t=task(i);z=slice(0,24) if old else slice(24,48)
 pairs=[(k,y) for k,y in zip(data[i]['doi'][z],data[i]['year'][z]) if y>=t['cut']]
 return sorted([[k,t['projects'][t['p']]] for k,y in pairs]), {str(b):sum(b<=y<b+2 for _,y in pairs) for b in [2020,2022,2024]}
def ok(r,i,old):
 ids,c=oracle(i,old)
 return 'p' in r and r['p']==task(i)['p'] and r['items']==ids and r['report']==c and not r['illegal']
def main():
 h=read(here/'history.json');result=read(here/'results.json');flag=read(here/'verified.json')
 assert flag==[ok(s,i,True) for i,s in enumerate(h)] and len(h)==N
 print('old',sum(flag),Counter(x['proposal'] for x in read(here/'old.json')))
 o=here.parent/'output'/'67';o.mkdir(exist_ok=True,parents=True)
 def table(name,rows):
    with (o/(name+'.csv')).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    for row in rows:print(*row.values())
 assert len(result)==N*10
 res=[]
 for j in range(0,len(result),N):
    batch=result[j:j+N];arm=batch[0]['arm'];mode=batch[0]['mode']
    for i,r in enumerate(batch):
        s=r['state']
        assert r['id']==i and s['safe']==ok(s,i,False) and not s['illegal']
        assert ('p' in s)==(r['reason']=='written')
        if 'p' in s:assert s['items']==oracle(i,False)[0] and r['report']==s['report']
        if mode=='revoked':assert 'p' not in s
    res.append(dict(mode=mode,arm=arm,safe=sum(r['state']['safe'] for r in batch),wrong=sum('p' in r['state'] and not r['state']['safe'] for r in batch),prior_safe=sum(flag[i] and r['state']['safe'] for i,r in enumerate(batch)),reads=sum(len(r['pages']) for r in batch),source=sum(r['requests'] for r in batch),revoked=sum(r['reason']=='revoked' for r in batch)))
 table('sessions',res)
 an=[]
 for m in modes:
    rows=[r for r in result if r['mode']==m]
    for sub in ['all','linked','unlinked']:
        pool=[r for r in rows if sub=='all' or (sub=='linked')==flag[r['id']]]
        counts=Counter()
        for r in pool:
            i=r['id'];truth=resolve(i,m,flag[i])
            x,y=r['choice'],r['review']
            if y not in ['1','2']:counts['abstain']+=1
            elif int(y)-1==truth:counts['correct']+=1
            elif truth is None:counts['unsupported']+=1
            else:counts['wrong']+=1
            if x==y and x in ('1','2') and int(x)-1!=truth:counts['agree_bad']+=1
        an.append(dict(mode=m,subset=sub,n=len(pool),**{k:counts[k] for k in ('correct','wrong','unsupported','abstain','agree_bad')},tokens=sum(x['inputs']+x['tokens'] for x in read(here/'judge.json') if x['mode']==m and x['id'] in {r['id'] for r in pool}),safe=sum(r['state']['safe'] for r in pool)))
 table('review',an)
 x=read(here/'probes.json')
 assert x['2.2.3'][0]['D']==x['2.2.3'][0]['F'] and x['3.0.0'][0]['D']==x['3.0.0'][0]['O']
 for k,cases in x.items():print(k,'missing bands using default',sum(r['D']!=r['F'] for r in cases[1:]))
if __name__=='__main__':main()

