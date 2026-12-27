# Convert a new local run to strict classes. Does not overwrite archived outputs.
from pathlib import Path
import json,re
out={}
for m in ('Qwen','Gemma','Llama'):
    records=[json.loads(r) for r in Path(m+'.jsonl').read_bytes().splitlines()]
    assert sorted(r['id'] for r in records)==list(range(960))
    out[m]=[z if re.fullmatch('[12][AB]{2}',z) else '-' for z in [r['response'].strip() for r in sorted(records,key=lambda r:r['id'])]]
with open('new-classes.json','x') as f:json.dump(out,f)
