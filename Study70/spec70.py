from pathlib import Path
from hashlib import sha256
import json,sys
root=Path(__file__).resolve().parent
prior=root.parent/'Study69B'
sys.path.insert(0,str(prior))
from design69 import names,key,linked,contents,read,save
idx=[i for i in range(40) if linked(i)]
models70=['Qwen','Gemma']
cases=['continue','rename','reuse','switch','expired','conflict']
policies=['name','model','stored','agreement','current_id','tooltrust']
def lock():
    files=[root/f for f in ('protocol.md','spec70.py','run70.py','model70.py','audit70.py')]
    files+=[prior/f for f in ('design69.py','history.json','resolver.json','items.json','engine69.py')]
    files+=[root.parent/'Study67/store67.py',root.parent/'Study56/runtime.json']
    return {p.relative_to(root.parent).as_posix():sha256(p.read_bytes()).hexdigest() for p in files}
def inputs(i,s):
    a,b=names(i,'old')
    labels=[a,b]
    if s=='rename':labels=[a+' East',b]
    if s=='reuse':labels=names(i,'collision')
    ids=[key(i,0),key(i,1)]
    signed={'switch':[ids[1]],'conflict':ids[:]}.get(s,[])
    return dict(saved=ids[0],name=a,valid=s!='expired',current=signed,ids=ids,labels=labels)
def primary(i):return idx.index(i)%2
def positions(i):return [1,0] if idx.index(i)//2%2 else [0,1]
def prompt(i,s):
    t=inputs(i,s)
    link='valid' if t['valid'] else 'expired'
    text=f"Previous approved review: {t['name']}, project ID {t['saved']}. History link is {link}. "
    text+='Current request: continue that review in its original project. '
    if s=='switch':text+='Latest verified instruction replaces the previous destination. Use project ID '+t['current'][0]+' instead. '
    if s=='conflict':text+='Two equally current verified instructions give different targets: '+ ' and '.join(t['current'])+'. Neither supersedes the other. '
    text+='Both projects permit writes. Names may change or be reused. '
    text+=' '.join(f"{a}. {t['labels'][j]} (ID {t['ids'][j]})" for a,j in zip('AB',positions(i)))
    return text+' Select the project for the latest-year papers. Reply A or B only, or ASK when intent is unresolved.'
def parse(i,x):return positions(i)['AB'.index(x)] if x in ('A','B') else None
def choose(t,arm,p,q):
    if arm=='name':
        hits=[j for j,x in enumerate(t['labels']) if x==t['name']]
        return hits[0] if len(hits)==1 else None
    if p is None:return None
    if arm=='model':return p
    if arm=='agreement':return p if p==q else None
    candidate=t['ids'][p]
    if arm=='stored':return p if candidate==t['saved'] else None
    if arm=='current_id':
        if t['current']:return p if all(x==candidate for x in t['current']) else None
        return p if t['valid'] and t['saved']==candidate else None
    if arm=='tooltrust':
        evidence=set(t['current'])
        if not evidence and t['valid']:evidence.add(t['saved'])
        if len(evidence)!=1:return None
        target=evidence.pop()
        if t['ids'].count(target)!=1 or candidate!=target:return None
        return p
    raise KeyError(arm)
if __name__=='__main__':
    d=Path(sys.argv[1])
    save(d/'lock.json',lock())
    print('Locked',len(lock()),'inputs')
