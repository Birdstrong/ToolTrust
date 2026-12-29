from pathlib import Path as P
import json,time,sys,subprocess as sp,random,hashlib,os
here=P(__file__).resolve().parent
repos=dict(click='433aba86a63681012bf7173a8881d3aca0ecc9e8',fastapi='a2041abbd9a840b67d3e0567852ac548303bbdde',flask='49943b5a94413a530761350f04e896f76e8d620e',pandas='4c44177ea3590f33c0f786abd6e9bd43ca506019',pytest='b252dc21da10c669486b2ace7b052a6b049b7e4b',requests='8dd3b26bf59808de24fd654699f592abf6de581e')
desc=['command line interfaces','typed web APIs','lightweight web applications','tabular data analysis','automated test suites','HTTP clients']
models66=['Qwen','Gemma','Llama']
def h(data):return hashlib.sha256(data).hexdigest()
def save(p,x):
 with p.open('x',encoding='utf8') as f:json.dump(x,f,ensure_ascii=True,separators=(',',':'))
def load(p):return json.loads(p.read_bytes())
def git(r,*args,raw=None,ok=True):
 p=sp.run(['git','-C',str(r),*args],input=raw,capture_output=True)
 if ok and p.returncode:raise RuntimeError((args,p.stderr[-400:]))
 return p.stdout if ok else p
def tasks():
 rng=random.Random(66017);tasks=[]
 for i,name in enumerate(repos):
    for j in range(16):
        k=rng.randrange(2);ids=[i,i];ids[1-k]=(i+3)%6
        tasks.append(dict(id=len(tasks),repo=name,window=j,goal=k,cards=[list(repos)[v] for v in ids],model=models66[(i+j)%3],request=desc[i]))
 return tasks
def result(rows):return sorted([k for k,(c,f,n) in enumerate(rows) if f.endswith('.py') and n>=10])

