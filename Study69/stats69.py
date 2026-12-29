"""Locked statistical rule. Work on topic totals of task medians."""
from math import comb
import random,statistics as st
def summarize(trials):
    groups = {}
    for t in trials:
        z = groups.setdefault(t['topic'],[0,0])
        for i,a in enumerate(('leaf','sparse')):
            z[i] += st.median(t['arms'][a]['total_ns'])
    pairs = list(groups.values())
    wins = sum(l>s for l,s in pairs)
    losses = sum(l<s for l,s in pairs)
    n = wins+losses
    p = min(1.,2*sum(comb(n,k) for k in range(min(wins,losses)+1))/2**n)
    def saving(sample):
        return 100*(1-sum(b for a,b in sample)/sum(a for a,b in sample))
    rng = random.Random(69020)
    boot = sorted(saving(rng.choices(pairs,k=len(pairs))) for _ in range(20000))
    pct = saving(pairs)
    return dict(topics=len(pairs),wins=wins,losses=losses,ties=len(pairs)-n,sign_p=p,
                saving_pct=pct,lower=boot[499],upper=boot[19499],meets_time_rule=p<0.05 and pct>=10),groups
