from datetime import datetime,timezone
from zoneinfo import ZoneInfo
import hashlib,io,json,zipfile,urllib.request as u,csv
from pathlib import Path as P
versions=['2022.1','2023.3','2025.2','2026.6']
def fetch(v):
 p=P('tz'+v+'.whl')
 import subprocess,sys
 if not p.exists():
  subprocess.run([sys.executable,'-m','pip','download','--no-deps','tzdata=='+v],check=True)
  p.write_bytes(next(P('.').glob('tzdata-'+v+'-*.whl')).read_bytes())
 print(v,hashlib.sha256(p.read_bytes()).hexdigest(),flush=True)
 return zipfile.ZipFile(p)
zs=[fetch(v) for v in versions]
zones=sorted(set.intersection(*(set(z.read('tzdata/zones').decode().split()) for z in zs))-set(['Asia/Almaty','America/Mexico_City','Asia/Beirut','Africa/Cairo','Europe/London','America/New_York','America/Asuncion','Asia/Tokyo']))
with open('upgrade.csv','w',newline='') as out:
 w=csv.writer(out);w.writerow(['zone','month','utc','v1','v2','v3','active','hold','oldwrong','jointwrong','guardreads','guardwrong'])
 for name in zones:
  clocks=[ZoneInfo.from_file(io.BytesIO(z.read('tzdata/zoneinfo/'+name))) for z in zs]
  for month in [1,4,7,10]:
   for hour in range(24):
    dt=datetime(2026,month,15,hour,tzinfo=timezone.utc)
    h=[dt.astimezone(z).hour for z in clocks]
    a=[int(9<=v<17) for v in h]
    hold=int(len(set(a[:3]))>1)
    w.writerow([name,month,hour,*h,hold,int(a[2]!=a[3]),int(not hold and a[2]!=a[3]),1,int((9<=h[3]<17)!=bool(a[3]))])
print(len(zones))
