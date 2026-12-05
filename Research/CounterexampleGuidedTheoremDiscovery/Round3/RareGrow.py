"""Discovery only: rank exact (13,4) states and expand minimum forests."""
import argparse
from functools import cache
from pathlib import Path
import json
import runpy
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1] / 'Dec04Frontier2400' / 'Root1304'
L = runpy.run_path(str(ROOT / 'F150' / 'LowChildren' / 'Check.py'))
C, B, CHILD = (L[k] for k in ('C', 'B', 'child_domain'))
BAD = L['BAD']


def exact_cases():
    receipt = json.loads((ROOT / 'Receipt.jsonl').read_bytes().splitlines()[-1])
    mid = json.loads((ROOT / 'F150' / 'MidChildren' / 'Receipt.json').read_bytes())
    low = json.loads((ROOT / 'F150' / 'LowChildren' / 'Receipt.json').read_bytes())
    cases = {str(e): [(13, 4), (30941, e)] for e in receipt['open']}
    ds, _ = CHILD(cases['150'], BAD, 498301)
    for z in mid['remaining']:
        tag = f'150.{z}'
        cases[tag] = ds[str(z)]
        if str(z) not in low['children']:
            continue
        r = low['children'][str(z)]
        nested, _ = CHILD(cases[tag], BAD, r['pivot'])
        for h in r['remaining']:
            cases[f'{tag}.{h}'] = nested[str(h)]
    return cases


def main():
    sys.set_int_max_str_digits(0)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('tags', nargs='*')
    p.add_argument('--rounds', type=int, default=1)
    p.add_argument('--limit', type=int, default=18000)
    p.add_argument('--bits', type=int, default=1500)
    p.add_argument('--split', type=int, action='append', default=[])
    p.add_argument('--branch', action='append', default=[])
    p.add_argument('--seed', action='store_true')
    p.add_argument('--stamp', default='Scout')
    args = p.parse_args()
    if not args.stamp.isascii() or not args.stamp.isalnum():
        p.error('stamp must be ASCII alphanumeric')
    scratch = HERE / 'RareScratch'
    scratch.mkdir(exist_ok=True)
    from sympy import factorint, isprime, primerange
    cases = exact_cases()
    if args.tags:
        cases = {k: cases[k] for k in args.tags}
    for i, pivot in enumerate(args.split):
        assert len(cases) == 1
        k, rr = next(iter(cases.items()))
        cases = {f'{k}.{h}': ss for h, ss in CHILD(rr, BAD, pivot)[0].items()
                 if i >= len(args.branch) or args.branch[i] == h}
    if args.seed:
        for k, rr in cases.items():
            (scratch / f'Rare{k}.seed').write_text('V22SEED1\nbound 2400\n' + ''.join(f'exact {q} {h}\n' for q, h in rr) + ''.join(f'ban {q}\n' for q in BAD), encoding='ascii')
        return
    labels = set(primerange(3, 30000))

    def visit(x):
        if isinstance(x, dict):
            if type(x.get('roots')) is list:
                labels.update(x['roots'])
            if type(x.get('owners')) is list:
                labels.update(a for a, _ in x['owners'])
            if type(x.get('ecpp')) is dict:
                labels.update(int(q) for q in x['ecpp'])
            for v in x.values():
                if isinstance(v, (dict, list)):
                    visit(v)
        elif isinstance(x, list):
            for v in x:
                if isinstance(v, (dict, list)):
                    visit(v)

    for f in ROOT.rglob('*.json'):
        visit(json.loads(f.read_bytes()))
    labels = sorted(q for q in labels if type(q) is int and q > 2 and isprime(q))
    try:
        sys.path.insert(0, str(ROOT.parent / 'LowKeys'))
        from Donors import compute_factors
    except ImportError:
        compute_factors = None

    @cache
    def factors(q, e):
        s = C.sigma(q, e)
        out = {w for w in labels if s % w == 0}
        if args.limit and q.bit_length() * e <= args.bits:
            try:
                if compute_factors is not None:
                    out.update(compute_factors(q, e, args.limit))
                    return out
            except FileNotFoundError:
                pass
            for w in out:
                while s % w == 0:
                    s //= w
            out.update(int(w) for w in factorint(s, limit=args.limit, use_ecm=False) if isprime(w))
        return out

    dest = scratch / f'Rare{args.stamp}.json'
    records = json.loads(dest.read_bytes()) if dest.exists() else {}
    for key, rr in cases.items():
        s = C.State(rr)
        rec = records.get(key, {})
        if rec.get('strict'):
            continue
        roots = set(rec.get('roots', ()))
        for q, e in rr:
            roots.update(factors(q, e))
        roots.update(q for q in labels if s.D % q == 0)
        roots = sorted(q for q in roots if q not in s.rows and q not in s.bad and q > 2 and s.D % q == 0)
        owners = rec.get('owners', [])
        seen = set(roots) | {q for q, _ in owners} | set(s.rows) | set(s.bad) | {2}
        examined = set()
        for i in range(args.rounds):
            head = 64
            f = C.Forest(s, roots, owners, head, record=True)
            a, role = f.lower()
            floor = len(str(a)) - 1
            strict = a > B
            if floor >= rec.get('floor', 0):
                rec = {'floor': floor, 'strict': strict, 'roots': roots, 'owners': owners, 'head': head}
                records[key] = rec
                dest.write_text(json.dumps(records, indent=2) + '\n', encoding='ascii')
            print(key, i, 'floor', floor, 'strict', strict, 'roots/edges', len(roots), len(owners), flush=True)
            if strict:
                break
            new = []
            for z, e, w in f.witness(role):
                if w < 2 or (z, e) in examined:
                    continue
                examined.add((z, e))
                for q in sorted(factors(z, e) - seen):
                    if s.D % q == 0:
                        continue
                    seen.add(q)
                    new.append([q, z])
            if not new:
                break
            owners = owners + new


if __name__ == '__main__':
    main()
