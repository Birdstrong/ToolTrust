import json
rows=json.load(open('cases.json'))
def cases(mode):
    return {tuple(x[k] for k in ['src','key','dst','a','b']):x for x in rows if x['mode']==mode}
flat=cases('flat')
other=cases('overlay')
assert len(flat)==6104 and len(other)==8602
gains=set()
for k,x in flat.items():
    u,v=map(set,(x['left'],x['right']))
    verdict=int(not u) if bool(u)==bool(v) else -1
    shared=1 if not (u or v) else 0 if u&v else -1
    assert x['C']==x['F']==verdict and x['B']==shared
    if verdict!=shared:gains.add(k)
print('flat',len(flat),'resolved',sum(x['C']>=0 for x in flat.values()),'versus',sum(x['B']>=0 for x in flat.values()),'gains',len(gains),'matched',len(gains&other.keys()),'retained',sum(other[k]['C']!=other[k]['B'] for k in gains&other.keys()))
assert len(gains)==53 and sum(other[k]['C']!=other[k]['B'] for k in gains&other.keys())==13
