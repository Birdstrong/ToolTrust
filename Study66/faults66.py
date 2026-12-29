"""Offline fault injections at the Git adapter boundary. No application writes."""
from common66 import *
def run(d):
 windows=load(d/'windows.json')
 cases=[]
 for r in windows:
    if r['window']==16:continue
    truth={(c,f):x for c,f,x in r['rows'] if f.endswith('.py')}
    gold={a for a,x in truth.items() if x>=10}
    if not truth:continue
    first=min(truth)
    for fault in ['clean','missing','flipped']:
        perceived=truth.copy()
        if fault=='missing':del perceived[first]
        elif fault=='flipped':perceived[first]=0 if first in gold else 10
        current={a for a,x in perceived.items() if x>=10}
        for guard in ('none','keys','values'):
            hold=(guard=='keys' and set(perceived)!=set(truth)) or (guard=='values' and perceived!=truth)
            cases.append(dict(repo=r['repo'],window=r['window'],fault=fault,guard=guard,status='held' if hold else 'wrong' if current!=gold else 'exact'))
 return cases
if __name__=='__main__':save(P(sys.argv[1])/'faults.json',run(P(sys.argv[1])))
