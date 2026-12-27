import os,sys,asyncio,secrets,json,random,time,httpx,re
from pathlib import Path as P
sys.path.insert(0,str(P('../PaperMindLab/backend').resolve()))
from app.core.security import hash_password
from app.database.mysql import engine
from sqlalchemy.ext.asyncio import async_sessionmaker
from sqlalchemy import text,select
from app.models.user import User
from app.models.research_project import ResearchProject
from app.models.research_run import ResearchRun,ResearchRunEvent
from app.models.approval import ApprovalRequest
from app.services.memory_vault_service import create_rule
from app.services.literature_acquisition_service import record_matches_filters,LiteratureAcquisitionCreate
from playwright.async_api import async_playwright
import redis.asyncio as redis
db=async_sessionmaker(engine,expire_on_commit=False)
baseurl='http://127.0.0.1:18302'
pwd=secrets.token_urlsafe(18)+'T3'
ph=hash_password(pwd)
prefix=secrets.token_hex(4)
async def account(uid,y,old,ui=False):
 email=uid+'@example.org'
 async with db() as s:
  s.add(User(id=uid,email=email,username=uid,hashed_password=ph))
  await s.flush()
  s.add(ResearchProject(id=uid,user_id=uid,title='Screening'));await s.flush()
  s.add(ResearchRun(id=uid,user_id=uid,project_id=uid));await s.flush()
  await create_rule(s,user_id=uid,scope_type='USER',scope_id=None,category='research',name='Screen',rule_json={'min_year':y,'then':{'actions':[{'type':'suggest_review'}]}},priority=1,status='ACTIVE',requires_confirmation=False,confirm_activation=True)
  await s.commit()
 if ui:
  async with async_playwright() as w:
   b=await w.chromium.launch(channel='msedge',headless=True)
   page=await b.new_page()
   await page.goto(baseurl+'/login')
   await page.locator('input:visible').nth(0).fill(email)
   await page.locator('input:visible').nth(1).fill(pwd)
   async with page.expect_response('**/api/auth/login') as res:
    await page.locator('.submit-btn:visible').first.click()
   print('UI login',(await res.value).status,flush=True)
   await page.wait_for_timeout(1400)
   print('UI location',page.url.split('?')[0],flush=True)
   await page.screenshot(path='ui.png')
   await b.close()
 c=httpx.AsyncClient(base_url=baseurl+'/api/',timeout=25,trust_env=False)
 async def api(path,data=None):
  r=await (c.get(path) if data is None else c.post(path,json=data))
  if r.status_code>=400:raise RuntimeError(path,r.status_code,r.text[:160] if 'auth' not in path else '')
  return r.json()
 auth=await api('auth/login',dict(email=email,password=pwd))
 c.headers['Authorization']='Bearer '+auth['access_token']
 rule=(await api('memory/v2/rules?status=ACTIVE'))['items'][0]['rule_json']
 assert rule['min_year']==y
 await api('literature/items',dict(title=old[0],publication_year=old[1]))
 return c,api,rule['min_year']
async def smoke():
 c,api,y=await account(prefix,2022,['History',2023],True)
 print('history',y,flush=True)
 item=await api('approvals/requests',dict(run_id=prefix,capability_id='library.import',proposed_action={'batch':['demo']}))
 print((await api('approvals/'+item['id']+'/decision',dict(decision='approve')))['status'])
 await c.aclose();await engine.dispose()
if __name__=='__main__':asyncio.run(smoke())
