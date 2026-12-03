"""Find deterministic stock size grafts by matching cached labels against checked leaves.

Discovery only: provide an explicit seed, checked V22 parent and factor-row cache
folders. The emitted JSON gives row/depth, seed and independently verified proof.
"""
import argparse
from functools import cache
from hashlib import sha256
import json
from math import gcd, prod
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parents[1] / 'ProofTreeV22')]
from BigPrime import certify_ecpp, load_registry, prime64
from Run import seed_text
from Verify import MAX_DEPTH, _arithmetic, _seed, _sieve, _size, verify_summary


def canonical_file(path):
    import gzip
    opener = gzip.open if path.suffix == '.gz' else open
    with opener(path, 'rt', encoding='ascii') as f:
        return f.read()


def scan(seed, parent, registries, cache_dirs, hints, trial, ecpp_dir=None):
    known = frozenset(q for file in registries for q in load_registry(file).subjects)
    pool = set()
    for directory in cache_dirs:
        for file in sorted(directory.glob('*.json')):
            if file.stem.count('_') != 1 or not file.stem.replace('_', '').isdigit():
                continue
            pool.update(int(q) for q, _ in json.loads(file.read_bytes()).get('factors', []))
    new_chains = {}

    @cache
    def prime(q):
        if q < 2**64:
            return prime64(q)
        if q in known:
            return True
        if ecpp_dir:
            name = sha256(str(q).encode()).hexdigest() + '.json'
            path = ecpp_dir / name
            if path.is_file():
                try:
                    rows = json.loads(path.read_bytes())
                    certify_ecpp(q, rows)
                except ValueError:
                    return False
                new_chains[str(q)] = rows
                return True
        return False

    bound, _ = _seed(seed, prime)
    baseline = set(_sieve(trial)) | {q for q in hints if prime(q)} | known
    extras = tuple(sorted(q for q in pool-baseline if q > 2 and prime(q)))
    baseline = tuple(sorted(baseline))
    base_product = prod(baseline)
    bonus_product = prod(extras)
    patches, counts = [], dict(matches=0, cache_crossings=0, control_closes=0)

    def visit(row, depth, state):
        ar = _arithmetic(state)
        if ar.conflict:
            return
        shared = gcd(ar.d, bonus_product)
        if shared == 1:
            return
        counts['matches'] += 1
        common = gcd(ar.d, base_product)
        base = sorted(set(state.present) | {q for q in baseline if common % q == 0})
        added = [q for q in extras if shared % q == 0]
        before = _size(state, ar, base)
        if before > bound:
            counts['control_closes'] += 1
            return
        selected = sorted(set(base) | set(added))
        after = _size(state, ar, selected)
        if after <= bound:
            return
        counts['cache_crossings'] += 1
        for q in selected[:]:
            shorter = [r for r in selected if r != q]
            if _size(state, ar, shorter) > bound:
                selected = shorter
        text = seed_text(len(str(bound))-1, state)
        proof = 'V22CERT1\nsize ' + ' '.join(map(str, selected)) + '\n'
        result = verify_summary(text, proof, registry=prime, depth_limit=MAX_DEPTH-depth, collect_open=False)
        if not result.proved:
            raise ValueError('candidate did not replay')
        patches.append(dict(row=row, depth=depth, seed=text, proof=proof,
                            fresh=sorted(set(selected) & set(added)), matched=added,
                            headroom=len(str(bound//(ar.x*ar.d)))-1,
                            before=len(str(before))-1, after=len(str(after))-1))

    verified = verify_summary(seed, parent, registry=prime, collect_open=False, open_selector=visit)
    return dict(parent_sha256=sha256(parent.encode()).hexdigest(), closed=verified.closed_leaves,
                opened=verified.open_leaves, cache_labels=len(pool), usable_fresh_labels=len(extras),
                patches=sorted(patches, key=lambda p: (-p['headroom'], p['row'])), ecpp=new_chains, **counts)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--seed', required=True, type=Path)
    p.add_argument('--parent', required=True, type=Path)
    p.add_argument('--registry', required=True, action='append', type=Path)
    p.add_argument('--cache', required=True, action='append', type=Path)
    p.add_argument('--hints', type=Path)
    p.add_argument('--trial', type=int, default=75000)
    p.add_argument('--ecpps', type=Path)
    p.add_argument('--output', required=True, type=Path)
    a = p.parse_args()
    if not 2 <= a.trial <= 200_000 or not all(d.is_dir() for d in a.cache):
        p.error('invalid trial limit or missing cache directory')
    hints = map(int, canonical_file(a.hints).split()) if a.hints else ()
    report = scan(canonical_file(a.seed), canonical_file(a.parent), a.registry, a.cache, hints, a.trial, a.ecpps)
    a.output.write_text(json.dumps(report, indent=2, sort_keys=True) + '\n', encoding='ascii')
    print({k: v for k, v in report.items() if k not in ('patches', 'ecpp')})
    print([(p['row'], p['headroom'], p['fresh']) for p in report['patches'][:10]])


if __name__ == '__main__':
    main()
