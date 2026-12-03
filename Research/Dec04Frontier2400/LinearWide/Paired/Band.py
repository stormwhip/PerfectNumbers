"""Complete order windows beyond the inherited one-million multiplier endpoint."""
import argparse
import json
import sys
from concurrent.futures import ProcessPoolExecutor
from functools import partial
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from Projected537Million import Q, domain
from LowerShort import FLOOR, need, preconditions
from OrderProof import check


def baseline():
    m, live, done = domain()
    old = json.loads((HERE.parent / 'Projected537-1000000.json').read_bytes())
    need((old['Q'], old['minimum'], old['maximum']) == (str(Q), 650001, 1000000), 'old band')
    need([tuple(r['ij']) for r in old['rows']] == done and all(
        r['status'] == 'excluded' and r['kmax'] == Q // (2*m[t])
        for t, r in zip(done, old['rows'], strict=True)), 'old scope')
    live = live - set(done)
    need(len(live) == 22193, 'wrong baseline')
    return m, live


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--through', type=int, required=True)
    p.add_argument('--after', type=int, default=1000000)
    p.add_argument('--workers', type=int, default=2)
    p.add_argument('--cpp-prefilter',type=Path)
    p.add_argument('--record',action='store_true')
    a = p.parse_args(); need(__debug__ and 1000000 < a.through <= 16000000, 'invalid invocation')
    preconditions(Q); m, live = baseline()
    need(1000000 <= a.after < a.through, 'invalid lower endpoint')
    covered = set()
    while_done = 1000000
    while while_done < a.after:
        options=[]
        for parent in HERE.glob('Band*.json'):
            d=json.loads(parent.read_bytes())
            if d.get('after',1000000)==while_done and while_done < d['through'] <= a.after:
                options.append(d)
        need(len(options)==1, 'nonunique or missing predecessor band')
        d=options[0]; keys=sorted(t for t in live if 2*m[t]-1 >= FLOOR and while_done < Q//(2*m[t]) <= d['through'])
        need([tuple(r['ij']) for r in d['rows']]==keys and not set(keys)&covered and
             all(r['kmax']==Q//(2*m[t]) and r['status']=='excluded' for t,r in zip(keys,d['rows'],strict=True)), 'wrong predecessor packet')
        covered.update(keys);while_done=d['through']
    live -= covered
    todo = sorted(t for t in live if 2*m[t]-1 >= FLOOR and a.after < Q//(2*m[t]) <= a.through)
    need(todo and all(1000000 < Q//(2*m[t]) for t in todo), 'unexpected baseline overlap')
    path = HERE / f'Band{a.through}.json'
    fn = partial(check, Q=Q, binary=str(a.cpp_prefilter.resolve(strict=True)) if a.cpp_prefilter else None)
    with ProcessPoolExecutor(a.workers) as pool:
        rows = list(pool.map(fn, todo))
    out = dict(before=len(live), remaining=len(live)-len(rows), through=a.through, rows=rows)
    if a.after != 1000000:
        out['after']=a.after
    if a.record:
        with path.open('x', encoding='ascii', newline='\n') as f:
            json.dump(out, f, indent=2); f.write('\n')
    else:
        need(out == json.loads(path.read_bytes()), 'cold arithmetic differs')
    print('PASS',len(live),len(rows),out['remaining'],sum(r['fermat_survivors'] for r in rows))

if __name__ == '__main__':
    main()
