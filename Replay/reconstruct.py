"""Regenerate six-field inputs and replay placement and paired HTTP checks offline."""
import json
from pathlib import Path
from collections import Counter
from itertools import product
from random import Random
from papermind import decide

ROOT = Path(__file__).resolve().parent


def load(name):
    return json.loads((ROOT/name).read_bytes())


def generate(i, features):
    year, kind, topic, original = features
    cutoff = 2021+i%4+int(i%8 in (1,6))
    flags = Random(881+i)
    truth = [year,kind,topic,original,int(flags.random()>.2),int(flags.random()>.2)]
    # The conflict/withdrawal schedule is provided by the harness.
    if i%8 in (2,3):
        return [[],truth,cutoff,None]
    alt_year = (2020,2025) if year in (2020,2025) else (year,year+(-2 if year>=2023 else 2))
    alt_type = (("journal-article","book") if kind in ("book","journal-article")
                else (kind,"book" if kind=="proceedings-article" else "journal-article"))
    alts = [alt_year,alt_type]+[(0,1)]*4
    rng = Random(2917+i)
    rows = {tuple(truth)}
    for _ in range(7):
        group = rng.randrange(2)
        rows.add(tuple(1-x if j in (2,3) and group else
                       rng.choice(alts[j]) if rng.random()<.48 else x for j,x in enumerate(truth)))
    reference = year>=cutoff and kind in ("journal-article","proceedings-article") and all(truth[2:])
    return [list(map(list,sorted(rows))),truth,cutoff,reference]


def placement():
    data = load("placement.json")
    assert len(set((x["tool"],x["id"]) for x in data))==180
    for arm in ["first","fixed","raw","target","bounds","full"]:
        stats = Counter()
        for x in data:
            limits = [n//3 for n in x["sizes"]]
            def effect(row):
                return tuple(v<=cap for v,cap in zip(row,limits))
            truth = tuple(x["obs"])
            gold = tuple(3*v<=s for v,s in zip(truth,x["sizes"]))
            pool = list(product(*x["mat"]))
            assert truth in pool
            reads = 0
            while len(set(map(effect,pool)))>1 and reads<(2 if arm=="full" else 1):
                j = reads if arm in ("first","fixed") else next(
                    k for k,col in enumerate(zip(*pool)) if min(col)<=limits[k]<max(col))
                pool = [r for r in pool if r[j]==truth[j]]
                reads += 1
            ok = len(set(map(effect,pool)))==1
            if arm=="first":
                ok = True
            elif arm=="raw":
                ok = len(set(pool))==1
            elif arm=="bounds":
                ok = all(not min(col)<=lim<max(col) for col,lim in zip(zip(*pool),limits))
            stats["held" if not ok else "exact" if effect(pool[0])==gold else "wrong"]+=1
            stats["reads"]+=reads
        actual = tuple(stats[k] for k in ("exact","wrong","held","reads"))
        expected = dict(first=(145,35,0,98),fixed=(128,0,52,98),raw=(0,0,180,98),
                        target=(168,0,12,98),bounds=(168,0,12,98),full=(180,0,0,110))
        assert actual==expected[arm],actual
        print(arm,actual)


def paired():
    records=load("paired.json")
    diff=[]
    outcomes=Counter()
    for y,codes,opts,r,years in records:
        a,b=[decide(m,y,codes,opts,r,years.__getitem__) for m in ("fixed","repair")]
        target="".join(codes[int(t<y)] for t in years)
        diff.append(int(b==target)-int(a==target))
        if diff[-1]==1:
            outcomes[any(t>=y for t in years)]+=1
    assert all(x[:3]==z[:3] and x[-1]==z[-1] for x,z in zip(records,records[24:]))
    changes=[a+b for a,b in zip(diff,diff[24:]) if a+b]
    p=sum(abs(sum(x*s for x,s in zip(changes,sign)))>=abs(sum(changes))
          for sign in product([-1,1],repeat=len(changes)))/2**len(changes)
    print("Paired gains (nonempty, empty)",outcomes[True],outcomes[False],changes,p)
    assert outcomes=={True:6,False:3} and p==.0625


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    records=[generate(i,x) for i,x in enumerate(load("features.json"),10000)]
    assert len(records)==1200 and records==load("tasks.json")
    print("Rebuilt all 1200 screening inputs")
    placement()
    paired()

