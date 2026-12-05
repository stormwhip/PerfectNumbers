"""Bounded discovery for the two exact Round3 Seven complements. Never writes Round3."""
import argparse
from pathlib import Path
import sys
from time import perf_counter

HERE = Path(__file__).resolve().parent
R3 = HERE.parent / 'Round3'
sys.path.insert(0, str(R3))
from SevenSearch import B, C, Q, Trial, child_domain, read, store

TARGET = {8: {1, 2}, 52: {4, 10, 12}}


def main():
    sys.set_int_max_str_digits(0)
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('first', type=int, choices=TARGET)
    p.add_argument('second', type=int, nargs='+')
    p.add_argument('--scratch', type=Path, required=True)
    p.add_argument('--seconds', type=float, default=45)
    p.add_argument('--stage', required=True)
    p.add_argument('--prior-stage')
    p.add_argument('--hints', nargs='*', default=[])
    p.add_argument('--edges', type=int, default=750)
    p.add_argument('--head', type=int, default=64)
    p.add_argument('--lookahead', type=int, default=3)
    p.add_argument('--limit', type=int, default=13000)
    p.add_argument('--bits', type=int, default=1700)
    p.add_argument('--donors', action='store_true')
    p.add_argument('--pivot', type=int)
    p.add_argument('--scan', type=int, default=0)
    p.add_argument('--quick', action='store_true')
    a = p.parse_args()
    if not set(a.second) <= TARGET[a.first] or not a.stage.isalnum() or (a.prior_stage and not a.prior_stage.isalnum()) or (a.pivot and len(a.second) != 1):
        p.error('target or stage not allowed')
    a.scratch = a.scratch.resolve()
    if a.scratch == R3 or R3 in a.scratch.parents:
        p.error('scratch must be isolated from Round3')
    a.scratch.mkdir(parents=True, exist_ok=True)
    source = read(R3 / f'SevenTrialF{a.first}.json')
    config = argparse.Namespace(**source['config'])
    for k in ('seconds', 'edges', 'head', 'lookahead', 'limit', 'bits', 'donors'):
        setattr(config, k, getattr(a, k))
    config.tag = 'Unused'; config.factor_source = sorted(R3.glob('SevenFactors*.json')) + [R3 / 'SevenSharedFactors.json']
    config.witnesses = 1200; config.rounds = 120; config.witness_bits = 2400
    config.resume = False; config.preserve = True
    if a.quick:
        config.limit = 0
    if a.prior_stage:
        for g in a.second:
            fn = a.scratch / f'NearSevenF{a.first}G{g}{a.prior_stage}Factors.json'
            if fn.exists():
                config.factor_source.append(fn)
    if any(not stage.isalnum() for stage in a.hints):
        p.error('bad hint stage')
    for g in a.second:
        config.factor_source.extend(a.scratch / f'NearSevenF{a.first}G{g}{stage}Factors.json' for stage in a.hints)
    trial = Trial(config)
    # No inherited entry point is called: Trial only computes in memory.
    s = source['records'][str(a.first)]['split']
    ds, tail = child_domain([(7, 24), (Q, a.first)], (19,), s['pivot'])
    assert (list(map(int, ds)), tail) == (s['domain'], s['tail'])
    for g in a.second:
        prefix = f'NearSevenF{a.first}G{g}'
        rows = ds[str(g)]
        parent = s['cases'][str(g)]
        if a.prior_stage:
            old = read(a.scratch / f'{prefix}{a.prior_stage}.json')
            if 'record' in old:
                parent = old['record']
        if a.scan:
            st = C.State(rows)
            candidates = sorted(set(parent['forest']['roots']) | set(trial.roots(rows, st)), reverse=True)
            for pivot in candidates[:a.scan]:
                zs, zt = child_domain(rows, (19,), pivot)
                print(g, pivot, list(zs), zt, flush=True)
            continue
        dest = a.scratch / f'{prefix}{a.stage}.json'
        metadata = {'first': a.first, 'second': g, 'rows': rows, 'parent_floor': parent['best_floor'],
                    'prior_stage': a.prior_stage, 'config': {**vars(config), 'factor_source': [str(p) for p in config.factor_source]}}
        if not a.pivot:
            record = trial.search(rows, parent['forest'])
            store(dest, {**metadata, 'record': record})
            print(a.first, g, {k: v for k, v in record.items() if k != 'forest'}, flush=True)
        else:
            st = C.State(rows)
            assert a.pivot not in st.rows and a.pivot not in st.bad and st.D % a.pivot == 0 and trial.primehint(a.pivot)
            zs, zt = child_domain(rows, (19,), a.pivot)
            info = {**metadata, 'pivot': a.pivot, 'tail': zt, 'domain': list(map(int, zs)), 'cases': {}}
            prev_cases = old.get('cases', {}) if a.prior_stage and old.get('pivot') == a.pivot else {}
            for h, child in zs.items():
                start = perf_counter()
                prev = prev_cases.get(h, parent)
                result = prev if prev.get('strict_hint') and h in prev_cases else trial.search(child, prev['forest'])
                info['cases'][h] = result
                store(dest, info)
                print(a.first, g, h, result['best_floor'], result['strict_hint'], round(perf_counter()-start, 3), flush=True)
        store(a.scratch / f'{prefix}{a.stage}Factors.json', trial.factbook)


if __name__ == '__main__':
    main()
