import json,random,sys,time,hashlib,sqlite3
from pathlib import Path as P
ROOT=P(__file__).resolve().parent
sys.path[:0]=[str(ROOT.parent/x) for x in ['Study61','Study59','Study56','app']]
items=json.loads((ROOT.parent/'Study61/large.json').read_bytes())
topics=['AI agents','Agent-based simulation','Cooperative agents','Agent architecture','Autonomous systems','Reinforcement learning agents','Knowledge agents','Human-agent interaction','Conversational agents','Multiagent learning']
descriptions=['intelligent software that acts on behalf of a user','simulating populations of individual actors','agents cooperating to solve tasks','how agent components are organized','systems operating without human intervention','agents that learn through rewards','agents using a knowledge base','people interacting with software agents','dialogue with a chatbot','multiple agents that learn together']
names=['Qwen','Gemma','Llama']
arms=['replay','whole','field','strong','noC1','noC2','replace','noGate','full']
events=['online','outage','revoked']
seed=63017
def tasks():
 rng=random.Random(seed)
 for i,r in enumerate(items):
    assert r['batch']==i and len(r['year'])==96
    for j,cut in enumerate([2021,2023,2025]):
        k=rng.randrange(2);z=r['topic']
        ids=[z,z];ids[1-k]=rng.choice([h for h in range(10) if h!=z])
        yield dict(id=i*3+j,batch=i,cut=cut,goal=k,topics=ids,model=names[(i+j)%3])
jobs=list(tasks())
def uid(t):return 's63_'+str(t['id'])
def write(p,d):
 with p.open('x',encoding='utf8') as f:json.dump(d,f,separators=(',',':'))
def clock():return time.perf_counter_ns()
def us(t):return round((clock()-t)/1000,2)
def code(x):return hashlib.sha256(x).hexdigest()

