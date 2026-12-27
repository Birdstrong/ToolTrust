import collections, csv, math, random, time, json
from pathlib import Path
from functools import lru_cache
from statistics import median

ROOT = Path(__file__).resolve().parent


def bit(j, x, y):
    return (
        x >= y
        if j == 0
        else x in ("journal-article", "proceedings-article") if j == 1 else bool(x)
    )


def evaluate(rows, truth, y, method, B):
    if not rows:
        return None, []
    remain = list(range(len(truth)))
    reads = []

    def goal(r):
        return all(bit(j, x, y) for j, x in enumerate(r))

    while True:
        g = list(map(goal, rows))
        if method == "full":
            return goal(truth), list(range(len(truth)))
        if method == "threshold":
            if any(all(not bit(j, r[j], y) for r in rows) for j in range(len(truth))):
                return False, reads
            if all(g):
                return True, reads
        elif len(set(g)) == 1:
            return g[0], reads
        if len(reads) >= B or not remain:
            return None, reads

        def score(j):
            groups = {}
            for r, a in zip(rows, g):
                groups.setdefault(r[j], [0, 0])[int(a)] += 1
            return -sum((p + q) * p * q for p, q in groups.values())

        if method == "edge":
            j = max(remain, key=score)
        elif method in ("target", "threshold"):
            q = [j for j in remain if len({bit(j, r[j], y) for r in rows}) > 1]
            if not q:
                return None, reads
            j = q[0]
        elif method == "balanced":
            j = min(
                remain,
                key=lambda j: sum(
                    v * v for v in collections.Counter(r[j] for r in rows).values()
                ),
            )
        else:
            j = remain[0]
        reads.append(j)
        remain.remove(j)
        rows = [r for r in rows if r[j] == truth[j]]
        assert rows


def shared(h, t, goal, method, cap=2):
    cols = tuple(range(len(t)))

    @lru_cache(None)
    def score(rows, left, b):
        if len(set(map(goal, rows))) == 1:
            return len(rows), 0, -1
        if not b or not left:
            return 0, 0, -1
        best = (-1, -100000, 0)
        for j in left:
            parts = [tuple(r for r in rows if r[j] == v) for v in {r[j] for r in rows}]
            sub = [score(g, tuple(k for k in left if k != j), b - 1) for g in parts]
            best = max(
                best, (sum(x[0] for x in sub), sum(x[1] for x in sub) - len(rows), -j)
            )
        return best[0], best[1], -best[2]

    n = 0
    while h:
        if len(set(map(goal, h))) == 1:
            return goal(h[0]), n
        if n == cap:
            break
        if method == "look":
            j = score(tuple(h), cols, min(2, cap - n))[2]
        else:
            j = cols[0]
        h = [r for r in h if r[j] == t[j]]
        cols = tuple(k for k in cols if k != j)
        n += 1
    return None, n


def hand(r, y):
    return (
        r[0] >= y
        and r[1] in ("journal-article", "proceedings-article")
        and bool(r[2] and r[3] and r[4] and r[5])
    )


def run(h, t, y, m):
    goal = lambda r: hand(r, y)
    if m == "look":
        return shared(h, t, goal, "look")
    if m in ("target", "threshold", "fixed", "edge", "full"):
        z, q = evaluate(h, t, y, m, 2)
        return z, len(q)
    cols = list(range(6))
    n = 0
    while h:
        if len(set(map(goal, h))) == 1:
            return goal(h[0]), n
        if n == 2:
            break

        def cost(j):
            groups = [[r for r in h if r[j] == v] for v in sorted(set(r[j] for r in h))]
            if m == "ec":
                return sum(
                    len(g) * sum(1 for a in g for b in g if goal(a) and not goal(b))
                    for g in groups
                )
            if m == "balance":
                return sum(len(g) ** 2 for g in groups)

            def ent(g):
                a = sum(map(goal, g))
                b = len(g) - a
                return sum(k * math.log2(len(g) / k) for k in [a, b] if k)

            return round(sum(map(ent, groups)), 10)

        j = min(cols, key=cost)
        cols.remove(j)
        n += 1
        h = [r for r in h if r[j] == t[j]]
    return None, n


def main():
    tasks = json.loads((ROOT / "tasks.json").read_text())
    out = ROOT / "output"
    out.mkdir(exist_ok=True)
    results = {}
    with (out / "metrics.csv").open("w", newline="") as fp:
        writer = csv.writer(fp)
        writer.writerow(
            ["policy", "include", "exclude", "defer", "wrong", "reads", "inactive"]
        )
        for m in "fixed threshold target balance ig edge ec look full".split():
            a = []
            for h, t, y, truth in tasks:
                z, n = run(list(map(tuple, h)), t, y, m)
                if truth is None:
                    assert z is None and n == 0
                a.append(
                    (
                        int(z is True and truth == True),
                        int(z is False and truth == False),
                        int(z is None and truth != None),
                        int(z != None and z != truth),
                        n,
                        int(truth is None),
                    )
                )
            results[m] = a
            row = [m, *map(sum, zip(*a))]
            writer.writerow(row)
            print(*row)
    assert results["ec"] == results["edge"]
    return results


if __name__ == "__main__":
    main()

