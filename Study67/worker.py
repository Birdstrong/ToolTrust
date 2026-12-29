import sys,json
sys.path.insert(0,sys.argv[1])
import pandas as pd
assert pd.__version__==sys.argv[2]
out=[]
for bands,mode in json.load(sys.stdin):
 df=pd.DataFrame(dict(band=pd.Categorical(bands,categories=[2020,2022,2024])))
 report=df.groupby('band',**({} if mode=='D' else {'observed':mode=='O'})).size()
 out.append({str(k):int(v) for k,v in report.items()})
print(json.dumps([pd.__version__,out]))
