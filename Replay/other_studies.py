"""Aggregate derived records. No model queries or external services."""
from pathlib import Path
from collections import Counter
import csv

ROOT = Path(__file__).resolve().parent


def records(name):
    with (ROOT / (name + '.csv')).open() as f:
        return list(csv.DictReader(f))


retail = records('retail')
for arm in ['raw', 'adapter', 'rebind', 'source_bind']:
    print(arm, Counter(r['outcome'] for r in retail if r['arm'] == arm))

cases = records('compatibility')
for rule in ['unique', 'raw', 'C2']:
    print(rule, Counter('defer' if not x[rule] else
                        'correct' if x[rule] == x['truth'] else 'wrong'
                        for x in cases))

writes = records('commit')
for arm in ['initial', 'reread', 'version', 'fields']:
    rows = [x for x in writes if x['arm'] == arm]
    print(arm, {k: sum(int(x[k]) for x in rows)
                for k in ('valid', 'exact', 'wrong', 'miss')},
          Counter(x['event'] for x in rows if int(x['wrong'])))

