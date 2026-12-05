"""Bounded compulsory-axis screening and witness-aware growth for (7,24):18."""
import argparse
import json
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
R3, R4 = (HERE.parent / n for n in ('Round3', 'Round4'))
sys.path.insert(0, str(R3))
from SevenSearch import B, C, Q, Trial, child_domain, read, store

P = 1459180622460730357595416187071631
INNER = 29248561845893519507641892801205393229578484934155779188075430508586205889021785570130332144874291976070878785028953476917513262131


def assess(steps, trial, best=None):
    s = C.State(steps)
    base = trial.search(steps, best)
    if base['strict_hint']:
        return base
    forest = base['forest']
    new_heads = (96, 160, 256)
    old = C.Forest(s, forest['roots'], forest['owners'], forest['head']).lower()[0]
    for head in new_heads:
        c = C.Forest(s, forest['roots'], forest['owners'], head).lower()[0]
        if c > old:
            forest = {**forest, 'head': head}
            old = c
        if old > B:
            break
    return {**base, 'best_floor': len(str(old))-1, 'strict_hint': old > B, 'forest': forest}


def main():
    sys.set_int_max_str_digits(0)
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('cache', type=Path, help='private checkpoint file outside the repository')
    ap.add_argument('--inner', action='store_true')
    ap.add_argument('--seconds', type=float, default=18)
    ap.add_argument('--only', type=int, nargs='+')
    ap.add_argument('--seed', type=Path, help='compatible private checkpoint or prior SevenTrial discovery')
    ap.add_argument('--factors', type=Path, nargs='*', default=[])
    args = ap.parse_args()
    path = args.cache.resolve()
    if HERE.parents[2] in path.parents or args.seconds <= 0:
        ap.error('use a private cache path outside the repository and a positive budget')
    book = read(path) if path.is_file() else {'cases': {}}
    top = [(7,24), (Q,18)]
    second, tail = child_domain(top, (19,), P)
    assert list(map(int,second)) == [2,4,6,8,10,12,14,16,20,22,24,26,28] and tail == 58
    cfg = argparse.Namespace(tag='Private18', donors=False, no_bank=True, resume=False,
                             preserve=True, limit=18000, bits=1500, prime_bits=1500,
                             rounds=100, witnesses=400, witness_bits=2400, seconds=args.seconds,
                             edges=1700, head=64, lookahead=4,
                             factor_source=[R3/'SevenSharedFactors.json', *args.factors])
    trial = Trial(cfg)
    digest = read(R4/'CompulsoryF18Receipt.json')
    old_open = {int(p[0][1]) for p in digest['open_paths']}
    focus = [g for g in (2,4,6,10,12,16,22) if g in old_open]
    if args.inner:
        ds, tail = child_domain(second['4'], (19,), INNER)
        assert list(ds) == ['2','4','6'] and tail == 14
        todo = [(f'4/{h}', ds[h]) for h in ('2','4')]
    else:
        todo = [(str(g), second[str(g)]) for g in focus]
    if args.only:
        todo = [(k, rows) for k, rows in todo if int(k.rsplit('/',1)[-1]) in args.only]
        if len(todo) != len(set(args.only)):
            ap.error('scope cannot select that height')
    imported = {}
    if args.seed:
        source = read(args.seed)
        if 'records' in source:
            if args.inner:
                ap.error('a second-axis trial cannot directly seed an inner axis')
            split = source['records']['18']['split']
            if split['pivot'] != P or split['domain'] != list(map(int,second)):
                ap.error('seed split differs from exact domain')
            imported = split['cases']
        else:
            imported = source['cases']
    start = perf_counter()
    for key, rows in todo:
        if key in book['cases'] and book['cases'][key]['strict_hint']:
            continue
        seed = book['cases'].get(key, imported.get(key, {})).get('forest')
        result = assess(rows, trial, seed)
        book['cases'][key] = result
        store(path,book)
        print(json.dumps({'path': key, 'floor': result['best_floor'], 'strict_hint': result['strict_hint'],
                          'seconds': round(perf_counter()-start,3)}), flush=True)


if __name__ == '__main__':
    main()
