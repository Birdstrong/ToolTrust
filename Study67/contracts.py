"""Time each developer separately. Only score after the last submission."""
from design import *
import itertools,statistics
keys='DFO'
def fill(path):
 assert not path.exists()
 rows={}
 for version in ['2.2.3','3.0.0']:
    input('Press enter before reading the documentation for '+version)
    start=time.monotonic()
    print('One categorical grouper, groupby.size(). D omits observed, F passes False, O passes True.')
    print('A = all categories, S = seen only, ? = cannot determine.')
    print('Consult the official versioned DataFrame.groupby reference and use your local installation.')
    r={}
    for key in keys:
        while True:
            ans=input(key+' [A/S/?] ').strip().upper()
            if ans in {'A','S','?'}:break
        r[key]=ans
    rows[version]=dict(seconds=round(time.monotonic()-start,2),states=r)
 save(path,rows)
def score(paths):
 assert len(set(p.resolve() for p in paths))>=2
 results=[read(p) for p in paths]
 for ver,series in read(here/'probes.json').items():
    ref={k:'A' if len(series[0][k])==3 else 'S' for k in keys}
    for j,person in enumerate(results):
        answers=person[ver]['states']
        assert set(answers)==set(keys) and set(answers.values())<={'A','S','?'} and person[ver]['seconds']>0
        held=[k for k in keys if answers[k]=='?']
        invalid=[k for k in keys if answers[k]=='A' and ref[k]!='A']
        print(ver,j,'seconds',person[ver]['seconds'],'omission rate',len(held)/3,'conflicts',sum(answers[k] not in ('?',ref[k]) for k in keys),'false releases / 12',sum(r[k]!=r['F'] for k in invalid for r in series[1:]),'uncertain or incompatible / 3',sum(answers[k]!=ref[k] for k in keys))
    print('pairwise exact agreement',statistics.mean(a[ver]['states'][k]==b[ver]['states'][k] for k in keys for a,b in itertools.combinations(results,2)))
if __name__=='__main__':
 if sys.argv[1]=='collect':fill(P(sys.argv[2]))
 elif sys.argv[1]=='score':score(list(map(P,sys.argv[2:])))
 else:raise ValueError('collect or score')
