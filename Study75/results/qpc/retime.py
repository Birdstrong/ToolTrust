from make import *
if __name__=='__main__':
    prev=load('../lock.json')
    assert all(sha(p)==h for p,h in prev.items() if p not in ['repair.cpp','repair.exe'])
    files=list(prev)+['clock.md','retime.py','git.in','lit.in','stress.in']
    with open('lock.json','x') as f:json.dump({p:sha(p) for p in files},f,indent=2)
    for tag in ['git','lit','stress']:
        assert sha(tag+'.in')==sha('../'+tag+'.in')
        sp.run([str(P('repair.exe').resolve()),tag+'.in',tag],check=True)
        assert sha(tag+'_cost.csv')==sha('../'+tag+'_cost.csv')
    sp.run([sys.executable,'-B','stats.py'],check=True)
