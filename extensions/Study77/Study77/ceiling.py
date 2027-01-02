"""Post hoc necessary condition independent of the planner. No policy fitting."""
from pathlib import Path
import sys,csv,json,collections
r=Path(sys.argv[2])
data=json.loads(Path(sys.argv[1]).read_bytes())
arms=['wait','density','lifetime','pack','suffix']
d=collections.defaultdict(dict)
for a in csv.DictReader((r/'trials.csv').open()):
    d[a['repo'],int(a['episode']),int(a['step']),int(a['cap'])][a['arm']]=a
with (r/'ceiling.csv').open('w',newline='') as f,(r/'discordant.csv').open('w',newline='') as b:
    w=csv.writer(f)
    z=csv.writer(b)
    w.writerow(['cap','trials','provably_infeasible','ceiling','best_observed','headroom','headroom_pp'])
    z.writerow(['repo','ep','step','relative','arm','pending','minimum','spent','page_count','success'])
    for cap in [128,256,512,1024,2048]:
        losses=0
        done=collections.Counter()
        n=0
        for repo,revs in data.items():
            for ep in range(6):
                rev=revs[ep*64:ep*64+64]
                for t in range(49):
                    n+=1
                    # For live facts, the local position at any earlier read
                    # is >= its current index. A page has an extra byte.
                    required=collections.Counter()
                    i=0
                    for j in range(t,t+16):
                        for path,x in rev[j][1]:
                            if j>=16 or x>=10:
                                required[max(0,j-15)]+=14+len(str(i))
                            i+=1
                    total=0
                    possible=True
                    for s in range(t,-1,-1):
                        total+=required[s]
                        if total+1>cap*(t-s+1):
                            possible=False
                            break
                    losses+=not possible
                    vals=d[repo,ep,t,cap]
                    for arm,x in vals.items():
                        done[arm]+=int(x['eligible'])
                        assert possible or x['eligible']=='0'
                    if cap==512 and vals['suffix']['eligible']!=vals['pack']['eligible']:
                        for u in range(max(0,t-2),t+1):
                            for arm in ('pack','suffix'):
                                v=d[repo,ep,u,cap][arm]
                                z.writerow([repo,ep,t,u-t,arm,v['pending'],v['optimum'],v['spent'],len(json.loads(v['pages'])),v['eligible']])
        best=max(done.values())
        head=n-losses-best
        row=(cap,n,losses,n-losses,best,head,round(100*head/n,4))
        w.writerow(row)
        print(*row)

