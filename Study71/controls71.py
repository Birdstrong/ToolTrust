"""Post hoc diagnostics, separate from the locked primary run."""
from cli71 import *
def swapped(i,s):
    text=prompt(i,s)
    a,b=names(i,s)[1]
    old=f'A. {a} B. {b}.'
    assert text.count(old)==1
    return text.replace(old,f'A. {b} B. {a}.')
def version(d,v):
    cmd=install(d,v);data=load(d/'input.json')
    path=d/('control_'+v+'.db')
    prepare(path,len(data))
    for i,x in enumerate(data):
        target=oldpos(i)
        changes=[k for k,row in enumerate(x['rows']) if row[-1]>=20]
        assert cmd(path,i,target,changes,True)=='ok'
    gc.collect()
    with sqlite3.connect(path) as db:
        save(d/('control_'+v+'.json'),[read(db,i) for i in range(len(data))])
if __name__=='__main__':
    assert __debug__
    version(P(sys.argv[1]),sys.argv[2])

