from pathlib import Path
import json,os,hashlib,subprocess,shutil,sys,tempfile,urllib.request
base=Path(__file__).resolve().parent
sources=json.loads((base/'sources.json').read_bytes())
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
with tempfile.TemporaryDirectory() as t:
 t=Path(t)
 for n in ['run.cjs','old.json','sources.json','stats.py']:shutil.copy(base/n,t/n)
 for repo,tag,url,name,h in sources:
  if not name:continue
  if sys.argv[1]=='--download':
   assert url.startswith('https://')
   import base64
   assert Path(name).name==name
   for source in [url, f'https://raw.githubusercontent.com/{repo}/{tag}/package-lock.json', f'https://cdn.jsdelivr.net/gh/{repo}@{tag}/package-lock.json']:
    try:
     raw=urllib.request.urlopen(source,timeout=40).read()
     item=json.loads(raw)
     if 'content' in item and item.get('encoding')=='base64':raw=base64.b64decode(item['content'])
     if hashlib.sha256(raw).hexdigest()==h:
      (t/name).write_bytes(raw)
      break
    except (OSError,ValueError):continue
   else:raise RuntimeError('Missing or changed source: '+name)
  else:shutil.copy(Path(sys.argv[1])/name,t/name)
  assert sha(t/name)==h,name
 subprocess.run(['node','run.cjs'],cwd=t,check=True)
 subprocess.run([sys.executable,'stats.py'],cwd=t,check=True)
 for n in ['plans.json','cases.json','summary.json']:
  assert json.loads((t/n).read_bytes())==json.loads((base/n).read_bytes()),n
 print('12 lockfiles, plans, cases and summary matched')
