"""Post hoc diagnostic across all common per-screen budgets. No new primary endpoint."""
import csv,sys
from pathlib import Path
from collections import defaultdict
folder=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'results'
g=defaultdict(dict)
for r in csv.DictReader((folder/'pairs.csv').open()):
    g[r['source'],r['batch'],r['first'],r['next']][r['arm']]=max(int(r['k1']),int(r['k2']))
with (folder/'frontier.csv').open('w',newline='') as f:
    w=csv.writer(f)
    arms=['old_C2','Leaf','portfolio','swap','nested']
    w.writerow(['source','per_screen_cap']+arms)
    for s in ['64','69']:
        d=[x for k,x in g.items() if k[0]==s]
        for b in range(25):
            w.writerow([s,b]+[sum(x[a]<=b for x in d) for a in arms])
        for a in arms:
            assert all(x[a]>=x['nested'] for x in d)
            print(s,a,sum(x[a]>x['nested'] for x in d),'pairs with a strictly smaller required common cap')

