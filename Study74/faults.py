"""Controlled sensitivity only: one missing record or arithmetic error per nonempty scoped request."""
from score import *
def faults():
    data,mem,calls=inputs()
    out=[]
    for i,r in enumerate(data):
        for t in range(3):
            _,sub,cut,_=setup('git',i,r,t,mem[i])
            for j,ids in enumerate(sub):
                if not ids:continue
                q=oldpos(i)^int((j+t)%3==2)
                # Keep the evaluation sample and destination independent of planner performance.
                expected=[k for k in ids if r['rows'][k][-1]>=cut]
                p=random.Random(74019+i*9+t*3+j).choice(ids)
                for f in ('intact','omission','changed'):
                    source={k:r['rows'][k][-1] for k in ids}
                    if f=='omission':del source[p]
                    if f=='changed':source[p]=max(0,source[p]-10)
                    bad=[k for k in source if source[k]>=cut]!=expected
                    # Independent view of the stored snapshot, not an external provider.
                    for policy in ('none','membership','same_source','snapshot'):
                        ok=policy=='none' or (policy=='membership' and list(source)==ids) or (policy=='same_source' and source==dict(source)) or (policy=='snapshot' and source=={k:r['rows'][k][-1] for k in ids})
                        out.append(dict(i=i,t=t,j=j,fault=f,policy=policy,held=int(not ok),wrong=int(ok and bad),correct=int(ok and not bad),extra_rows=len(ids) if policy=='snapshot' else len(source) if policy=='same_source' else 0))
    with open('faults.csv','w',newline='') as h:
        w=csv.DictWriter(h,fieldnames=out[0]);w.writeheader();w.writerows(out)
if __name__=='__main__':faults()
