"""Measure the published residual first-fiber roots, not synthetic support subsets."""
from fractions import Fraction
import json
from pathlib import Path
import sys
from time import process_time

sys.path.insert(0, str(Path(__file__).resolve().parent))
from Measure import C, V, load_registry, node_bounds, stock_selected


def roots(e):
    base = C.R / f'Dec04Frontier2400/Root19{e:02}'
    if e == 20:
        records = [json.loads(s) for s in (base/'Receipt.jsonl').read_text(encoding='utf-8').splitlines()]
        spec, registry = records[-1], load_registry(base/'Registry.json')
        mandatory, closed = [], set(spec['closed'])
        C.require(spec['open'] == sorted(set(spec['domain'])-closed), 'invalid published complement')
    else:
        spec, registry = C.read(base/'Receipt.json'), None
        mandatory, closed = spec['mandatory'], set(spec['excluded'])
    C.require(spec['key'] == [19,e] and closed <= set(spec['domain']), 'invalid published family')
    pivot = spec['pivot']
    C.require(all(C.sigma(19,e)%p == 0 for p in [pivot, *mandatory]), 'unattached pivot or presence')
    for f in sorted(set(spec['domain'])-closed):
        text = f'V22SEED1\nbound 2400\nexact 19 {e}\nexact {pivot} {f}\n'
        text += ''.join(f'present {p}\n' for p in mandatory)
        yield f, (V._seed(text, registry=registry) if registry is not None else V._seed(text))[1]


def census():
    guards = C.load_guards()
    keys, _ = C.family()
    names = {p for rows,_ in guards for p,_ in rows}
    output = {}
    for _,e in keys:
        hits, direct, conflicts = [], [], []
        n = 0
        for f, st in roots(e):
            n += 1
            ar = V._arithmetic(st)
            if ar.conflict:
                conflicts.append(f)
                continue
            selected = stock_selected(st, ar, names | st.present)
            lo = node_bounds(st, ar, selected)
            if any(C.implies(lo, rows) for rows,_ in guards):
                hits.append(f)
            if V._min_abundancy(st, ar, selected) > 2:
                direct.append(f)
        C.require(set(hits) <= set(direct), 'guard unexpectedly stronger than direct abundance')
        output[str(e)] = dict(residual_roots=n, guard_hits=hits, direct_positive=direct, arithmetic_conflicts=conflicts)
    return output


if __name__ == '__main__':
    import argparse
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    t = process_time()
    data = census()
    destination = C.HERE/'OpenRootReceipt.json'
    if args.write:
        destination.write_bytes((json.dumps(data, indent=2)+'\n').encode('ascii'))
    else:
        C.require(data == C.read(destination), 'residual root receipt mismatch')
    print(json.dumps(data), f'cpu_seconds={process_time()-t:.3f}')
