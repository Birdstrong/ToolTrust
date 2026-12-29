"""Recompute printed row counts from verified session and receipt records."""
import csv
from spec70 import *
folder=root.parent/'output'
def load(f):
    with (folder/f).open() as s:return list(csv.DictReader(s))
def emit(f,records):
    with (folder/'70'/f).open('w',newline='') as s:
        w=csv.DictWriter(s,fieldnames=list(records[0]))
        w.writeheader()
        w.writerows(records)
sess=load('67/sessions.csv')
trials=load('68/outcomes.csv')
rows=[]
for t in sess:
    if t['mode']!='primary' or t['arm'] not in ('replay','field','full'):continue
    rows.append(dict(policy=t['arm'],source='primary',safe=int(t['safe']),wrong=int(t['wrong']),held=60-int(t['safe'])-int(t['wrong']),pages=t['reads'],lookups=t['source']))
for t in trials:
    if t['event'] in ('online','offline'):
        rows.append(dict(policy=t['arm'],source=t['event'],safe=int(t['safe']),wrong=int(t['wrong']),held=int(t['held']),pages=t['pages'],lookups=t['queries']))
assert all(x['safe']+x['wrong']+x['held']==60 for x in rows)
emit('upgrade.csv',rows)
gates=[]
for t in trials:
    if t['event']!='targets':continue
    x=[int(t[k]) for k in ('safe','wrong','unsupported','held')]
    assert sum(x)==60
    gates.append(dict(mode=t['mode'],gate=t['gate'],safe=x[0],wrong=x[1],unsupported=x[2],held=x[3]))
emit('gates.csv',gates)
collision=[]
for r in load('69B/writes.csv'):
    if r['stage']=='collision' and r['version']=='3.0.0' and r['revoked']=='0':
        assert sum(int(r[k]) for k in ('safe','wrong','held'))==(40 if r['link']=='all' else 20)
        collision.append(r)
assert len(collision)==18
emit('collision.csv',collision)
for x in load('70/summary.csv'):
    assert sum(int(x[k]) for k in ('safe','wrong','unsupported','held'))==20
print('Study70 tables PASS')
