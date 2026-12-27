import os,asyncio,sys,shutil
from pathlib import Path as P
import secrets,time,subprocess,pymysql,tempfile
async def boot(fn):
 data=P(tempfile.mkdtemp(dir=P.cwd()))
 exe=os.environ['TT_LAB_MYSQLD']
 args=[exe,'--no-defaults','--datadir='+str(data),'--bind-address=127.0.0.1','--port=33987','--mysqlx=OFF','--skip-log-bin','--secure-file-priv=NULL']
 subprocess.run(args+['--initialize-insecure'],check=True)
 key=secrets.token_hex(24)
 f=data/'once.sql';f.write_text("ALTER USER 'root'@'localhost' IDENTIFIED BY '"+key+"';\nCREATE DATABASE study CHARACTER SET utf8mb4;\n")
 proc=subprocess.Popen(args+['--init-file='+str(f)],creationflags=subprocess.CREATE_NO_WINDOW)
 conn=None
 try:
  for _ in range(70):
   if proc.poll()!=None:raise RuntimeError('mysql failed')
   try:conn=pymysql.connect(host='127.0.0.1',port=33987,user='root',password=key,database='study');break
   except pymysql.Error:time.sleep(.4)
  assert conn
  f.unlink()
  await fn(key)
 finally:
  f.unlink(missing_ok=True)
  if conn:conn.cursor().execute('shutdown')
  else:proc.terminate()
  proc.wait(timeout=30)
async def serve(key):
 root=P('../PaperMindLab').resolve()
 os.environ.update(DATABASE_URL='mysql+aiomysql://root:'+key+'@127.0.0.1:33987/study?charset=utf8mb4',DATABASE_URL_SYNC='mysql+pymysql://root:'+key+'@127.0.0.1:33987/study',MYSQL_USER='root',MYSQL_PASSWORD=key,MYSQL_DB='study',MYSQL_PORT='33987',REDIS_URL='redis://127.0.0.1:16392/0',REDIS_PORT='16392',REDIS_HOST='127.0.0.1',SECRET_KEY=secrets.token_hex(32),JWT_SECRET_KEY=secrets.token_hex(32),VITE_API_TARGET='http://127.0.0.1:18301',PYTHONUTF8='1')
 subprocess.run([sys.executable,'schema.py'],check=True)
 procs=[]
 try:
  for cmd,cwd in [([sys.executable,'-m','uvicorn','app.main:app','--port','18301','--host','127.0.0.1'],root/'backend'),(['node','node_modules/vite/bin/vite.js','preview','--host','127.0.0.1','--port','18302','--strictPort'],root/'frontend')]:
   procs.append(subprocess.Popen(cmd,cwd=cwd,creationflags=subprocess.CREATE_NO_WINDOW))
  import httpx
  for _ in range(150):
   try:
    if httpx.get('http://127.0.0.1:18302/api/auth/me',trust_env=False).status_code==401:break
   except httpx.HTTPError:pass
   time.sleep(1)
  else:raise RuntimeError('no HTTP')
  for program in ('run.py','verify.py','browser.py'):
   subprocess.run([sys.executable,program],check=True)
 finally:
  for p in procs:p.terminate();p.wait()
if __name__=='__main__':
 if os.environ.get('TT_ISOLATED_LAB')!='yes' or P('events.jsonl').exists():
    raise SystemExit('Requires an isolated fresh copy without archived events. See docs/SERVICES.md.')
 asyncio.run(boot(serve))
