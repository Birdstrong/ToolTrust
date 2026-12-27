import numpy as np,itertools,os
import re,json,csv,ast,collections,math,hashlib
from pathlib import Path
def norm(x):return ' '.join(re.findall('[a-z0-9]+',str(x).lower()))
def tok(x):return set(norm(x).split())-set('a an the i my you your in to that of this is for do on have it what how was are with and at be where am me can would has so'.split())
def sim(a,b):return len(a&b)/math.sqrt(max(1,len(a)*len(b)))
def save(n,h,rows):
 with open(n+'.csv','w',encoding='utf8',newline='') as f:
  w=csv.writer(f);w.writerow(h.split());w.writerows(rows)
L=[]
for x in json.loads(Path('lm.json').read_bytes()):
 if x['question_type']!='knowledge-update':continue
 q=x['question'];u=tok(q)
 ss=sorted(zip(x['haystack_dates'],x['haystack_sessions']),key=lambda a:a[0])
 turns=[(i,j,z['content']) for i,(dt,s) in enumerate(ss) for j,z in enumerate(s) if z['role']=='user']
 prev=bool(re.search(r'previous|initial|before|just started|first three',q,re.I))
 anchors=set(re.findall(r'\b[A-Z][a-z]+\b',q)[1:])
 absent=any(a.lower() not in norm(' '.join(z for i,j,z in turns)).split() for a in anchors)
 for method in ['lexical','latest','scope']:
  t=[r for r in turns if method=='lexical' or r[0]==(0 if method=='scope' and prev else len(ss)-1)]
  i,j,z=max(t,key=lambda r:sim(u,tok(r[2])))
  skip=method=='scope' and absent
  gold=norm(x['answer']);hit=(' '+gold+' ') in (' '+norm(z)+' ')
  L.append([x['question_id'],int(x['question_id'].endswith('_abs')),method,i,j,int(skip),int(hit and not skip),int(any(' '+gold+' ' in ' '+norm(v)+' ' for _,_,v in turns))])
#save('updates','id negative method session turn defer hit extractable',L)
for a in (0,1):
 for m in ['lexical','latest','scope']:
  r=[z for z in L if z[1]==a and z[2]==m];print(a,m,len(r),sum(z[-3] for z in r),sum(z[-2] for z in r),sum(z[-1] for z in r))
D={k:v for l in open('contexts.jsonl',encoding='utf8') for k,v in json.loads(l).items()}
R=[]
for x in csv.DictReader(open('questions.csv',encoding='utf8')):
 task=x['question_type']
 if task not in ['provide_preference_aligned_recommendations','track_full_preference_evolution']:continue
 q=tok(x['user_question_or_message']);opts=[tok(v[3:]) for v in ast.literal_eval(x['all_options'])]
 t=[tok(v['content']) for v in D[x['shared_context_id']][:int(x['end_index_in_shared_context'])] if v['role']=='user']
 for m in ['current','lexical','recent','weighted']:
  ids=[] if m=='current' else list(range(len(t)))[-5:] if m=='recent' else sorted(range(len(t)),key=lambda i:sim(q,t[i])*(1+i/len(t) if m=='weighted' else 1),reverse=True)[:5]
  scores=[sim(q,o)+sum(sim(t[i],o) for i in ids)/max(1,len(ids)) for o in opts]
  a=chr(97+scores.index(max(scores)));R.append([x['persona_id'],x['question_id'],task,m,a,int('('+a+')'==x['correct_answer']),int(scores[ord(x['correct_answer'][1])-97]==max(scores)),scores.count(max(scores))])
def compare(label,cl,a,b):
 a=np.array(a);b=np.array(b);g=sorted(set(cl));d=np.array([[sum((b-a)[np.array(cl)==c]),cl.count(c)] for c in g]);rng=np.random.default_rng(1901)
 h=d[rng.integers(len(g),size=(20000,len(g)))].sum(1)
 v=d[:,0];v=v[abs(v)>1e-8]
 if len(v)<19:p=np.mean([abs(np.dot(v,x))>=abs(v.sum())-1e-9 for x in itertools.product([-1,1],repeat=len(v))])
 else:p=(1+sum(abs(rng.choice([-1,1],(50000,len(v)))@v)>=abs(v.sum())-1e-9))/50001
 print(label,len(g),len(v),np.round(np.array([a.mean(),b.mean(),(b-a).mean(),*np.quantile(h[:,0]/h[:,1],[.025,.975])])*100,4),p)
for t in sorted(set(x[2] for x in R)):
 a,b=[[x for x in R if x[2:4]==[t,m]] for m in ['current','lexical']]
 assert [x[1] for x in a]==[x[1] for x in b]
 for tag,f in [('first',lambda z:z[5]),('expected',lambda z:z[6]/z[7])]:compare(t+tag,[x[0] for x in a],list(map(f,a)),list(map(f,b)))
 diff=[]
 for seed in range(1000):
  rnd=np.random.default_rng(seed);m=[np.mean([x[6] and rnd.integers(x[7])==0 for x in q]) for q in [a,b]];diff.append(100*(m[1]-m[0]))
 print('seed percentiles',np.quantile(diff,[.025,.5,.975]))
 print('repeated current text',sum(any(x['user_question_or_message'] in z['content'] for z in D[x['shared_context_id']][:int(x['end_index_in_shared_context'])] if z['role']=='user') for x in csv.DictReader(open('questions.csv',encoding='utf8')) if x['question_type']==t))
lm=[x for x in json.loads(Path('lm.json').read_bytes()) if x['question_type']=='knowledge-update']
print('future or equal',sum(max(x['haystack_dates'])>=x['question_date'] for x in lm))
sets=[set(x['haystack_session_ids']) for x in lm if not x['question_id'].endswith('_abs')]
for k in range(len(sets)):
 for i in range(len(sets)):
  if sets[k]&sets[i]:sets[k]|=sets[i];sets[i]=sets[k]
cl=[min(x) for x in sets]
def hits(m):return [x[6] for x in L if x[2]==m and not x[1]]
for m in ['lexical','latest']:compare(m+' vs scope',cl,hits(m),hits('scope'))

old=L.copy()
L=[]
for x in json.loads(Path('lm.json').read_bytes()):
 if x['question_type']!='knowledge-update':continue
 q=x['question'];u=tok(q)
 ss=sorted(zip(x['haystack_dates'],x['haystack_sessions']),key=lambda a:a[0])
 ss=[z for z in ss if z[0]<x['question_date']];turns=[(i,j,z['content']) for i,(dt,s) in enumerate(ss) for j,z in enumerate(s) if z['role']=='user']
 prev=bool(re.search(r'previous|initial|before|just started|first three',q,re.I))
 anchors=set(re.findall(r'\b[A-Z][a-z]+\b',q)[1:])
 absent=any(a.lower() not in norm(' '.join(z for i,j,z in turns)).split() for a in anchors)
 for method in ['lexical','latest','scope']:
  t=[r for r in turns if method=='lexical' or r[0]==(0 if method=='scope' and prev else len(ss)-1)]
  i,j,z=max(t,key=lambda r:sim(u,tok(r[2])))
  skip=method=='scope' and absent
  gold=norm(x['answer']);hit=(' '+gold+' ') in (' '+norm(z)+' ')
  L.append([x['question_id'],int(x['question_id'].endswith('_abs')),method,i,j,int(skip),int(hit and not skip),int(any(' '+gold+' ' in ' '+norm(v)+' ' for _,_,v in turns))])
#save('updates','id negative method session turn defer hit extractable',L)
for a in (0,1):
 for m in ['lexical','latest','scope']:
  r=[z for z in L if z[1]==a and z[2]==m];print(a,m,len(r),sum(z[-3] for z in r),sum(z[-2] for z in r),sum(z[-1] for z in r))
save('time_audit','id negative method session turn defer hit extractable',L)
for x,y in zip(old,L):
 if x[6]!=y[6]:print('changed',x[0],x[2],x[6],y[6])
for m in ['lexical','latest']:compare(m+' vs scope strict',cl,hits(m),hits('scope'))

save('personas','task persona n delta_expected',[[task,persona,len(a),sum(y[6]/y[7]-x[6]/x[7] for x,y in zip(a,b))] for task in sorted(set(x[2] for x in R)) for persona in sorted(set(x[0] for x in R if x[2]==task)) for a,b in [[[x for x in R if x[0]==persona and x[2:4]==[task,m]] for m in ['current','lexical']]]])
