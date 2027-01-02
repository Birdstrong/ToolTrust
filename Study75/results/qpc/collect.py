"""Run on the machine with the pinned mirrors. No checkout."""
from pathlib import Path as P
import json,sys,subprocess as sp,hashlib
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads(p.read_bytes())
def save(p,obj):
    with P(p).open('x') as f:json.dump(obj,f,separators=(',',':'))
if __name__=='__main__':
    src=P(__file__).resolve().parent
    root=P(sys.argv[1])
    inputs=[root/'Delivery/ToolTrust73/Study71/input.json',root/'Run74/git.json']
    archives=sum([load(p) for p in inputs],[])
    save('design.json',{p.name:sha(p.read_bytes()) for p in [*inputs,src/'protocol.md',src/'collect.py']})
    results={}
    for n in sorted({r['repo'] for r in archives}):
        hashes=[h for r in archives if r['repo']==n for h in r['commits']]
        raw=sp.check_output(['git','-C',str(root/'Run71/repos'/n),'log','--first-parent','--diff-merges=first-parent','--no-renames','--no-ext-diff','--no-textconv','--format=%x1e%H','--numstat','-z','-n','384',hashes[0],'--'])
        rows=[]
        for block in raw.split(b'\x1e')[1:]:
            files=[]
            for line in block[40:].strip(b'\0\n').split(b'\0'):
                if not line:continue
                a,b,path=line.split(b'\t',2)
                if path.endswith(b'.py') and a!=b'-':
                    files.append([sha(path)[:16],int(a)+int(b)])
            rows.append([block[:40].decode(),files])
        assert len(hashes)==384 and hashes==[x[0] for x in rows]
        results[n]=rows[::-1]
    assert len(results)==13
    save('history.json',results)
    print('Pinned commits verified',sum(map(len,results.values())))

