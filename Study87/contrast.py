"""Post hoc matched catalogue contrasts. Repositories are resampling units."""
from collections import defaultdict,Counter
from pathlib import Path
import csv,random,statistics,json
from probe import jobs,root
from matched import matched
out=root/'out'
def load(path):
    with path.open(newline='',encoding='utf8') as f:return list(csv.DictReader(f))
def write(name,header,data):
    with (out/name).open('w',newline='',encoding='utf8') as f:
        w=csv.writer(f);w.writerow(header.split());w.writerows(data)
obs=load(out/'events.csv')
assert len(obs)==14976
menu={j['id']:j for j in jobs()}
for j in matched():
    stable=menu[j['id'].replace('renamed','stable')]
    assert j['order']==stable['order']
    for name in ('temperature','seed','max_tokens','grammar'):assert j['request'].get(name)==stable['request'].get(name)
    a,b=[q['request']['messages'][0]['content'].split('\n') for q in (stable,j)]
    assert [t for t,(x,y) in enumerate(zip(a,b)) if x!=y]==sorted(2+j['order'].index(t) for t in (0,1))
bykey=lambda r:(r['model'],int(r['k']),r['format'],int(r['window']))
st={bykey(r):r for r in obs if r['scenario']=='stable'}
mt={bykey(r):r for r in obs if r['paired']=='True'}
assert st.keys()==mt.keys()
outcomes=defaultdict(list)
for j in st:
    m,k,f,i=j
    x,y=st[j],mt[j]
    order=menu[f'{i}-{k}-stable-{f}']['order']
    for group in ['all']+(['neither_first'] if order[0] not in [0,1] else []):
        outcomes[m,k,f,group].append((x['repo'],int(x['exact']=='wrong'),int(y['exact']=='wrong'),int(y['exact']=='wrong' and y['selected']=='1'),int(x['position']=='0'),int(y['position']=='0'),int(x['exact']=='ok'),int(y['exact']=='ok')))
rng=random.Random(8722)
res=[]
for key,items in sorted(outcomes.items()):
    byrepo=Counter();n=Counter()
    for repo,w0,w1,*rest in items:
        n[repo]+=1;byrepo[repo]+=w1-w0
    assert len(n)==13
    reps=[(n[z],byrepo[z]) for z in sorted(n)]
    def delta(rr):
        length,value=map(sum,zip(*rr));return value*100/length
    boots=[delta(rng.choices(reps,k=13)) for _ in range(20000)]
    q=statistics.quantiles(boots,n=40,method='inclusive')
    res.append([*key,len(items),*map(sum,list(zip(*items))[1:]),round(delta(reps),3),round(q[0],3),round(q[-1],3)])
write('rename.csv','model k format subset n wrong_stable wrong_renamed sent_to_old_name first_stable first_renamed ok_stable ok_renamed delta_pp low high',res)
details=load(root.parent/'Study86'/'detail.csv')
pp=load(root/'plans.csv')
total=sum(int(x['manifest_bytes']) for x in pp)
assert total==91658
tt=[r for r in details if r['policy']=='tt' and r['revoked']=='0' and r['scenario']!='supplied']
assert len(tt)==624
for cond in ['all','safe','intent','budget']:
    sub=[r for r in tt if cond=='all' or r['outcome']==cond]
    print(cond,len(sub),statistics.median(int(r['total_ns']) for r in sub)/1e6)
print('manifest B per window',total/208,'percent of cap',100*total/208/512)
for row in res:
    if row[1]==8: print(row)


