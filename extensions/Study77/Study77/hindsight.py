"""After-the-fact scheduling upper bound. NOT an online policy or published endpoint."""
from pathlib import Path
from ortools.sat.python import cp_model
import csv,json,sys
from collections import defaultdict
src,root=map(Path,sys.argv[1:3])
data=json.loads(src.read_bytes())
cases=defaultdict(list)
for row in csv.DictReader((root/'page_bound.csv').open()):
    cases[row['repo'],int(row['episode'])].append(row)
def screens(rev):
    for t in range(49):
        req=set()
        pages=defaultdict(list)
        m=0
        for j in range(t,t+16):
            for p,x in rev[j][1]:
                if j>=16 or x>=10:req.add((j,p))
                for pg in (str(j),p):
                    pages[pg].append((m,(j,p)))
                m+=1
        yield req,{k:(1+sum(14+len(str(i)) for i,_ in vals),[pair for _,pair in vals]) for k,vals in pages.items()}
record=[]
with (root/'hindsight.csv').open('w',newline='') as f:
    w=csv.writer(f)
    w.writerow(['repo','episode','upper_from_pages','pack','witnessed_offline','offline_bound','impossible_even_offline'])
    for (repo,ep),rows in cases.items():
        possible=[int(r['step']) for r in rows if r['status'] in ('witnessed','open')]
        baseline=sum('pack' in r['witnesses'].split() for r in rows)
        upper=len(possible)
        achieved=baseline
        if baseline<upper:
            states=list(screens(data[repo][ep*64:ep*64+64]))
            opt=cp_model.CpModel()
            solver=cp_model.CpSolver()
            solver.parameters.num_search_workers=4
            solver.parameters.max_time_in_seconds=40
            targets=[]
            choices={}
            active=defaultdict(list)
            for t,(req,pages) in enumerate(states):
                cost=[]
                for key,(price,items) in pages.items():
                    if price>512 or req.isdisjoint(items):continue
                    var=choices[t,key]=opt.new_bool_var('')
                    cost.append(price*var)
                    for edge in items:active[edge].append(var)
                if cost:opt.add(sum(cost)<=512)
                if t in possible:
                    y=opt.new_bool_var('')
                    targets.append(y)
                    for edge in sorted(req):
                        opt.add_bool_or(active[edge]+[y.Not()])
            opt.add(sum(targets)>=baseline)
            opt.maximize(sum(targets))
            status=solver.solve(opt)
            print(repo,solver.status_name(status),solver.objective_value, solver.best_objective_bound, flush=True)
            plan=[[] for _ in states]
            if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
                for (t,key),v in choices.items():
                    if solver.value(v):plan[t].append(key)
            if solver.objective_value<baseline or status not in (cp_model.OPTIMAL,cp_model.FEASIBLE):
                w.writerow([repo,ep,upper,baseline,baseline,upper,49-upper])
                continue
            memo=set()
            good=[]
            for t,(req,pages) in enumerate(states):
                assert sum(pages[k][0] for k in plan[t])<=512
                for k in plan[t]:memo.update(pages[k][1])
                if req<=memo:good.append(t)
            achieved=len(good)
            assert baseline<=achieved<=upper and achieved>=solver.objective_value
            record.append(dict(repo=repo,episode=ep,plan=plan,good=good,bound=solver.best_objective_bound))
            print(repo,ep,baseline,achieved,upper,flush=True)
        limit=min(upper,round(solver.best_objective_bound)) if baseline<upper else upper
        w.writerow([repo,ep,upper,baseline,achieved,limit,49-limit])
(root/'offline.json').write_text(json.dumps(record,separators=(',',':')))
print('Upper limit with foresight',sum(int(r['offline_bound']) for r in csv.DictReader((root/'hindsight.csv').open())))



