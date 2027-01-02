"""Check all panels from CSV, using Python's standard library. No network or API keys."""
import csv
from collections import Counter
from pathlib import Path
if not __debug__:
    raise SystemExit('Enable Python assertions (omit -O).')
def rows(name):
    with (Path(__file__).resolve().parent/'data'/f'{name}.csv').open(encoding='utf-8-sig',newline='') as f:
        return list(csv.DictReader(f))
reuse=rows('reuse')
assert len(reuse)==len({(r['event'],r['arm']) for r in reuse})==28
for arm,exact,fetch in [('lookup',508,1152),('whole',680,768),('minimal',852,384),('tooltrust',852,384)]:
    part=[r for r in reuse if r['arm']==arm]
    assert len(part)==7 and all(int(r['n'])==int(r['exact'])+int(r['deferred'])==192 and int(r['wrong'])==0 for r in part)
    assert sum(int(r['exact']) for r in part)==exact
    assert sum(int(r['fetch']) for r in part)==fetch
    assert int(next(r['exact'] for r in part if r['event']=='binding_offline'))==(172 if arm in ('tooltrust','minimal') else 0)
print('Fig 3   7 x 192 decisions per method. Correct: 508, 680, 852, 852.')
for tag,num,g,ms,tt in [('dev',261,111,130,138),('fresh',360,180,220,228)]:
    cells={int(r['budget']):r for r in rows('budget') if r['set']==tag}
    assert sorted(cells)==list(range(25))
    for k in ('greedy','multi_start','dualorder','leaf','cover','fast'):
        a=[int(cells[i][k]) for i in range(25)]
        assert a==sorted(a) and a[0]==0 and a[-1]==num
    for r in cells.values():
        assert int(r['n'])==num and r['leaf']==r['cover']==r['fast']
    assert [int(cells[16][k]) for k in ('greedy','multi_start','fast')]==[g,ms,tt]
    print('Fig 4  ',tag,'at budget 16, greedy / multi-start / exact',g,ms,tt)
for name,n,c0,w0,c1,w1,groups in [
        ('PaperMind',288,134,68,172,87,{'Qwen':(9,5),'Gemma':(19,2),'Llama':(10,12)}),
        ('sqlite-utils',624,251,124,317,166,{'stable':(15,21),'renamed':(15,21),'switch':(36,0)})]:
    p=[r for r in rows('paired_proposals') if r['system']==name]
    assert len(p)==len({(r['unit'],r['slot']) for r in p})==n
    assert all(r['before']=='held' or r['before']==r['after'] for r in p)
    for k,c,w in [('before',c0,w0),('after',c1,w1)]:
        assert Counter(r[k] for r in p)=={'correct':c,'wrong':w,'held':n-c-w}
        print(f'Fig 5   {name} {k}: {w} wrong, {100*w/(c+w):.1f}% per write, {100*w/n:.1f}% per request')
    for slot,counts in groups.items():
        v=Counter(r['after'] for r in p if r['before']=='held' and r['slot']==slot)
        assert (v['correct'],v['wrong'])==counts
    gate=next(r for r in rows('destination') if r['system']==name)
    assert [int(gate[k]) for k in ('n','correct','wrong','held')]==[n,c1,0,n-c1]
for arm,expected in [('feasible',[1289,518]),('early',[1440,576])]:
    assert [sum(int(r['ask']) for r in rows('confirmation') if r['arm']==arm and int(r['adverse'])==v) for v in (0,288)]==expected
print('Confirmation counts 1289+518=1807 and 1440+576=2016. All checks passed.')
