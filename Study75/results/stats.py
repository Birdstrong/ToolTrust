import csv,statistics as st,random
from collections import defaultdict
from make import load,sha
def save(name,rows):
    with open(name+'.csv','w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def read(p):
    with open(p+'.csv') as f:return list(csv.DictReader(f))
def gain(a,b):return 100*(1-a/b) if b else 0
def run():
    assert all(sha(k)==v for k,v in load('lock.json').items())
    summary=[];traces=[]
    for group in ['git','lit','stress']:
        d=defaultdict(lambda:defaultdict(list))
        for row in read(group):
            d[row['name']][int(row['mode'])].append(row)
        assert len(d)=={'git':13,'lit':176,'stress':35}[group]
        for name,arms in d.items():
            assert all(len(arms[j])==(3 if group=='stress' else 12) for j in range(4))
            res=dict(group=group,name=name,cluster=name.split('_')[0],updates=arms[3][0]['steps'])
            for field in ('identical','guard_skip','solves','augments','flips'):res[field]=int(arms[3][0][field])
            for phase in ['init','refresh','all']:
                x={j:st.median([(int(r['init_ns']) if phase!='refresh' else 0)+(int(r['refresh_ns']) if phase!='init' else 0) for r in a])/1000 for j,a in arms.items()}
                for j,col in enumerate(['cold','warm','guard','local']):res[phase+'_'+col+'_us']=x[j]
                res[phase+'_best_us']=min(x[1],x[2])
                res[phase+'_gain_pct']=gain(x[3],min(x[1],x[2]))
            traces.append(res)
        if group=='stress':continue
        g=[r for r in traces if r['group']==group]
        for phase in ['all','refresh','init']:
            for ref in ['best','cold','warm','guard']:
                u=phase+'_local_us';v=phase+'_'+ref+'_us'
                z=defaultdict(lambda:[0,0])
                for r in g:
                    c=z[r['cluster']];c[0]+=r[u];c[1]+=r[v]
                a,b=map(sum,zip(*z.values()))
                rng=random.Random(75019);x=list(z.values())
                draws=sorted(gain(*map(sum,zip(*rng.choices(x,k=len(x))))) for _ in range(20000))
                s=dict(group=group,phase=phase,ref=ref,local_us=a,ref_us=b,gain_pct=gain(a,b),lo=draws[499],hi=draws[19499],wins=sum(q<p for q,p in x),clusters=len(x))
                summary.append(s)
                if phase=='all':print(s)
    save('summary',summary);save('traces',traces)
    primary,vs_cold=summary[:2]
    print('Timing criterion (subject to independent answer validation):',primary['gain_pct']>=20 and primary['lo']>0 and vs_cold['gain_pct']>0 and summary[12]['gain_pct']>0)
if __name__=='__main__':run()
