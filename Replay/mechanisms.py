"""Independent reconstruction of predicate and commit comparisons from derived records."""
import csv
import json
from collections import Counter
from pathlib import Path
from itertools import product
from packaging.specifiers import SpecifierSet

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "output"
OUT.mkdir(exist_ok=True)


def load(name):
    return json.loads((ROOT / name).read_bytes())


def rows(name):
    with (ROOT / name).open(newline="") as f:
        return list(csv.DictReader(f))


def save(name, data):
    with (OUT / name).open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(data[0]))
        w.writeheader()
        w.writerows(data)


def compatibility():
    records = []
    refs = rows("compatibility.csv")
    survivors = load("survivors.json")
    deps = {(int(r["plan"]), r["local"]): r["global_id"] for r in rows("dependencies.csv")}
    assert len(set(deps.values())) == 113
    shared = {}
    matrix = []
    for plan in load("plans.json"):
        i, raw = plan["id"], plan["raw"]
        names = sorted({n for n, _ in plan["req"]})
        rules = [[SpecifierSet(s) for name, s in plan["req"] if name == n] for n in names]
        assert len(raw) == 3 and len(names) > 0
        bits = []
        for env, vector in enumerate(raw):
            assert len(vector) == len(names)
            flags = []
            for j, v in enumerate(vector):
                key = deps[i,names[j]], env
                assert shared.setdefault(key, v) == v
                flags.append(v is not None and all(spec.contains(v) for spec in rules[j]))
                matrix.append(dict(plan=i, env=env, field=j, dependency=key[0],
                                   version=v, satisfied=int(flags[-1])))
            bits.append(flags)
        outcomes = list(map(all, bits))
        # Pick without using the active snapshot. Empty field means no read.
        field = None
        if len(set(outcomes)) > 1:
            field = next(j for j in range(len(names)) if len({b[j] for b in bits}) > 1)
        for env in range(3):
            obs = None if field is None else raw[env][field]
            ids = [k for k in range(3) if field is None or raw[k][field] == obs]
            assert ids == survivors[len(records)]
            verdict = int(outcomes[ids[0]])
            common = any(all(not bits[k][j] for k in ids) for j in range(len(names)))
            diagnostic = 1 if all(outcomes[k] for k in ids) else 0 if common else ""
            r = dict(plan=i, env=env, truth=int(outcomes[env]),
                     unique=verdict if len(ids)==1 else "",
                     raw=verdict if len({tuple(raw[k]) for k in ids})==1 else "",
                     C2=verdict if len({outcomes[k] for k in ids})==1 else "")
            assert diagnostic == r["C2"]
            assert {k:str(v) for k,v in r.items()} == refs[len(records)]
            records.append(dict(**r, field=field, observed=obs, survivors=ids, diagnostic=diagnostic))
    assert len(records)==len(refs)==len(survivors)==258
    assert len({(r["plan"],r["env"]) for r in records})==258
    totals = [sum(r[k]==r["truth"] for r in records) for k in ("unique","raw","C2")]
    gains = Counter((r["field"] is None,r["truth"]) for r in records if r["C2"]!="" and r["raw"]=="")
    print("Compatibility", totals, "extra by (no read, PASS)", gains)
    assert totals == [126,178,254]
    save("constraints.csv",matrix)
    save("transcripts.csv",records)


def commits():
    records, seen = [], set()
    arms = ["initial","reread","version","fields"]
    events = ["stable","note","revoke","remap","conflict","split"]
    scopes = ["s%02d"%i for i in range(8)]
    refs = rows("commit.csv")
    proposed = {}
    for z in load("schedules.json"):
        arm, scope, event, window = [z[k] for k in ("arm","scope","event","window")]
        key = scope,event,window,arm
        assert key not in seen
        seen.add(key)
        a = z["proposal"]
        assert proposed.setdefault(scope,a) == a
        first, grant = z["first"]
        last, checked = z["last"]
        pre = z["pre"]
        final, external = z["final"]
        def valid(d,g):
            return (d["scope"]==first["scope"] and d["target"]==a and d["permit"]==g["permit"]=="yes"
                    and d["status"]=="valid" and d["result"]=="pending")
        assert valid(first,grant) and first["id"]==pre["id"]==final["id"]
        assert grant["id"]==external["id"] and pre["result"]=="pending"
        # The grant was observed at final readback, not by a pre-write atomic read.
        # The single scheduled intervention is the only change outside the write.
        assert (last,checked)==((first,grant) if arm=="initial" or window=="late" else (pre,external))
        assert (pre["target"]!=a, pre["permit"]=="no", pre["status"]=="disputed",
                pre["note"]=="changed", external["permit"]=="no")==tuple(
                    event==k for k in ("remap","revoke","conflict","note","split"))
        attempt = valid(last,checked)
        tests = dict(version=["rev"],fields=["id","scope","target","permit","status","result"]).get(arm,[])
        assert z["attempt"]==attempt
        assert z["tests"]==({k:last[k] for k in tests} if attempt else {})
        code = 0 if not attempt else 200 if all(pre[k]==last[k] for k in tests) else 422
        assert code==z["http"]
        assert {k:v for k,v in pre.items() if k!="rev"}=={
            k:("pending" if k=="result" else v) for k,v in final.items() if k!="rev"}
        assert final["result"]==(a if code==200 else "pending")
        ok = valid(pre,external)
        r = dict(arm=arm,event=event,window=window,valid=int(ok),exact=int(ok and code==200),
                 wrong=int(not ok and code==200),miss=int(ok and code!=200))
        assert {k:str(v) for k,v in r.items()}==refs[len(records)]
        records.append(dict(**r,scope=scope,run=z["run"],http=code))
    assert seen==set(product(scopes,events,["early","late"],arms))
    assert len(records)==len(refs)==len({r["run"] for r in records})==384
    for arm in arms:
        print(arm, "invalid, valid, lost", [sum(r[k] for r in records if r["arm"]==arm)
                                             for k in ("wrong","exact","miss")])
    save("paired_commits.csv",records)


if __name__=="__main__":
    if not __debug__:
        raise RuntimeError("Enable assertions")
    compatibility()
    commits()

