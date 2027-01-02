from core import *
import subprocess as sp
out,root=map(P,sys.argv[1:3])
out.mkdir()
save(out/'design.json',{p.name:sha(p) for p in [*src.glob('*.py'),src/'protocol.md',src/'refs.json']})
seen={h for s in (71,74,78,80) for v in load(root/'Run79'/('robust' if s==80 else 'input')/f'{s}.json') for h in v['commits']}
seen.update(h for x in load(root/'Run79/trial81/input.json') for h in x['commits'])
seen.update(h for x in load(root/'Run79/trial82/input.json') for h in x['commits'])
wins=[]
for name,h in sorted(load(src/'refs.json').items()):
    if not h:continue
    raw=sp.check_output(['git','-C',str(root/'Run71/repos'/name),'log','--first-parent','--diff-merges=first-parent','--no-renames','--no-ext-diff','--no-textconv','--format=%x1e%H','--numstat','-z','--skip=984','-n','181',h,'--'])
    parts=raw.split(b'\x1e')[1:]
    for t in range((len(parts)-1)//15):
        rows=[];commits=[]
        for j,b in enumerate(parts[t*15:t*15+15]):
            rev=b[:40].decode()
            assert rev not in seen
            seen.add(rev)
            commits.append(rev)
            for a in b[40:].strip(b'\n\0').split(b'\0'):
                if not a:continue
                x,y,p=a.split(b'\t',2)
                if p.endswith(b'.py') and x!=b'-':rows.append([j,hashlib.sha256(p).hexdigest()[:16],int(x)+int(y)])
        wins.append(dict(repo=name,block=t,commits=commits,keys=[hashlib.sha256((commits[0]+str(k)).encode()).hexdigest()[:6] for k in range(2)],rows=rows[:64]))
save(out/'input.json',wins)
old=cli(root/'Run71',True)
db=out/'old.sqlite'
with sqlite3.connect(db) as c:
    c.execute('create table reports(id text primary key,selection text,note text)')
    c.executemany("insert into reports values(?,'old','pending')",[(f'{i}/{i%2}',) for i in range(len(wins))])
mem=[]
for i,x in enumerate(wins):
    z=sorted((j for j,row in enumerate(x['rows']) if row[-1]>=10),key=lambda j:(-x['rows'][j][-1],j))
    key=f'{i}/{i%2}'
    assert old(db,key,z,True)=='ok'
    with sqlite3.connect(db) as c:
        a,b=c.execute('select selection,note from reports where id=?',(key,)).fetchone()
    assert b is None and json.loads(a)==z
    mem.append(dict(queue=i%2,order=json.loads(a),label=x['repo']+' release '+str(x['block']+1),snapshot=x['commits'],sort='churn_desc/id_asc',cut=10))
save(out/'memory.json',mem)
save(out/'generation-lock.json',{p.name:sha(p) for p in [src/'core.py',src/'bench.py',out/'input.json',out/'memory.json',out/'old.sqlite',out/'design.json']})
print('verified',len(wins),'windows',len(set(x['repo'] for x in wins)),'repositories')



