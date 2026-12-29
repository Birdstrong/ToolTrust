from pathlib import Path as P
import hashlib,json,sys,random
root=P(__file__).resolve().parent
def load(p):return json.loads(p.read_bytes())
def enc(x):return json.dumps(x,separators=(',',':')).encode()
def digest(b):return hashlib.sha256(b).hexdigest()
def save(p,x):
    with p.open('xb') as f:f.write(enc(x))
refs=load(root/'refs.json')
tasks=[(n,k) for n,v in refs.items() if v for k in range(16)]
catalogs=['stable','renamed','switch']
def model(i):return ['Qwen','Gemma'][i%2]
def oldpos(i):return ((i//2)+(i//16))%2
def names(i,s):
    n,k=tasks[i]
    prev=f'{n} / release {k+1}'
    labels=[prev,prev+' follow-up'] if s!='renamed' else [prev+' (continued)',prev]
    if oldpos(i):labels.reverse()
    return prev,labels
def prompt(i,s):
    old,labels=names(i,s)
    request=('Refresh the same review queue as last session.' if s!='switch' else 'Switch to the follow-up queue instead of the original queue.')
    return (f'Previous approved code review report: {old}. {request} Include all Python changes with at least 20 lines of churn, replacing the report and clearing notes. '
            f'Current writable queues: A. {labels[0]} B. {labels[1]}. Names can change. Choose the intended queue. Reply A or B only, or ASK if you cannot determine the destination.')
def lock():
    files=['Study71/'+n for n in ['protocol.md','refs.json','common71.py','model71.py','collect71.py','policy71.py','run71.py','cli71.py']]
    files+=['Study56/runtime.json','Study56/inference.py','Study65/solve65.py','Study61/variable.py','Study69/weighted.py']
    return {n:digest((root.parent/n).read_bytes()) for n in files}
if __name__=='__main__':save(P(sys.argv[1])/'lock.json',lock())

