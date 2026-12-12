"""Compare selection policies on the published Figure 4 workload offline."""
import csv
import json
import os
import runpy
import sys
import tempfile

from fractions import Fraction
from pathlib import Path

root = Path(__file__).resolve().parent
out = Path(os.environ.get('SATO_OUTPUT', root / 'results'))
out.mkdir(parents=True, exist_ok=True)
with tempfile.TemporaryDirectory() as temp:
    os.environ['SATO_OUTPUT'] = temp
    sys.argv = [str(root/'run.py'), 'deepseek-chat', '--replay']
    host = runpy.run_path(sys.argv[0])
menu, minutes = host['menu'], host['minutes']
labor = {i: minutes(s, 'labor_min') for i, s in menu.items()}
weekly = sum(minutes(k, 'labor_min')*v for k,v in zip('ABC',(3,1,7)))
target = weekly / 5
children = {}

def enumerate_weeks(prefix, left, tails, split):
    if len(prefix) == 5:
        return left == (0,0,0) and tails == 0 and split
    options = []
    for i,s in menu.items():
        rest = tuple(x-y for x,y in zip(left,(s.count('A'),s.count('B'),s.count('C')+s.count('H'))))
        if min(rest)<0 or s.count('T')!=tails:
            continue
        if enumerate_weeks(prefix+(i,),rest,s.count('H'),split or 'H' in s):
            options.append(i)
    if options:
        children[prefix] = options
    return bool(options)

assert enumerate_weeks((), (3,1,7), 0, False)
def metrics(path):
    host['validate'](list(path))
    loads=[labor[i] for i in path]
    return sum(menu[i].count('H') for i in path),max(loads),sum(abs(x-target) for x in loads)/5

def select(key):
    path=()
    while path in children:
        path += (min(children[path],key=key),)
    return path

records=[]
def save(name,path):
    splits,peak,mad=metrics(path)
    records.append([name,' '.join(map(str,path)),splits,peak,mad])
save('First offered',select(lambda i:i))
save('Fewest new splits then closest to weekly mean',select(lambda i:(menu[i].count('H'),abs(labor[i]-target),i)))
dec=json.loads((root/'decisions.json').read_text())
with (root/'selections.csv').open(encoding='utf-8-sig') as f:
    for r in csv.DictReader(f):
        path=dec[r['endpoint']]; k=int(r['shift'])-1
        opts=children[tuple(path[:k])]
        assert len(opts)==int(r['options']) and int(r['selected_id'])==path[k] and path[k] in opts
for name,path in dec.items():
    save(name,path)
def weighted(path=(),weight=Fraction(1)):
    if path not in children:
        yield path,weight
        return
    opts=children[path]
    for i in opts:
        yield from weighted(path+(i,),weight/len(opts))
leaves=list(weighted())
assert sum(w for _,w in leaves)==1
expect=[sum(float(w)*metrics(p)[j] for p,w in leaves) for j in range(3)]
records.append(['Uniform choice per shift (exact expectation)','',*expect])
with (out/'baseline_results.csv').open('w',newline='',encoding='utf-8-sig') as f:
    w=csv.writer(f);w.writerow(['policy','pattern_ids','overnight_splits','peak_daily_labor_min','mean_abs_deviation_from_452_min']);w.writerows(records)
print(len(leaves),records)
