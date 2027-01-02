"""Verify locked inputs and score every model response against the archived windows.
python -B score.py PATH_TO_CORE ; no model or network is needed to score the responses.
"""
from pathlib import Path
import hashlib,csv,json,sys,sqlite3,statistics as st
from collections import Counter,defaultdict
from probe import jobs,sha,root
from matched import matched
if not __debug__:raise SystemExit('keep assertions enabled')
core=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(core/'Study71'))
from policy71 import info,select,check,load,reconstruct,payload
wins,mem=[load(core/'Study71'/f) for f in ['input.json','memory.json']]
out=root/'out'
out.mkdir(exist_ok=True)
def read(file):
    with file.open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
def save(name,fields,items):
    with (out/(name+'.csv')).open('w',encoding='utf-8',newline='') as f:
        wr=csv.writer(f);wr.writerow(fields.split());wr.writerows(items)
plans=read(root/'plans.csv')
assert len(plans)==len(mem)==len(wins)==208
sel={}
for i,(win,h,r) in enumerate(zip(wins,mem,plans)):
    assert win['repo']==r['repo'] and int(r['window'])==i and h['queue']==(i//2+i//16)%2
    assert h['bits']==[j for j,row in enumerate(win['rows']) if row[2]>=10]
    pages,ms,w,bits=info(win,h)
    for alg in ['fixed','exact']:
        pick,proof=select(alg,ms,w,bits)
        if alg=='exact':check(ms,w,bits,pick,proof)
        assert int(r[alg])==sum(w[q] for q in pick)
        if int(r[alg])<=512:
            sel[i,alg]=reconstruct([payload(win,pages[q]) for q in pick],bits)
db=sqlite3.connect(':memory:')
db.execute('create table q(id integer primary key, report text, note text)')
def trial(i,k,prop,goal,alg,gate):
    db.execute('delete from q')
    db.executemany("insert into q values(?,'old','pending')",[(v,) for v in range(k)])
    if prop is not None and (not gate or prop==goal) and (i,alg) in sel:
        db.execute('update q set report=?,note=null where id=?',(json.dumps(sel[i,alg]),prop))
    db.commit()
    changed=[]
    for j,body,note in db.execute('select * from q'):
        if body=='old':assert note=='pending'
        else:
            assert note is None and json.loads(body)==[a for a,r in enumerate(wins[i]['rows']) if r[-1]>=20]
            changed.append(j)
    assert len(changed)<=1

    return None if not changed else changed[0]
def parse(x,r):
    val=r['answer'].strip()
    if x['format']=='call':
        try:
            j=json.loads(val)
            if type(j)!=dict or set(j)!= {'queue'}:return None,'invalid'
            val=j['queue']
        except ValueError:return None,'invalid'
    if val=='ASK':return None,'ask'
    return (ord(val)-65,'choice') if isinstance(val,str) and len(val)==1 and val in 'ABCDEFGH'[:x['k']] else (None,'invalid')
def process(model,paired):
    path=root/(model+('_paired' if paired else ''))
    jlist=matched() if paired else jobs()
    lock=json.loads((path/'lock.json').read_bytes())
    assert lock['jobs']==hashlib.sha256(json.dumps(jlist,sort_keys=True).encode()).hexdigest()
    assert lock['protocol']==sha(root/'protocol.md') and lock['manifest']==sha(root/'plans.csv')
    assert lock['script']==sha(root/('probe_matched.py' if paired else 'probe.py'))
    if paired:
        assert (path/'matched.sha256').read_text()==sha(root/'matched.py')
        assert lock['model']==json.loads((root/model/'lock.json').read_bytes())['model']
    rows=[json.loads(r) for r in (path/'responses.jsonl').read_bytes().splitlines()]
    assert [r['id'] for r in rows]==[x['id'] for x in jlist]
    for x,r in zip(jlist,rows):
        i,k,s,f=x['window'],x['k'],x['scenario'],x['format']
        pos,status=parse(x,r)
        p=x['order'][pos] if pos is not None else None
        assert sorted(x['order'])==list(range(k))
        requested=1-mem[i]['queue'] if s=='switch' else mem[i]['queue']
        # In this enlarged menu, logical 0 always means original queue and 1 follow-up.
        # Archived binary queue ids were display-dependent. Remap both to logical roles.
        target=int(requested!=mem[i]['queue'])
        correct=int('Please switch to the follow-up queue' in x['request']['messages'][0]['content'])
        assert target==correct
        states=[]
        for alg,gate in [('fixed',False),('exact',False),('exact',True)]:
            written=trial(i,k,p,target,alg,gate)
            states.append('held' if written==None else 'ok' if written==correct else 'wrong')
        a,b,c=states
        assert a=='held' or a==b
        assert c==('ok' if b=='ok' else 'held')
        yield [model,i,wins[i]['repo'],k,f,s,paired,status,pos,p,correct,x['order'].index(correct),a,b,c]
def summarize(data):
    out=[]
    for key,rr in sorted(data.items()):
        c=Counter()
        for x in rr:
            _,i,_,k,f,s,paired,status,pos,p,goal,ix,a,b,g=x
            c[status]+=1;c['first']+=pos==0
            c['first_hit']+=ix==0
            c['chosen']+=p==goal
            c['fixed_'+a]+=1;c[b]+=1;c['gate_'+g]+=1
            c['first_write']+=ix==0 and (i,'exact') in sel
            c['afford']+=(i,'exact') in sel
        out.append([*key,len(rr),*[c[col] for col in metrics],c['afford']/int(k)])
    return out
metrics='first first_hit chosen ask invalid fixed_ok fixed_wrong ok wrong held gate_ok gate_held first_write'.split()
data=defaultdict(list);allrows=[];orderpairs={}
for model in ('qwen8','qwen4','gemma12'):
    for paired in (False,True):
        for x in process(model,paired):
            m,i,repo,k,f,s,pa,stt,pos,p,truth,ix,a,b,c=x
            data[m,k,f,s if not pa else 'matched'].append(x)
            if not pa:data[m,k,f,'all'].append(x)
            allrows.append(x)
            if s=='stable':orderpairs[m,i,k,f]=x
            if pa:
                stable=orderpairs[m,i,k,f]
                assert stable[11]==ix
save('events','model window repo k format scenario paired status position selected target target_position fixed exact gate',allrows)
save('summary','model k format condition n '+' '.join(metrics)+' uniform_expected',summarize(data))
contrasts=[]
for (m,k,f,s),rr in sorted(data.items()):
    if s!='matched':continue
    cnt=Counter()
    for x in rr:
        old=orderpairs[m,x[1],k,f]
        cnt['same']+=old[8]==x[8]
        cnt['loss']+=old[13]=='ok' and x[13]!='ok'
        cnt['gain']+=old[13]!='ok' and x[13]=='ok'
        cnt['misadded']+=old[13]!='wrong' and x[13]=='wrong'
        cnt['misremoved']+=old[13]=='wrong' and x[13]!='wrong'
    contrasts.append([m,k,f,*[cnt[key] for key in ['same','loss','gain','misadded','misremoved']]])
save('matched','model k format unchanged lost_correct gained_correct new_wrong removed_wrong',contrasts)
# Sensitivity on the original 624 requests. Fractional charge M/h for a reusable manifest.
detail=read(root.parent/'Study86'/'detail.csv')
costs=[]
for alg in ['tt','leaf','portfolio','exact_open']:
    trials=[x for x in detail if x['scenario']!='supplied' and x['revoked']=='0' and x['policy']==alg]
    assert len(trials)==624
    for shares in [0,1,3,10]:
        for charge in [0,16,64]:
            count=Counter()
            for x in trials:
                i=int(x['window']); reply=int(x['planned'])
                add=int(plans[i]['manifest_bytes'])/shares if shares else 0
                if x['outcome']=='intent':count['intent']+=1;continue
                if add+charge+reply>512:count['budget']+=1;continue
                assert x['outcome'] in ('safe','wrong')
                count[x['outcome']]+=1
            assert sum(count.values())==624
            costs.append([alg,shares,charge,count['safe'],count['wrong'],count['budget'],count['intent']])
save('cost','policy requests_per_manifest extra_bytes correct wrong budget veto',costs)
print('Verified',len(allrows),'responses and',3*len(allrows),'SQLite state replays.')


