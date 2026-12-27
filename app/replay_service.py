# Run in a separate lab Python environment with the PaperMind source checked out.
import sys, shutil, subprocess, os, json
from pathlib import Path
root=Path(__file__).resolve().parent
dest=Path(sys.argv[1]).resolve()
dest.mkdir(parents=True,exist_ok=False)
data=root.parent/'Study56'
assert (Path(os.environ['PAPERMIND_BACKEND'])/'app').is_dir()
for f in ['history.py','execute.py','adapter.py']:
    shutil.copyfile(root/f,dest/f)
for f in ['tasks.json','decision.py','classes.json']:
    shutil.copyfile(data/f,dest/f)
if len(sys.argv)>2: shutil.copyfile(sys.argv[2],dest/'classes.json')
for command in [['history.py','save'],['history.py','load'],['execute.py']]:
    subprocess.run([sys.executable,'-B',*command],cwd=dest,check=True)
assert json.loads((dest/'cards.json').read_bytes())==json.loads((data/'cards.json').read_bytes())
if len(sys.argv)==2:subprocess.run([sys.executable,'-B','check.py',str(dest/'runs')],cwd=data,check=True)
