"""Weighted C2. Inputs are two page partitions, public prices and unresolved bits."""
def solve(masks, prices, pending):
    n = len(masks)//2
    right = {}
    for j in range(n,2*n):
        bits = masks[j] & pending
        while bits:
            bit = bits & -bits
            right[bit] = j
            bits ^= bit
    free = list(prices)
    adj = {}
    flow = {}
    # Seed both the lower bound and the residual graph in one pass.
    for i in range(n):
        bits = masks[i] & pending
        if not bits:
            continue
        targets = adj[i] = []
        while bits:
            bit = bits & -bits
            j = right[bit]
            bits ^= bit
            if j in targets:
                continue
            targets.append(j)
            x = min(free[i],free[j])
            flow.setdefault(j,{})[i] = x
            free[i] -= x
            free[j] -= x
    # A forward edge has no effective upper limit. A reverse edge can
    # release only the weight already assigned to that edge.
    while True:
        queue = [i for i in adj if free[i]]
        parent = {i:None for i in queue}
        goal = None
        for i in queue:
            for j in adj[i]:
                if j in parent:
                    continue
                parent[j] = i
                if free[j]:
                    goal = j
                    break
                for k,x in flow[j].items():
                    if x and k not in parent:
                        parent[k] = j
                        queue.append(k)
            if goal is not None:
                break
        if goal is None:
            cover = [i for i in adj if i not in parent] + [j for j in flow if j in parent]
            witness = [(i,j,x) for j,row in flow.items() for i,x in row.items() if x]
            return cover,witness
        j = goal
        delta = free[j]
        while True:
            i = parent[j]
            j = parent[i]
            if j is None:
                break
            delta = min(delta,flow[j][i])
        delta = min(delta,free[i])
        free[i] -= delta
        free[goal] -= delta
        j = goal
        while True:
            i = parent[j]
            flow[j][i] += delta
            j = parent[i]
            if j is None:
                break
            flow[j][i] -= delta

def check(masks,prices,pending,selected,witness):
    n = len(masks)//2
    left = pending
    assert len(selected)==len(set(selected))
    for j in selected:
        assert 0<=j<2*n
        left &= ~masks[j]
    assert not left
    loads = [0]*(2*n)
    for i,j,x in witness:
        assert 0<=i<n<=j<2*n and x>0 and masks[i]&masks[j]&pending
        loads[i]+=x
        loads[j]+=x
    assert all(load<=bound for load,bound in zip(loads,prices))
    assert sum(loads[:n])==sum(prices[i] for i in selected)

if __name__=='__main__':
    import sys,random
    from pathlib import Path
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Study61'))
    import variable as v
    rng = random.Random(6901)
    for k in range(2000):
        n = rng.randrange(1,7)
        m = [0]*(2*n)
        pending = rng.getrandbits(16)
        for b in range(16):
            m[rng.randrange(n)] |= 1<<b
            m[n+rng.randrange(n)] |= 1<<b
        w = [rng.randrange(1,30) for _ in m]
        plan,cert = solve(m,w,pending)
        check(m,w,pending,plan,cert)
        assert v.cost(plan,w)==v.cost(v.plan('exact',m,w,pending),w)
    print('2000 synthetic exhaustive checks passed')
