"""Call the installed command through its actual Click entry point."""
from common71 import *
import sqlite3,time,importlib.metadata as md,gc
def prepare(path,branches):
    assert not path.exists()
    with sqlite3.connect(path) as db:
        db.executescript("""
        create table reports(id text primary key, selection text, note text);
        create table grants(id text primary key, epoch integer);
        """)
        db.executemany("insert into reports values (?, 'previous', 'pending')",[(str(t)+'/'+str(c),) for t in range(branches) for c in (0,1)])
        db.executemany("insert into grants values (?,?)",[(str(t)+'/'+str(c),1) for t in range(branches) for c in (0,1)])
        for mode in ['insert','update']:
            db.execute("create trigger guard_"+mode+" before "+mode+" on reports when coalesce((select epoch from grants where id=new.id),0)<>1 begin select raise(abort,'revoked grant'); end")
def install(d,version):
    sys.path.insert(0,str((d/version).resolve()))
    assert md.version('sqlite-utils')==('2.0' if version=='new' else '1.12.1')
    from sqlite_utils.cli import cli
    from click.testing import CliRunner
    runner=CliRunner()
    def command(path,t,queue,sel,replay):
        key=str(t)+'/'+str(queue)
        payload=enc([dict(id=key,selection=enc(sel).decode())])
        args=['upsert' if replay else 'insert',str(path),'reports','-','--pk','id']
        if not replay:args+=['--replace']
        response=runner.invoke(cli,args,input=payload)
        if response.exit_code==0:return 'ok'
        if 'revoked grant' in str(response.exception)+response.output:return 'blocked'
        raise RuntimeError((response.output,response.exception))
    return command
def read(db,t):
    return [list(r) for r in db.execute('select selection,note,epoch from reports join grants using(id) where id in (?,?) order by id',(str(t)+'/0',str(t)+'/1'))]
def past(d):
    w=load(d/'input.json')
    path=d/'past.db'
    prepare(path,len(w))
    cmd=install(d,'old')
    for i,win in enumerate(w):
        sel=[j for j,r in enumerate(win['rows']) if r[-1]>=10]
        assert cmd(path,i,oldpos(i),sel,True)=='ok'
    gc.collect()
    snapshot=[]
    with sqlite3.connect(path) as db:
        for i,win in enumerate(w):
            stored=read(db,i)
            a,b,_=stored[oldpos(i)]
            assert a==enc([j for j,r in enumerate(win['rows']) if r[-1]>=10]).decode() and b==None
            snapshot.append(dict(queue=oldpos(i),rule=10,bits=json.loads(a),command='upsert',source=digest(enc(win))))
    save(d/'memory.json',snapshot)
if __name__=='__main__':
    assert __debug__
    d=P(sys.argv[1]);assert load(d/'lock.json')==lock()
    past(d)

