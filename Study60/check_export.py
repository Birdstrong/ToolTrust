"""Compare a fresh service run with the archived export, except for elapsed times."""
from pathlib import Path
import sys,json
def comparable(path):
    rows=json.loads(path.read_bytes())
    for row in rows:
        row.pop('us')
    return rows
if __name__=='__main__':
    a=comparable(Path(__file__).with_name('confirmation.json'))
    b=comparable(Path(sys.argv[1]))
    if a!=b or len(a)!=15552:
        raise SystemExit('Mismatch in archived and fresh service records')
    print('PASS',len(a),'trial records, excluding elapsed time')

