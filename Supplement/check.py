from pathlib import Path
import sys,subprocess,platform,numpy,packaging
print(platform.python_version(),numpy.__version__,packaging.__version__)
for key,names in dict(transfer='audit21 isolation sensitivity',library='reproduce',agent_replay='replay diagnose',online_gate='analyze fixed').items():
 for name in names.split():
  print(key,name,flush=True)
  subprocess.run([sys.executable,'-X','utf8',name+'.py'],cwd=Path(__file__).parent/key,check=True)

subprocess.run([sys.executable,'-X','utf8',str(Path(__file__).resolve().parent/'revision.py')],check=True)
