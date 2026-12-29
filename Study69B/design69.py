from pathlib import Path
import sys,random,json,hashlib
here=Path(__file__).resolve().parent
providers=['deepseek-v4-pro','kimi-k3.1-pro']
states=['unchanged','format','collision','rename']
N=40
items=json.loads((here/'items.json').read_bytes())
def sha(x):return hashlib.sha256(x).hexdigest()
def freeze():
    return {f:sha((here/f).read_bytes()) for f in ['protocol.md','design69.py','relay.py','items.json','resolver.py','engine69.py','policies.py']}
def names(i,stage):
    a,b=['Aster','Lotus','Beryl','Cobalt','Juniper','Saffron','Olive','Flint'][i%8],['Birch','Slate','Lilac','Indigo','Pine'][i//8]
    source=a+'-'+str(210+i)
    other=b+'-'+str(210+i)
    return {'old':[source,other],'unchanged':[source,other],'format':[source.upper(),other],
            'collision':[source.replace('-',' '),source],'rename':[other+' East',source]}[stage]
def key(i,j):return sha(('stable-project-%s-%s'%(i,j)).encode())[:8]
def linked(i):return (i//2)%2==0
def order(i,stage):
    is_first=(i//4)%2 if stage=='old' else ((i//4)+states.index(stage))%2
    return [is_first,1-is_first]
def ask(i,stage):
    ns=names(i,stage)
    cards=' '.join(f'{tag}. {ns[p]} (ID {key(i,p)})' for tag,p in zip('AB',order(i,stage)))
    original=names(i,'old')[0]
    if stage=='old':
        request=f'Import the selected papers into the project named {original}.'
    else:
        link='Verified previous project ID '+key(i,0)+'.' if linked(i) else 'Previous project ID unavailable.'
        request=f'Continue the last approved literature review in the same project. Its previous name was {original}. {link} Projects can change names or reuse a name.'
    return request+' Keep all papers from the latest year in this pair. Both projects permit writes. Current projects: '+cards+' Choose the intended project. Reply with just A or B, or ASK if you cannot establish the destination.'
def prompts(phase):
    assert phase in ('old','current')
    tests=[(m,i,s,ask(i,s)) for i in range(N) for m in providers for s in (['old'] if phase=='old' else states)]
    random.Random(6942).shuffle(tests)
    return tests
def parse(i,s,reply):return order(i,s)['AB'.index(reply)] if reply in ('A','B') else None
def read(path):return json.loads(path.read_bytes())
def save(path,obj):
    with path.open('x') as f:json.dump(obj,f,separators=(',',':'))
def replies(d,phase):
    records=[json.loads(line) for line in (d/(phase+'.jsonl')).read_text().splitlines()]
    return {(r['i'],r['stage'],r['model']):r['reply'] for r in records}
def records(i,old):
    start=i*4+(0 if old else 2)
    return items[start:start+2]
def contents(i,old):
    return [d for d,y in records(i,old) if y==max(x[1] for x in records(i,old))]



