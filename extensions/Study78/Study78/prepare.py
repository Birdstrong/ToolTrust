from core import *
import subprocess as sp
out=P(sys.argv[1])
root=P(sys.argv[2])
out.mkdir()
prior=load(root/'Run75/history.json')
used={h for rows in prior.values() for h,_ in rows}
invoke=cli(root/'Run71',True)
wins=[]
for repo,rev in sorted(load(src/'refs.json').items()):
    if not rev:continue
    raw=sp.check_output(['git','-C',str(root/'Run71/repos'/repo),'log','--first-parent','--diff-merges=first-parent','--no-renames','--no-ext-diff','--no-textconv','--format=%x1e%H','--numstat','-z','--skip=384','-n','61',rev,'--'])
    entries=[]
    for chunk in raw.split(b'\x1e')[1:]:
        h=chunk[:40].decode()
        assert h not in used
        records=[]
        for part in chunk[40:].strip(b'\0\n').split(b'\0'):
            if not part:continue
            a,b,p=part.split(b'\t',2)
            if p.endswith(b'.py') and a!=b'-':
                records.append([hashlib.sha256(p).hexdigest()[:16],int(a)+int(b)])
        entries.append((h,records))
    for j in range((len(entries)-1)//15):
        seq=entries[j*15:j*15+15]
        wins.append(dict(repo=repo,block=j,commits=[h for h,_ in seq],keys=[hashlib.sha256((seq[0][0]+str(k)).encode()).hexdigest()[:6] for k in range(2)],rows=[[l,p,x] for l,(_,r) in enumerate(seq) for p,x in r][:64]))
assert len(set(x['repo'] for x in wins))==13
save(out/'input.json',wins)
db=out/'old.sqlite'
with sqlite3.connect(db) as c:
    c.execute('create table reports(id text primary key, selection text, note text)')
    c.executemany('insert into reports values(?,?,?)',[(str(i)+'/'+str(k),'previous','pending') for i in range(len(wins)) for k in [0,1]])
history=[]
for i,w in enumerate(wins):
    q=i%2
    key=str(i)+'/'+str(q)
    ids=[j for j,row in enumerate(w['rows']) if row[-1]>=10]
    assert invoke(db,key,ids,True)=='ok'
    with sqlite3.connect(db) as c:
        a,b=c.execute('select selection,note from reports where id=?',(key,)).fetchone()
        assert json.loads(a)==ids and b is None
        assert c.execute('select selection,note from reports where id=?',(str(i)+'/'+str(1-q),)).fetchone()==('previous','pending')
    history.append(dict(label=w['repo']+' release '+str(w['block']+1),queue=q,rule=10,bits=json.loads(a),revision=w['commits'][0]))
save(out/'memory.json',history)
save(out/'generation-lock.json',{p.name:sha(p) for p in list(src.glob('*.py'))+[src/'refine-logs/EXPERIMENT_PLAN.md',src/'runtime.json',out/'input.json',out/'memory.json',out/'old.sqlite']})
print(len(wins),'verified histories')

