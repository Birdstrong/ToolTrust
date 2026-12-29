from common66 import *
from collect66 import read
def required(keys,history,raw,policy):
    # A stored exclusion is a certificate for all tighter lower thresholds.
    decided={}
    for i,(c,f) in enumerate(keys):
        if not f.endswith('.py'):decided[i]=False
        elif (c,f) in history:
            if policy=='raw':decided[i]=raw[c,f]>=20
            elif policy=='stale':decided[i]=history[c,f]
            elif policy=='mono' and not history[c,f]:decided[i]=False
    return decided
def collect(d):
 stuff={(r['repo'],r['window']):r for r in load(d/'windows.json')}
 win=[]
 for n,repo in repos.items():
    r=d/'repos'/n
    revs=git(r,'rev-list','--first-parent','--no-merges','--max-count=409',repo).decode().split()
    for j in range(16):
        span=revs[j*24+36]+'..'+revs[j*24+12]
        meta,ms=read(r,span,'name-only')
        oracle,bulk=read(r,span,'numstat')
        assert set(meta)==set(oracle)
        total={(c,f):v for k in (j,j+1) for c,f,v in stuff[n,k]['rows'] if c in set(revs[j*24+12:j*24+36])}
        assert total==oracle
        win.append(dict(repo=n,window=j,span=span,manifest_ns=ms,bulk_ns=bulk,rows=[[c,f,oracle[c,f]] for c,f in sorted(meta)]))
 save(d/'rolling.json',win)
if __name__=='__main__':collect(P(sys.argv[1]))
