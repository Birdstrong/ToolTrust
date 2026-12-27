from pathlib import Path
import collections,json,hashlib,math
from pip._vendor.packaging.specifiers import SpecifierSet as Ref
assert hashlib.sha256(Path('vectors.json').read_bytes()).hexdigest()=='1bd4a39338d857b019a1b3f4271ed29586b85e00ec61146e13d4b6f9b1caba11'
plans=json.loads(Path('vectors.json').read_bytes())
for z in plans:
 z['raw']=list(map(tuple,z['raw']))
 z['gold']=[int(all(r[int(n[1:])]!=None and Ref(s).contains(r[int(n[1:])]) for n,s in z['req'])) for r in z['raw']]
stats=collections.Counter(z['cat'] for z in plans)
