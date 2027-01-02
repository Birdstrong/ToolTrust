import sys,csv,time,gc,subprocess as sp
from pathlib import Path as P
here=P(__file__).resolve().parent
code=here.parent/'Study79'
sys.path.insert(0,str(code))
from core import *
from controls import catalog,payload
from rank import tree
from safe import improve
data,out,root=map(P,sys.argv[1:4])
def collect():
    out.mkdir()
    save(out/'frozen.json',{p.name:sha(p) for p in [*here.glob('*.py'),here/'protocol.md',here/'refs.json',*code.glob('*.py'),*data.glob('*.json')]})
    prev={h for s in [71,74,78] for r in load(data/f'{s}.json') for h in r['commits']}
    prev.update(h for a in load(root/'Run75/history.json').values() for h,_ in a)
    wins=[]
    for name,h in sorted(load(here/'refs.json').items()):
        if not h:continue
        raw=sp.check_output(['git','-C',str(root/'Run71/repos'/name),'log','--first-parent','--diff-merges=first-parent','--no-renames','--no-ext-diff','--no-textconv','--format=%x1e%H','--numstat','-z','--skip=444','-n','181',h,'--'])
        parts=raw.split(b'\x1e')[1:]
        for t in range((len(parts)-1)//15):
            rows=[];commits=[]
            for j,b in enumerate(parts[t*15:t*15+15]):
                rev=b[:40].decode()
                assert rev not in prev
                prev.add(rev)
                commits.append(rev)
                for a in b[40:].strip(b'\n\0').split(b'\0'):
                    if not a:continue
                    x,y,p=a.split(b'\t',2)
                    if p.endswith(b'.py') and x!=b'-':rows.append([j,hashlib.sha256(p).hexdigest()[:16],int(x)+int(y)])
            wins.append(dict(repo=name,commits=commits,rows=rows[:64]))
    save(out/'80.json',wins)
    print('Transfer windows',len(wins),flush=True)
    with sqlite3.connect(out/'old.sqlite') as c:
        c.execute('create table reports(id text primary key,selection text,note text)')
        c.executemany("insert into reports values(?,'previous','pending')",[(str(i),) for i in range(len(wins))])
    old=cli(root/'Run71',True)
    for i,r in enumerate(wins):
        z=sorted((j for j,v in enumerate(r['rows']) if v[-1]>=10),key=lambda j:-r['rows'][j][-1])
        assert old(out/'old.sqlite',str(i),z,True)=='ok'
    sp.run([sys.executable,'-B',__file__,*sys.argv[1:4],'new'],check=True)

def trial(s,i,x,z):
    pg=catalog(x)
    w=[len(enc([[j,'00000000'] for j in p])) for p in pg]
    start=time.perf_counter_ns()
    plans,best,ref=tree(z,pg,w)
    mid=time.perf_counter_ns()
    use,b,total=improve(z,pg,w,ref)
    end=time.perf_counter_ns()
    vals=[]
    rank={j:r for r,j in enumerate(z)}
    for t,limit in enumerate(b):
        sel,seq=use(lambda j:((v,rank.get(v,len(z))<t) for v in pg[j]))
        assert sel==sorted(z[:t])
        price=sum(w[j] for j in seq)
        assert price<=limit
        vals.append(price)
    assert sum(vals)==total and max(b)==plans['portfolio'][0]
    target=[j for j,v in enumerate(x['rows']) if v[-1]>=20]
    paths=[]
    for fn in (lambda fetch:ref('portfolio',fetch),use):
        sel,seq=fn(lambda j:((v,int(y)>=20) for v,y in json.loads(payload(x,pg[j]))))
        assert sel==target
        paths.append(seq)
    before,after=[sum(w[j] for j in seq) for seq in paths]
    assert before==b[len(sel)] and after==vals[len(sel)]
    return [s,i,x['repo'],len(z),sum(b),total,max(b),max(vals),before,after,len(paths[0]),len(paths[1]),sum(v<k for v,k in zip(vals,b)),(mid-start)/1e6,(end-mid)/1e6],sel,[s,i,b,vals,paths]
def run():
    offline=sys.argv[4]=='offline'
    if not offline:
        cmd=cli(root/'Run71',False)
        with sqlite3.connect(out/'new.sqlite') as c:
            c.execute('create table reports(id text primary key,selection text,note text)')
            c.executemany("insert into reports values(?,'previous','pending')",[(str(i)+'/'+str(j),) for i in range(len(load(out/'80.json'))) for j in range(2)])
    with sqlite3.connect((out/'old.sqlite').resolve().as_uri()+'?mode=ro',uri=True) as c:
        prior={int(k):json.loads(v) for k,v,n in c.execute('select * from reports') if n is None}
    with (out/('recheck.csv' if offline else 'scores.csv')).open('w',newline='') as f,(out/('check.jsonl' if offline else 'paths.jsonl')).open('w') as g:
        writer=csv.writer(f)
        writer.writerow('source id repo k sum0 sum1 max0 max1 paid0 paid1 pages0 pages1 improved build_ms extra_ms'.split())
        for s in (80,71,74,78):
            for i,x in enumerate(load((out if s==80 else data)/f'{s}.json')):
                z=sorted((j for j,v in enumerate(x['rows']) if v[-1]>=10),key=lambda j:-x['rows'][j][-1])
                if s==80:assert z==prior[i]
                row,selection,log=trial(s,i,x,z)
                writer.writerow(row)
                print(json.dumps(log),file=g)
                if i%20==0:gc.collect()
                if s==80 and not offline:
                    for j in range(2):assert cmd(out/'new.sqlite',str(i)+'/'+str(j),selection,False)=='ok'
            print(s,'complete',flush=True)
    with sqlite3.connect((out/'new.sqlite').resolve().as_uri()+'?mode=ro',uri=True) as c:
        win=load(out/'80.json')
        stored=list(c.execute('select * from reports'))
        assert len(stored)==len(win)*2
        for k,v,n in stored:assert json.loads(v)==[j for j,a in enumerate(win[int(k.split('/')[0])]['rows']) if a[2]>=20] and n is None
    if offline:assert (out/'paths.jsonl').read_bytes()==(out/'check.jsonl').read_bytes()
if __name__=='__main__':
    if len(sys.argv)==4:collect()
    else:run()

