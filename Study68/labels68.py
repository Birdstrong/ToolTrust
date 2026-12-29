from pathlib import Path
import sys,json,subprocess
root=Path(__file__).resolve().parent
sys.path.insert(0,str(root.parent/'Study67'))
from design import task,N,save
def inputs():
 for i in range(N):
    t=task(i);a=t['projects'];s=a[t['p']]
    for mode,q,labels in [('same',s,a),('case',s.upper(),a),('separator',s.replace('-',' '),a),('collision',s.lower(),a+[s.replace('-',' ')])]:
        yield dict(i=i,mode=mode,q=q,labels=labels)
def probe(directory,ver):
 sys.path.insert(0,str(directory))
 import rapidfuzz
 from rapidfuzz import process,utils,fuzz
 assert rapidfuzz.__version__==ver
 def matches(r,kw):
    return [j for _,score,j in process.extract(r['q'],r['labels'],scorer=fuzz.ratio,limit=None,score_cutoff=100,**kw)]
 print(json.dumps([dict(r,default=matches(r,{}),explicit=matches(r,dict(processor=utils.default_process))) for r in inputs()]))
if __name__=='__main__':
 if len(sys.argv)>2:probe(sys.argv[1],sys.argv[2])
 else:
    d=Path(sys.argv[1])
    save(d/'labels.json',{ver:json.loads(subprocess.check_output([sys.executable,'-B',__file__,str(d/folder),ver])) for folder,ver in [('rf2','2.13.7'),('rf3','3.0.0')]})
