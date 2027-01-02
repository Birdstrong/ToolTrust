import shutil,sys,subprocess
from pathlib import Path
base=Path(__file__).resolve().parent
tools=Path(sys.argv[1]).resolve()
live=base/'live'
live.mkdir()
shutil.copytree(base/'trial81',live/'trial81')
for n in ('trial82','trial83'):
    (live/n).mkdir()
    names=['input.json','memory.json','old.sqlite','design.json','generation-lock.json']
    if n=='trial82':names+=['Qwen.jsonl','Gemma.jsonl','Qwen-probe.jsonl','Gemma-probe.jsonl','probe-lock.json']
    for f in names:shutil.copyfile(base/n/f,live/n/f)
for cmd,d in [('Study82/execute.py','trial82'),('Study82/execute_probe.py','trial82'),('Study83/bench.py','trial83')]:
    subprocess.run([sys.executable,'-B',str(base/cmd),str(live/d),str(tools)],cwd=base,check=True)

