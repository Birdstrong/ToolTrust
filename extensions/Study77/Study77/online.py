"""C2 rolling refresh. Plan using just incidence, expiry positions and prices."""
from weighted import solve,check

ARMS=('wait','density','lifetime','pack','suffix')
def minimum(ms,w,need):
    pages,dual=solve(ms,w,need)
    check(ms,w,need,pages,dual)
    return pages,sum(w[j] for j in pages)

def suffix_plan(ms,w,need,cap):
    # With the SAME page prices and membership, dropping an older commit
    # can only shrink the constraint set. Search the oldest affordable start.
    n=len(ms)//2
    suffix=[0]*17
    for j in range(15,-1,-1):suffix[j]=suffix[j+1]|(ms[j]&need)
    low,high=0,16
    answer=[]
    while low<high:
        mid=(low+high)//2
        pages,cost=minimum(ms,w,suffix[mid])
        if cost>cap:low=mid+1
        else:high,answer=mid,pages
    return answer,high

def choose(ms,w,need,cap,arm):
    pages,opt=minimum(ms,w,need)
    if opt<=cap:return pages,opt,0
    if arm=='wait':return [],opt,16
    selected=[]
    suffix=16
    if arm=='suffix':
        selected,suffix=suffix_plan(ms,w,need,cap)
        for j in selected:
            need &= ~ms[j]
            cap -= w[j]
    def value(bits):
        if arm=='density':return bits.bit_count()
        return sum((i+1)*(bits&ms[i]).bit_count() for i in range(16))
    # Candidate scores depend only on currently uncovered facts.
    pools=([pages] if arm=='pack' else [])+[range(len(ms))]
    for pool in pools:
        while need:
            candidate=[j for j in pool if w[j]<=cap and need&ms[j]]
            if not candidate:break
            j=max(candidate,key=lambda j:(value(need&ms[j])/w[j],-w[j],-j))
            selected.append(j)
            cap-=w[j]
            need&=~ms[j]
    return selected,opt,suffix

def test():
    import random
    rng=random.Random(77017)
    for rep in range(200):
        ms=[0]*32
        w=[rng.randint(1,8) for _ in ms]
        for i in range(8):
            ms[rng.randrange(16)]|=1<<i
            ms[16+rng.randrange(4)]|=1<<i
        need=rng.randrange(256)
        cap=rng.randrange(1,24)
        p,k=suffix_plan(ms,w,need,cap)
        z=need
        for u in range(17):
            if minimum(ms,w,z)[1]<=cap:break
            z&=~ms[u]
        assert u==k and sum(w[j] for j in p)<=cap
        for j in p:z&=~ms[j]
        assert not z
    print('200 suffix checks passed')
if __name__=='__main__':test()

