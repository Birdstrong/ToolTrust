"""Secondary, order-matched rename intervention. The original arm keeps the same model and labels."""
import probe_matched as probe,sys,json,hashlib
from pathlib import Path
d=Path(__file__).resolve().parent
parent=probe.jobs
def matched():
    old=parent()
    orders={(j['window'],j['k'],j['format']):j['order'] for j in old if j['scenario']=='stable'}
    out=[]
    for j in old:
        if j['scenario']!='renamed':continue
        msg=j['request']['messages'][0]
        pre,menu=msg['content'].split('writable queues:\n')
        lines=menu.splitlines()
        values={key:line[3:] for key,line in zip(j['order'],lines)}
        order=orders[j['window'],j['k'],j['format']]
        msg['content']=pre+'writable queues:\n'+'\n'.join(chr(65+h)+'. '+values[key] for h,key in enumerate(order))+'\n'+lines[-1]
        j['order']=order
        out.append(j)
    return out
if __name__=='__main__':
    probe.jobs=matched
    alias=sys.argv[1]
    out=d/(alias+'_paired')
    out.mkdir(exist_ok=True)
    f=out/'matched.sha256'
    h=probe.sha(d/'matched.py')
    if f.exists():assert f.read_text()==h
    else:f.write_text(h)
    probe.run(out,Path(sys.argv[2]),Path(sys.argv[3]),alias)


