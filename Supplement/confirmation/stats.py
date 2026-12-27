import json,collections,statistics
a=json.load(open('cases.json'))
p=json.load(open('plans.json'))
def score(r):
 groups=collections.defaultdict(list)
 gains=[x for x in r if x['C']!=x['B']]
 for x in r:groups[x['src'],x['dst']].append(x['C']!=x['B'])
 return dict(n=len(r),**{k:sum(x[k]>=0 for x in r) for k in 'RBCF'},gain=len(gains),keys=len(set(x['key'] for x in gains)),src=sorted(set(x['src'] for x in gains)),dst=sorted(set(x['dst'] for x in gains)),macro=statistics.mean(map(statistics.mean,groups.values())) if groups else None)
out={}
for mode in ['flat','overlay']:
 r=[x for x in a if x['mode']==mode]
 owners=lambda x:x['src'].split('/')[0]!=x['dst'].split('/')[0]
 t=out[mode]=dict(plans=sum(x['mode']==mode for x in p),all=score(r),novel=score([x for x in r if not x['old']]),owners=score(list(filter(owners,r))),both=score([x for x in r if not x['old'] and owners(x)]))
 t['omit']={s:score([x for x in r if s not in [x['src'],x['dst']]]) for s in sorted(set(x['src'] for x in r))}
 t['pairs']={s+' -> '+d:score([x for x in r if x['src']==s and x['dst']==d]) for s,d in sorted(set((x['src'],x['dst']) for x in r))}
 print(mode,t['plans'],t['all'],t['both'])
 print('omit', [x['macro'] for x in t['omit'].values()])
json.dump(out,open('summary.json','w'),indent=2)
json.dump([x for x in a if x['C']!=x['B']],open('examples.json','w'),indent=2)
