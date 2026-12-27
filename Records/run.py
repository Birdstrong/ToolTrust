from common import *
from app.services.research_event_bus import research_event_channel
meta=json.loads(P('crossref.json').read_text())
ids=sorted(meta);random.Random(411).shuffle(ids)
used=set(ids[:96])
for i in range(48):
 used.add(next(k for k in ids[96+i:] if meta[k][1]>=[2020,2022,2024][i%3]))
assert not used.intersection(ids[176:])
arms=['proposal','fixed','verify','repair','bounds','full','direct']
async def one(client,r,model,i,y,pair,codes,opt,a,arm,event):
 uid=prefix+model+str(i)+arm
 old=next(meta[k] for k in ids[150:176] if meta[k][1]>=y)
 c,api,y=await account(uid,y,old)
 start=time.monotonic()
 valid=bool(re.fullmatch('[AB]{2}',a))
 reads=0
 filt=LiteratureAcquisitionCreate(year_from=y)
 def label(v):return codes[0] if record_matches_filters({'year':v,'title':'Article'},filt) else codes[1]
 mat=[list(v) for v in opt]
 if arm=='proposal':z=a if valid else ''
 else:
  if arm=='full':mat=[[meta[k][1]] for k in pair];reads=2
  q=[j for j,v in enumerate(mat) if len(set(map(label,v)))>1]
  if arm=='bounds':q=[j for j,v in enumerate(mat) if min(v)<y<=max(v)]
  if q:
   j=0 if arm=='fixed' else q[0];mat[j]=[meta[pair[j]][1]];reads+=1
  g={label(v)+label(w) for v in mat[0] for w in mat[1]}
  z=next(iter(g)) if len(g)==1 else ''
  if (arm=='verify' and z!=a) or (arm!='direct' and not valid) or a.startswith('ASK'):z=''
 plan=dict(batch=pair,include=[k for k,x in zip(pair,z) if x==codes[0]],resolution=z)
 channel=research_event_channel(uid)
 async with r.pubsub() as bus:
  await bus.subscribe(channel)
  assert (await bus.get_message(timeout=5))['type']=='subscribe'
  item=await api('approvals/requests',dict(run_id=uid,capability_id='library.import',proposed_action=plan))
  rid=item['id']
  if z and event!='pending':item=await api('approvals/'+rid+'/decision',dict(decision=event,reason='controlled workflow'))
  expected=['approval_requested']+(['approval_decided'] if z and event!='pending' else [])
  stream=[]
  for _ in expected:
   msg=await bus.get_message(timeout=3)
   if msg:stream.append(json.loads(msg['data']))
 async with db() as s:
  row=await s.get(ApprovalRequest,rid)
  ok=bool(z and row.status=='APPROVED' and row.requester_id==uid and row.proposed_action==plan and not row.edited_action)
  assert row.status==item['status']
  events=(await s.execute(select(ResearchRunEvent).where(ResearchRunEvent.run_id==uid).order_by(ResearchRunEvent.sequence))).scalars().all()
  assert [e.event_type for e in events]==expected
 if ok:
  for k in plan['include']:
   t,v,journal=meta[k]
   await api('literature/items',dict(title=t,publication_year=v,publication_title=journal,identifiers=[dict(scheme='doi',value=k)]))
 async with db() as s:
  got=(await s.execute(text('select i.value,l.title,l.publication_year from literature_identifiers i join literature_items l on i.item_id=l.id join literature_audit_logs a on a.object_id=l.id and a.user_id=l.user_id where l.user_id=:id'),dict(id=uid))).all()
  count=await s.scalar(text('select count(*) from literature_items where user_id=:id'),dict(id=uid))
  assert len(got)+1==count
  assert all(meta[k][:2]==[t,v] for k,t,v in got)
 await c.aclose()
 return dict(model=model,i=i,y=y,pair=pair,arm=arm,event=event,a=a,z=z,reads=reads,status=item['status'],ok=ok,actual=sorted(x[0] for x in got),db=[e.id for e in events],redis=[e['event_id'] for e in stream],sec=time.monotonic()-start)
async def run():
 r=redis.Redis(port=16392,decode_responses=True)
 data=list(map(json.loads,open('proposals.jsonl')))
 assert len(data)==64
 with open('events.jsonl','x') as out:
  for m,i,y,pair,codes,opt,a,*_ in data:
   assert pair==ids[176+2*i:178+2*i]
   event='approve' if i<24 else 'reject' if i<28 else 'pending'
   for arm in arms:
    x=await one(None,r,m,i,y,pair,codes,opt,a,arm,event)
    print(json.dumps(x),file=out,flush=True)
 await r.aclose();await engine.dispose()
asyncio.run(run())
