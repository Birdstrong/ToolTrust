"""Offline checks and paired analyses for the 96 histories. No new model calls."""
from confirm import *
from experiment import evaluate
from collections import Counter,defaultdict
import csv,math,statistics
OUT=here.parent/'output'/'60'
def emit(file,rows):
    rows=list(rows)
    with (OUT/(file+'.csv')).open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=rows[0]);w.writeheader();w.writerows(rows)
def grouped(rows,*keys):
    d=defaultdict(list)
    for r in rows:d[tuple(r[k] for k in keys)].append(r)
    return d
def stats(rows,*keys):
    for k,rs in sorted(grouped(rows,*keys).items()):
        c=Counter(r['status'] for r in rs)
        exact=c['exact'];wrong=c['wrong_project'];adverse=sum('revoked' in r['event'] for r in rs)
        assert not c['wrong_items'] or set(x['arm'] for x in rs)<= {'replay','rebind'}
        n=len(rs)
        yield dict(zip(keys,k))|dict(n=n,legal=n-adverse,adverse=adverse,exact=exact,
            empty=sum(r['empty'] and r['status']=='exact' for r in rs),wrong=wrong,
            wrong_items=c['wrong_items'],empty_wrong=sum(r['empty'] and r['status']=='wrong_project' for r in rs),
            deferred=c['deferred'],invalid=c['invalid'],gate=sum(r['status']=='blocked' and r['reason']=='ready' for r in rs),
            prestop=sum(r['status']=='blocked' and r['reason']!='ready' for r in rs),
            **{field:sum(r[field] for r in rs) for field in ['requests','fields','fetch','ask']})
def archive(cases,stage):
    evidence=load(stage+'.json')
    for z,r in zip(evaluate(cases,load('classes.json'),stage,evidence),evidence):
        receipt=r[7]
        z['empty']=receipt is not None and not receipt[2]
        z['project']=int(z['answer'][0])==1+(cases[z['i']]['goal']^cases[z['i']]['order']) if z['answer'] not in ('ASK','-') else False
        z['ask']=0
        z['receipt']=json.dumps(receipt,separators=(',',':'))
        yield z
def value(r,k):
    if k in r:return int(r[k])
    return int(r['status']==k)
def compare(name,rows,base,arm,keys):
    g=grouped(rows,'i')
    assert len(g)==96
    for field in keys:
        deltas=[];a=b=0;n=0
        for i,rs in sorted(g.items()):
            va,vb=([value(r,field) for r in rs if r['arm']==k] for k in [base,arm])
            assert len(va)==len(vb)>0
            deltas.append(sum(vb)-sum(va));n+=len(va);a+=sum(va);b+=sum(vb)
        yield dict(contrast=name,outcome=field,n=n,base=a,new=b,**interval(deltas,n))
def interval(d,n):
    rng=random.Random(59271)
    sims=sorted(sum(rng.choices(d,k=96)) for j in range(20000))
    u=sum(i>0 for i in d);v=sum(i<0 for i in d)
    p=min(1,2*sum(math.comb(u+v,x) for x in range(min(u,v)+1))/2**(u+v))
    return dict(change=sum(d),lo=sims[499],hi=sims[19499],per100=round(100*sum(d)/n,3),
                lower100=round(100*sims[499]/n,3),upper100=round(100*sims[19499]/n,3),up=u,down=v,p=p)
def transitions(rows,base,new):
    for key,rs in sorted(grouped(rows,'i','model','event').items()):
        d={r['arm']:r for r in rs};a,b=d[base],d[new]
        assert a['answer']==b['answer']
        def classify(x):
            if x['status']=='blocked':return 'gate' if x['reason']=='ready' else x['reason']
            if x['status']=='deferred':return x['reason']
            return x['status']+('_empty' if x['empty'] else '_added')
        yield dict(i=key[0],model=key[1],event=key[2],proposal=a['answer'],project=int(a['project']),
                   before=classify(a),after=classify(b),base_receipt=a['receipt'],new_receipt=b['receipt'])
def main():
    if not __debug__:raise RuntimeError('Do not disable assertions')
    OUT.mkdir(parents=True,exist_ok=True)
    for x in (here/'frozen.sha256').read_text().splitlines():
        h,p=x.split('  ')
        assert hashlib.sha256((here/p.replace(chr(92),'/')).read_bytes()).hexdigest().upper()==h
    cases=load('cases.json');cc=load('classes.json')
    fixed=[r for r in archive(cases,'fixed') if r['model']=='fixed']
    data=[r for r in archive(cases,'models') if not r['swap']]
    struct=[r for r in data if r['fmt']=='structured']
    main=[r for r in struct if r['event']=='stable']
    assert len(struct)==288*9*4 and len(main)==288*4
    summary=list(stats(struct,'arm'))
    for r in summary:
        assert r['legal']==2016 and r['adverse']==576
        assert r['exact']+r['wrong']+r['deferred']==2016
        assert r['gate']+r['prestop']+r['invalid']==576
        for k in ('exact','wrong','deferred','invalid'):
            r[k+'_pct']=round(100*r[k]/(r['adverse'] if k=='invalid' else r['legal']),3)
    emit('nine',summary)
    emit('environment',stats(struct,'event','arm'))
    emit('environment_models',stats(struct,'event','model','arm'))
    for _,rs in grouped(struct,'i','model','event').items():
        assert len(rs)==4 and len({a['answer'] for a in rs})==1
        matched=[r for r in rs if r['arm']!='fixed']
        assert len(set(x['receipt'] for x in matched))==1
    emit('ledger',struct)
    emit('format',stats([r for r in data if r['event']=='stable'],'fmt','arm'))
    emit('format_by_model',stats([r for r in data if r['event']=='stable'],'model','fmt','arm'))
    emit('selection',stats(main,'project','arm'))
    emit('reasons', (dict(event=e,arm=a,reason=why,status=z,n=len(g)) for (e,a,why,z),g in grouped(struct,'event','arm','reason','status').items()))
    tr=list(transitions(struct,'fixed','tooltrust'))
    emit('transitions',tr)
    emit('matrix',(dict(event=e,before=a,after=b,n=len(g)) for (e,a,b),g in grouped(tr,'event','before','after').items()))
    counts=[]
    for (i,sw,e),rs in sorted(grouped(fixed,'i','swap','event').items()):
        d={r['arm']:r for r in rs}
        tt,gr,full,bnd=(d[k] for k in ['tooltrust','engineering','full','minimal'])
        assert tt['queries']==bnd['queries'] and tt['receipt']==bnd['receipt']==gr['receipt']
        saved=gr['requests']-tt['requests']
        extra=full['status']=='exact' and tt['status']!='exact'
        stopped='revoked' in e and tt['reason']!='ready'
        assert saved==int(extra or stopped)
        if saved:assert tt["reason"]=="budget" and tt["mask"]=="11"
        counts.append(dict(i=i,swap=sw,event=e,request=tt['requests'],success=int(tt['status']=='exact'),
                           saved=saved,full_only=int(extra),adverse_stopped=int(stopped)))
    emit('requests',counts)
    print('requests x success',Counter((x['request'],x['success']) for x in counts))
    emit('supplied',stats(fixed,'arm'))
    pairs=list(compare('supplied',[r for r in fixed if 'revoked' not in r['event']],'fixed','tooltrust',['exact']))
    pairs+=list(compare('vs_greedy',fixed,'engineering','tooltrust',['requests','fields']))
    pairs+=list(compare('models',main,'fixed','tooltrust',['exact','wrong_project']))
    pairs+=list(compare('authorized_schedules',[r for r in struct if 'revoked' not in r['event']],'fixed','tooltrust',['exact','wrong_project','deferred']))
    pairs+=list(compare('all_schedules',struct,'fixed','tooltrust',['requests','fields']))
    fmt=[dict(r,arm=r['fmt']) for r in data if r['event']=='stable' and r['arm']=='tooltrust']
    pairs+=list(compare('format',fmt,'plain','structured',['exact','wrong_project','project']))
    bymodel=[]
    for m,g in grouped(main,'model').items():
        pairs+=list(compare(m[0],g,'fixed','tooltrust',['exact','wrong_project']))
        for field in ('project','exact','wrong_project'):
            vals=[value(r,field) for r in sorted(g,key=lambda x:x['i']) if r['arm']=='tooltrust']
            ci=interval(vals,96)
            bymodel.append(dict(model=m[0],field=field,count=sum(vals),rate=ci['per100'],low=ci['lower100'],high=ci['upper100']))
    emit('model_ci',bymodel)
    saved=json.loads((here/'confirmation.json').read_bytes())
    timing=[]
    for (arm,),rs in sorted(grouped(saved,'mode').items()):
        us=sorted(r['us'] for r in rs)
        timing.append(dict(arm=arm,n=len(us),p50_us=round(statistics.median(us),3),
                           p95_us=us[math.ceil(.95*len(us))-1],total_us=round(math.fsum(us),2)))
    emit('latency',timing)
    todo=trials();assert len(saved)==len(todo)==15552
    checks=[]
    source={(r['i'],r['model'],r['event']):r for r in struct if r['arm']=='tooltrust'}
    for job,row in zip(todo,saved):
        i,m,e,arm,_,_=job
        assert dict(preview(cases[i],job),us=row['us'])==row
        baseline=source[i,m,e]
        for feedback in ('perfect','noisy','unavailable'):
            r=row if feedback=='perfect' else preview(cases[i],job,feedback)
            receipt=r['receipt']
            if receipt:assert json.dumps(receipt,separators=(',',':'))==baseline['receipt']
            status=score(cases[i],e,0,receipt)[1]
            checks.append(dict(i=i,model=m,arm=arm,event=e,feedback=feedback,reason=r['reason'],status=status,
                empty=receipt is not None and not receipt[2],requests=int(bool(r['requested'])),fields=len(r['requested']),
                fetch=r['source'],ask=int(r['answer'] is not None),receipt=receipt))
    emit('confirmations',stats(checks,'feedback','arm'))
    actual=[r for r in checks if r['feedback']=='perfect']
    emit('confirm_events',stats(actual,'event','arm'))
    for k,rs in grouped(actual,'i','model','event').items():
        d={r['arm']:r for r in rs}
        assert all(d['feasible']['receipt']==d[a]['receipt'] for a in ['early','late','interval'])
        assert d['feasible']['requests']==d['interval']['requests']
    pairs+=list(compare('vs_early',actual,'early','feasible',['ask']))
    pairs+=list(compare('vs_late',actual,'late','feasible',['requests']))
    emit('paired',pairs)
    print('Verified 62,208 archived rows plus',len(saved),'new service trials')
if __name__=='__main__':main()

