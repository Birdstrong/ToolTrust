"""No year labels enter any selector. Masks describe two complete partitions."""
from pathlib import Path as P
import sys
base=P(__file__).resolve().parent
sys.path.insert(0,str(base.parent/'Study64'))
from common64 import *
def unit_cut(ms,left):
    # Sparse alternating paths. Keep selected left pages outside the reachable set
    # and selected right pages inside. Unit arcs carry a matching.
    n=len(ms)//2
    right={}
    for j in range(n,n+n):
        x=ms[j]&left
        while x:
            bit=x&-x;right[bit]=j-n;x^=bit
    adj=[[] for _ in range(n)]
    for i in range(n):
        x=ms[i]&left
        while x:
            bit=x&-x;adj[i].append(right[bit]);x^=bit
    match=[-1]*n
    def augment(i,seen):
        for j in adj[i]:
            if seen[j]:continue
            seen[j]=1
            if match[j]<0 or augment(match[j],seen):
                match[j]=i
                return True
        return False
    roots=[]
    for i in range(n):
        if not adj[i] or not augment(i,bytearray(n)):roots.append(i)
    reach=set(roots);rs=set()
    for i in roots:
        for j in adj[i]:
            if j in rs:continue
            rs.add(j)
            if match[j] not in reach:
                reach.add(match[j]);roots.append(match[j])
    return [i for i in range(n) if i not in reach]+[n+j for j in sorted(rs)]
def choose(arm,ms,w,left):
    if arm=='fast':
        if min(w)==max(w):return unit_cut(ms,left)
        return v.plan('cover',ms,w,left)
    if arm in ('multi_start','greedy','cover'):return v.plan(arm,ms,w,left)
    n=len(ms)//2
    if arm=='dualorder':
        a=v.plan('multi_start',ms,w,left)
        b=[(j+n)%(n+n) for j in v.plan('multi_start',ms[n:]+ms[:n],w[n:]+w[:n],left)]
        return min([a,b],key=lambda s:sum(w[j] for j in s))
    if arm!='leaf':raise KeyError(arm)
    chosen=[]
    while left:
        for i,m in enumerate(ms):
            edge=m&left
            if edge.bit_count()!=1:continue
            other=range(n,n+n) if i<n else range(n)
            j=next(k for k in other if ms[k]&edge)
            if w[j]<=w[i]:break
        else:break
        chosen.append(j);left&=~ms[j]
    return chosen+(v.plan('multi_start',ms,w,left) if left else [])
def scenarios(fresh):
    return [('known',a) for a in ('dualorder','leaf','fast')] + ([] if fresh else
        [(name+suffix,'fast') for name in ('first','uniform','llm') for suffix in ('_unchecked','_veto')])
def get_calls(work,event):
    if event=='known':return input_calls(work,'known')
    if event.startswith('llm'):return input_calls(work,'early')
    gen=random.Random(65019)
    return [dict(id=i,us=0,proposal=('1' if event.startswith('first') else str(1+gen.randrange(2)))+'A') for i in range(len(work))]

