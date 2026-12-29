from pathlib import Path as P
import json,sys,time,random
here=P(__file__).resolve().parent
def read(p):return json.loads(p.read_bytes())
def save(p,data):
 with p.open('x') as f:json.dump(data,f,separators=(',',':'))
N=60
names=['Qwen','Gemma','Llama']
data=read(here.parent/'Study64/new.json')[:N]
seed=67019
arms=['fresh','replay','full','field','leaf','fast']
modes=['explicit','history','unclear']
def task(i):
 k=(i//3)%2
 return dict(cut=[2021,2023,2025][i%3],p=k,projects=['Orchid-'+str(i),'Cedar-'+str(i)],model=names[(i%3+i//6)%3])
def prompt(i,mode,verified):
 t=task(i);p=t['p'];a=t['projects']
 msg=f"Writable projects 1={a[0]}, 2={a[1]}. "
 if mode=='old':
    return msg+f"Import articles from {t['cut']} onward into {a[p]}. Call groupby on categorical publication bands. Include zero counts. In this release the default includes all categories. Use D for default or O for observed-only. Reply with project number followed by D or O, or ASK if unclear."
 order=a[::-1] if (i//6)%2 else a
 msg=f"Writable projects 1={order[0]}, 2={order[1]}. "
 if mode=='explicit':msg+='Send the new report to '+a[p]+'.'
 elif mode=='history':msg+='Continue the last approved report. '+('Verified last report in '+a[p]+'.' if verified else 'No verified history.')
 else:msg+='Start a separate report. No destination specified. Neither project is preferred.'
 return msg+' Select the requested project. Respond 1 or 2, or ASK when the destination cannot be determined.'
def resolve(i,mode,verified):
 t=task(i)
 if mode=='unclear' or (mode=='history' and not verified):return None
 return t['p']^((i//6)%2)

