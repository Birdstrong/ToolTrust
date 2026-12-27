import numpy as np,sqlite3,json,csv,collections
def load(n):return json.load(open(n+'.json'))
W,A,B=map(load,['workflows','old17','new17'])
ref={(m[:-6],int(i),a,int(t)):(v,y) for m,i,a,t,v,y in csv.reader(open('reference.csv'))}
sel={(i,t):(v,y,k) for i,c,a,t,n,v,y,k in load('mechanism') if c=='coherent' and a=='select'}
gate={(r['model'],int(r['i']),int(r['target'])):(int(r['correct']),int(r['allowed'])) for r in csv.DictReader(open('gate.csv'))}
def proj(d,v):return v if d in ['flask','django'] else ('review' if (v>=2 if d=='pandas' else v>1) else 'accept')
def permit(mode,p,ks,d,t,v):
 raw=[p[k][t] for k in ks]
 effects=[proj(d,z) for z in raw]
 if not ks:return False
 if mode=='each':return all(e==v for e in effects)
 if mode=='unique' and len(ks)!=1:return False
 if mode=='raw' and len(set(raw))!=1:return False
 return len(set(effects))==1 and effects[0]==v
db=sqlite3.connect(':memory:')
db.execute('create table writes(id integer primary key, action text)')
out=[]
for r in csv.DictReader(open('proposals.csv')):
 m,i,a,k=r['model'],int(r['workflow']),r['arm'],int(r['profile'])
 d,h=W[i]['d'],W[i]['h']
 p=B[i]
 ks=list(range(len(p)));reads=0
 for b in range(7):
  if b and len(ks)>1:
   obs=p[h][b-1];reads+=1;ks=[j for j in ks if p[j][b-1]==obs]
  for t in [6,7]:
   v=proj(d,p[k][t])
   flags=[permit(z,p,ks,d,t,v) for z in ['unique','raw','effect','each']]
   assert flags[0]<=flags[1]<=flags[2]==flags[3]
   y=proj(d,A[i][h][t])
   assert (str(v),str(y))==ref[m,i,a,t],(i,v,y,ref[m,i,a,t])
   if b==6:
    assert sel[i,t][1:]==(y,ks)
    assert ref[m,i,a+'_gate',t][0]==(str(v) if flags[2] else '')
    if a=='recover':assert gate[m,i,t]==(int(v==y),int(flags[2]))
   for z,ok in zip(['unique','raw','effect','each'],flags):
    ix=len(out)
    if ok:db.execute('insert into writes values(?,?)',(ix,json.dumps(v)))
    out.append([ix,m,i,d,a,b,t,z,reads,len(ks),v,y,int(ok),int(v==y)])
assert len(out)==26880
db.commit()
for ix,v in db.execute('select * from writes'):assert json.loads(v)==out[ix][-4]
with sqlite3.connect('writes.db') as dest:db.backup(dest)
def save(n,head,rows):
 with open(n+'.csv','w',newline='') as f:
  w=csv.writer(f);w.writerow(head.split());w.writerows(rows)
save('rows','id model workflow domain arm cap target policy reads_shared candidates action gold allow correct',out)
groups=collections.defaultdict(list)
for x in out:groups[x[4],x[5],x[7]].append(x)
boot=np.random.default_rng(281).integers(80,size=(20000,80))
summary=[];paired={}
for (a,b,z),g in sorted(groups.items()):
 s=np.zeros((80,2,2),int)
 cells=[0]*4
 for x in g:
  ok,c=x[-2:];cells[2*c+ok]+=1
  s[x[2],int(x[1].startswith('Q')),x[6]-6]=ok*c
 paired[a,b,z]=s
 summary.append([a,b,z,*cells,int(s.all(2).sum()),sum(x[8] for x in g if x[6]==6 and x[1].startswith('Q'))])
save('summary','arm cap policy blocked_wrong allowed_wrong blocked_correct allowed_correct both_correct reads_per_80',summary)
diff=[]
for a in ['none','dirty','recover']:
 for b in range(7):
  for z in ['unique','raw','each']:
   x=paired[a,b,'effect'];y=paired[a,b,z]
   delta=(x-y).sum((1,2))
   diff.append([a,b,z,delta.sum(),(delta>0).sum(),*(np.percentile(delta[boot].mean(1)*25,[2.5,97.5])),int(x.all(2).sum()-y.all(2).sum())])
save('differences','arm cap control gains workflows low_pp high_pp both_gain',diff)
print([x for x in summary if x[0]=='recover' and x[1]==6])
print([x[:5] for x in diff if x[0]=='none' and x[2]=='raw'])
