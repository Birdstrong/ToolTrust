"""Separate Git process reads all completed receipts and scores each against whole-range numstat."""
from common66 import *
def inspect(d):
 r=d/'vault.git'
 refs={k:v for k,v in [x.split() for x in git(r,'for-each-ref','--format=%(refname) %(objectname)').decode().splitlines()]}
 assert not any(k.startswith('refs/stale/') for k in refs)
 assert len([x for x in refs if x.startswith('refs/grant/')])==96
 keys=[x for x in refs if x.startswith('refs/results/')]
 raw=git(r,'cat-file','--batch',raw=('\n'.join(keys)+'\n').encode()).splitlines()
 assert len(raw)==2*len(keys)
 data={}
 for i,key in enumerate(keys):
    head,kind,size=raw[2*i].split();body=raw[2*i+1]
    assert kind==b'blob' and head.decode()==refs[key] and len(body)==int(size)
    data[key]=json.loads(body)
 win={(md,r['repo'],r['window']):r for md,file in [('new','windows'),('rolling','rolling')] for r in load(d/(file+'.json'))}
 ledger=load(d/'ledger.json')
 for row in ledger:
    t=tasks()[row['id']];m,a,s=row['mode'],row['arm'],row['src']
    key=f"refs/results/{m}/{a}/{s}/t{t['id']}"
    x=win[m,t['repo'],t['window']]
    good=[[c,f] for c,f,y in x['rows'] if f.endswith('.py') and y>=(20 if m=='rolling' else 10)]
    obs=data.pop(key,None)
    row['status']='held'
    if obs is not None:
        assert obs['origin']==t['repo'] and obs['range']==x['span'] and obs['queue']==t['cards'][row['p']]
        assert obs['changes']==[x['rows'][i][:2] for i in row['selection']]
        row['status']='wrong_target' if obs['queue']!=t['repo'] else ('exact' if obs['changes']==good else 'wrong_set')
    else:assert row['p'] is None
    row['digest']=h(json.dumps(obs,sort_keys=True).encode())
 assert not data
 print(len(keys),len(ledger))
 save(d/'events.json',ledger)
if __name__=='__main__':inspect(P(sys.argv[1]))
