from common import *
async def ui():
 meta=json.loads(P('crossref.json').read_text())
 ids=sorted(meta);random.Random(411).shuffle(ids)
 k=ids[150]
 title,year,journal=meta[k]
 c,api,y=await account(prefix,2019,['Saved review',2024])
 plan={'batch':[k],'include':[k],'resolution':'A'}
 item=await api('approvals/requests',dict(run_id=prefix,capability_id='library.import',proposed_action=plan))
 async with async_playwright() as w:
  b=await w.chromium.launch(channel='msedge',headless=True)
  page=await b.new_page(viewport={'width':1560,'height':980})
  await page.goto(baseurl+'/login')
  await page.locator('input:visible').nth(0).fill(prefix+'@example.org')
  await page.locator('input:visible').nth(1).fill(pwd)
  async with page.expect_response('**/api/auth/login') as response:
   await page.locator('.submit-btn:visible').first.click()
  assert (await response.value).status==200
  await page.wait_for_url('**/dashboard')
  await page.goto(baseurl+'/papers')
  await page.get_by_text('Saved review',exact=False).first.wait_for(timeout=12000)
  assert not await page.get_by_text(title[:30],exact=False).count()
  print('before: login and saved paper visible, target absent',flush=True)
  decision=await api('approvals/'+item['id']+'/decision',dict(decision='approve',reason='controlled UI check'))
  assert decision['status']=='APPROVED' and decision['proposed_action']==plan
  await api('literature/items',dict(title=title,publication_year=year,publication_title=journal,identifiers=[dict(scheme='doi',value=k)]))
  await page.reload()
  await page.get_by_text(title[:30],exact=False).first.wait_for(timeout=12000)
  await page.wait_for_timeout(1200)
  await page.screenshot(path='library.png')
  print('after: approved paper visible',k,flush=True)
  await b.close()
 await c.aclose();await engine.dispose()
asyncio.run(ui())
