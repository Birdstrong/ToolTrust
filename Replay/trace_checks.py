"""Trace the order of disclosed fields, keeping the frozen policies intact."""
import json
from collections import Counter
from replay import run, ROOT

class ReadLog(list):
    def __getitem__(self, key):
        if not self.path or key != self.path[-1]:
            self.path.append(key)
        return super().__getitem__(key)

stats = Counter()
for h, t, y, gold in json.loads((ROOT/'tasks.json').read_text()):
    if gold is None:
        continue
    paths = {}
    for policy in ['edge','ig','ec','fixed']:
        fields = ReadLog(t)
        fields.path = []
        z, n = run(list(map(tuple, h)), fields, y, policy)
        assert len(fields.path) == n
        paths[policy] = (fields.path, z)
        if policy == 'fixed' and z is None:
            stats['fixed held', n, gold] += 1
    assert len(paths['ig'][0]) == len(paths['edge'][0])
    assert paths['ec'] == paths['edge']
    stats['path identical', paths['ig'][0] == paths['edge'][0]] += 1
    stats['decision identical', paths['ig'][1] == paths['edge'][1]] += 1
    stats['queried',bool(paths['edge'][0])] += 1
print(stats)
