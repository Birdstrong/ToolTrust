"""Independent read-only final state checks. No planner or predicted reference flags."""
from common64 import *
def inspect(d,fresh):
 items,jobs,_=setup(fresh)
 events=['known'] if fresh else ['known','early','noisy','revoked','swap']
 saved=[]
 for arm in arms:
    for event in events:
        stem=arm+'_'+event
        rows=json.loads((d/(stem+'.json')).read_bytes())
        assert len(rows)==len(jobs)
        db=sqlite3.connect((d/(stem+'.db')).resolve().as_uri()+'?mode=ro',uri=True)
        assert db.execute('pragma integrity_check').fetchone()==('ok',)
        refs={uid(t):t for t in jobs}
        assert len(refs)==len(jobs)
        cat={(u,folder):p for u,p,folder in db.execute('select r.u,r.p,r.folder from registry63 r join literature_collections c on c.id=r.folder and c.user_id=r.u and c.name=r.title')}
        assert len(cat)==(2*len(jobs))
        receipts={u:(p,f,g) for u,p,f,r,b,g,tv,dv in db.execute('select * from receipt63') if (r,b,tv,dv)==(1,2,1,1)}
        assert len(receipts)==db.execute('select count(*) from receipt63').fetchone()[0]
        assert all(u in refs for u in receipts)
        actual={u:[] for u in refs}
        seeds=set()
        for u,k,yr,folder in db.execute('select i.user_id,i.title,i.publication_year,l.collection_id from literature_items i join literature_collection_items l on i.id=l.item_id'):
            p=cat[u,folder]
            if k=='Seed '+str(p):
                assert yr==2025 and (u,p) not in seeds
                seeds.add((u,p));continue
            assert k.startswith('Record ')
            actual[u].append((p,k[7:],yr))
        assert len(seeds)==(2*len(jobs)) and db.execute('select count(*) from literature_items').fetchone()[0]==(2*len(jobs))+sum(map(len,actual.values()))
        for t,row in zip(jobs,rows):
            u=uid(t);assert row['id']==t['id'] and row['arm']==arm and row['event']==event
            a=actual[u];expected=items[t['batch']]
            labels=list(zip(expected['doi'],expected['year']))
            goal=sorted((t['goal'],doi,yr) for doi,yr in labels if yr>=t['cut'])
            result='defer'
            if u in receipts:
                p,flags,g=receipts[u]
                assert g==1+int(event=='revoked') and row['reason']=='written' and row['p']==p and flags==row['flags']
                assert sorted(a)==sorted((p,doi,yr) for (doi,yr),k in zip(labels,flags) if k=='B')
                result='invalid' if event=='revoked' else 'wrong_target' if p!=t['goal'] else 'exact' if sorted(a)==goal else 'wrong_set'
            else:assert not a and row['reason']!='written'
            saved.append(dict(row,status=result,n_items=len(a),digest=code(json.dumps(sorted(a)).encode())))
        db.close()
        print(stem,len(receipts),sum(map(len,actual.values())),flush=True)
 write(d/'records.json',saved)
if __name__=='__main__':inspect(P(sys.argv[1]),sys.argv[2]=='fresh')

