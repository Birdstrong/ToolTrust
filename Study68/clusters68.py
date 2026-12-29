"""Topic-block sensitivity for the exploratory follow-up. Include zero-change topics."""
from audit68 import *
import random
rows=read(root/'trials.json')
def series(event,arm,gate,mode,metric):
 batch=[r for r in rows if (r['event'],r['arm'],r['gate'],r['mode'])==(event,arm,gate,mode)]
 assert [r['id'] for r in batch]==list(range(N))
 def get(i,r):
    if metric=='saved':return -r['lookups']
    if r['reason']!='written':return 0
    if metric=='withheld':return -1
    return int(r['state']['p']==task(i)['p'])
 return [get(i,r) for i,r in enumerate(batch)]
def trial(arm):return ('online',arm,'evidence','explicit')
def dest(gate,mode):return ('targets','memory',gate,mode)
def stats(tag,a,b,metric):
 x=series(*a,metric);y=series(*b,metric)
 groups=sorted(set(t['topic'] for t in data))
 deltas=[sum(x[i]-y[i] for i,r in enumerate(data) if r['topic']==g) for g in groups]
 assert len(groups)==15 and all(sum(t['topic']==g for t in data)==4 for g in groups)
 win=sum(d>0 for d in deltas);loss=sum(d<0 for d in deltas);n=win+loss
 rng=random.Random(68025)
 values=sorted(sum(rng.choices(deltas,k=15)) for _ in range(20000))
 p=min(1,2*sum(math.comb(n,j) for j in range(min(win,loss)+1))/2**n)
 return dict(contrast=tag,difference=sum(deltas),low=values[499],high=values[19499],win_topics=win,loss_topics=loss,sign_p=p)
out=[stats('hybrid_vs_'+k,trial('fast'),trial(k),'saved' if k=='direct' else 'safe') for k in ['direct','memory','field','leaf']]
for mode in ['explicit','history','unclear']:
 out.append(stats('evidence_vs_'+('agreement' if mode=='unclear' else 'both')+'_'+mode,dest('evidence',mode),dest('agreement' if mode=='unclear' else 'both',mode),'withheld' if mode=='unclear' else 'safe'))
table('topics',out)
