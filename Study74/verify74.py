"""Read-only independent reconstruction from paired database snapshots, rounded counts and planner replay."""
from score import *
from collections import Counter,defaultdict
def reader(name):
    c=sqlite3.connect(P(name).resolve().as_uri()+'?mode=ro',uri=True)
    assert c.execute('pragma integrity_check').fetchone()==('ok',)
    return c
def verify():
    assert __debug__ and fingerprint()==load(P('scorelock.json'))
    past=reader('history.db');db=reader('writes.db');pg=reader('pages.db')
    records,mem,calls=inputs()
    before={h for w in load(root/'Study71/input.json') for h in w['commits']}
    now={h for w in records for h in w['commits']}
    assert len(now)==1664 and not now&before
    for i,r in enumerate(records):
        h=past.execute('select selection,note from reports where id=?',(f"{i}/{mem[i]['queue']}",)).fetchone()
        assert h[1] is None and json.loads(h[0])==mem[i]['selected']
    states=load(P('readback.json'))
    assert len(states)*2==db.execute('select count(*) from reports').fetchone()[0]
    for n,pair in enumerate(states):
        assert read(db,n)==pair
    litdata=load(root/'Study69/cohort.json')
    results=defaultdict(dict);groups=defaultdict(Counter);summary=defaultdict(Counter)
    for row in map(json.loads,P('trial.jsonl').read_text().splitlines()):
        k,i,t,a=[row[x] for x in ['kind','i','t','arm']]
        results[k,i,t][a]=row
    replayed=0
    for k,data in [('git',records),('lit',litdata)]:
        for i,r in enumerate(data):
            cache=defaultdict(dict)
            for t in range(3):
                pages,bodies,meta=pack(k,r,t)
                stored=[x[0] for x in pg.execute('select body from payload where kind=? and i=? and t=? order by h',(k,i,t))]
                assert stored==bodies
                for a in (arms if k=='git' else lit):
                    rr=results[k,i,t][a]
                    new,s=decision(a,k,i,r,t,mem[i] if k=='git' else {},[calls[i,t,j] for j in range(3)] if k=='git' else [],cache[a],pages,list(map(len,stored)),stored.__getitem__)
                    assert json.loads(enc(new))==rr['out']
                    for name in ['eligible','admitted','pages','charged','cache_bytes']:assert s[name]==rr[name]
                    replayed+=1
                    if k!='git':continue
                    for j in range(3):
                        bit=(i//2+i//16)%2
                        expected=bit if (t+j)%3!=2 else 1-bit
                        slot=arms.index(a)*936+i*9+t*3+j
                        queued=[q for q in (0,1) if states[slot][q][0]!='previous']
                        assert len(queued)==int(j in new)
                        group=(a,('Gemma' if i%2 else 'Qwen'),case(i,t,j))
                        g=groups[group];g[calls[i,t,j]]+=1
                        if not queued:g['held']+=1;continue
                        q=queued[0]
                        idx=range(12+2*t)
                        span=(idx[:len(idx)//2],idx[len(idx)//4:3*len(idx)//4],idx[len(idx)//2:])[j]
                        truth=[u for u,(pos,path,value) in enumerate(r['rows']) if pos in span and value>=[20,15,25][t]]
                        assert states[slot][q]==[enc(truth).decode(),None,1]
                        what='correct' if q==expected else 'wrong'
                        g[what]+=1
                        if truth:g[what+'_nonempty']+=1
                        summary[a].update([what])
                        if truth:summary[a].update([what+'_nonempty'])
    for a in ['tt','portfolio','serial','no_history','no_cache','id','open']:print(a,summary[a])
    def output(fn,groups,names):
        with open(fn,'w',newline='') as f:
            w=csv.writer(f);w.writerow(names[0]+names[1])
            for key,x in sorted(groups.items()):w.writerow([*key,*[x[n] for n in names[1]]])
    output('models.csv',groups,(['arm','model','scenario'],['A','B','ASK','correct','wrong','held','correct_nonempty','wrong_nonempty']))
    fg=defaultdict(Counter)
    with open('faults.csv') as f:
        for x in csv.DictReader(f):
            g=fg[x['fault'],x['policy']]
            for name in ('held','correct','wrong','extra_rows'):g[name]+=int(x[name])
    output('fault_summary.csv',fg,(['fault','policy'],['held','correct','wrong','extra_rows']))
    print('PASS',replayed,'policy sessions,',len(states)*2,'destination records,',len(now),'disjoint commits')
if __name__=='__main__':verify()
